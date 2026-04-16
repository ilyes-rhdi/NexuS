package service

import (
	"context"
	"encoding/json"
	"errors"
	"strings"

	"github.com/nexus-edu/nexus/apps/api/internal/clients"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

type SimulationService struct {
	store    *repository.Store
	aiClient *clients.AIServiceClient
}

func NewSimulationService(store *repository.Store, aiClient *clients.AIServiceClient) *SimulationService {
	return &SimulationService{
		store:    store,
		aiClient: aiClient,
	}
}

func (s *SimulationService) ListCases(ctx context.Context) ([]domain.SimulationCase, error) {
	return s.store.ListSimulationCases(ctx)
}

func (s *SimulationService) StartSession(ctx context.Context, userID, caseID string) (domain.SimulationSession, error) {
	simulationCase, err := s.store.GetSimulationCase(ctx, caseID)
	if err != nil {
		return domain.SimulationSession{}, err
	}

	session, err := s.store.CreateSimulationSession(ctx, userID, simulationCase.ID)
	if err != nil {
		return domain.SimulationSession{}, err
	}

	openingStatement := "Hello, what would you like to ask me today?"
	var caseData map[string]any
	if err := json.Unmarshal(simulationCase.Data, &caseData); err == nil {
		if value, ok := caseData["openingStatement"].(string); ok && value != "" {
			openingStatement = value
		}
	}

	if _, err := s.store.CreateSimulationEvent(ctx, session.ID, "patient", openingStatement, "text"); err != nil {
		return domain.SimulationSession{}, err
	}

	return s.store.GetSimulationSession(ctx, userID, session.ID)
}

func (s *SimulationService) GetSession(ctx context.Context, userID, sessionID string) (domain.SimulationSession, error) {
	return s.store.GetSimulationSession(ctx, userID, sessionID)
}

func (s *SimulationService) CreateTurn(ctx context.Context, userID, sessionID, content, inputMode string) (domain.SimulationSession, error) {
	session, err := s.store.GetSimulationSession(ctx, userID, sessionID)
	if err != nil {
		return domain.SimulationSession{}, err
	}
	if session.Status == "completed" {
		return domain.SimulationSession{}, errors.New("this consultation has already been finalized")
	}

	content = strings.TrimSpace(content)
	if content == "" {
		return domain.SimulationSession{}, errors.New("question content cannot be empty")
	}

	if _, err := s.store.CreateSimulationEvent(ctx, session.ID, "student", content, inputMode); err != nil {
		return domain.SimulationSession{}, err
	}

	events, err := s.store.ListSimulationEvents(ctx, session.ID)
	if err != nil {
		return domain.SimulationSession{}, err
	}

	var caseDefinition map[string]any
	if err := json.Unmarshal(session.Case.Data, &caseDefinition); err != nil {
		return domain.SimulationSession{}, err
	}

	transcript := make([]clients.SimulationEvent, 0, len(events))
	for _, event := range events {
		transcript = append(transcript, clients.SimulationEvent{
			Role:      event.Role,
			Content:   event.Content,
			InputMode: event.InputMode,
		})
	}

	response, err := s.aiClient.PatientTurn(ctx, clients.PatientTurnRequest{
		CaseDefinition:       caseDefinition,
		Transcript:           transcript,
		LatestStudentMessage: content,
	})
	if err != nil {
		return domain.SimulationSession{}, err
	}

	if _, err := s.store.CreateSimulationEvent(ctx, session.ID, "patient", response.Content, "text"); err != nil {
		return domain.SimulationSession{}, err
	}

	return s.store.GetSimulationSession(ctx, userID, sessionID)
}

func (s *SimulationService) Finalize(ctx context.Context, userID, sessionID string) (domain.Evaluation, error) {
	session, err := s.store.GetSimulationSession(ctx, userID, sessionID)
	if err != nil {
		return domain.Evaluation{}, err
	}
	if session.Status == "completed" && session.Evaluation != nil {
		return *session.Evaluation, nil
	}

	var caseDefinition map[string]any
	if err := json.Unmarshal(session.Case.Data, &caseDefinition); err != nil {
		return domain.Evaluation{}, err
	}

	transcript := make([]clients.SimulationEvent, 0, len(session.Events))
	for _, event := range session.Events {
		transcript = append(transcript, clients.SimulationEvent{
			Role:      event.Role,
			Content:   event.Content,
			InputMode: event.InputMode,
		})
	}

	response, err := s.aiClient.Evaluate(ctx, clients.EvaluationRequest{
		CaseDefinition: caseDefinition,
		Transcript:     transcript,
	})
	if err != nil {
		return domain.Evaluation{}, err
	}

	evaluation, err := s.store.UpsertEvaluation(ctx, domain.Evaluation{
		SessionID:            sessionID,
		Strengths:            response.Strengths,
		MissingQuestions:     response.MissingQuestions,
		ReasoningFeedback:    response.ReasoningFeedback,
		SafetyConcerns:       response.SafetyConcerns,
		SuggestedImprovement: response.SuggestedImprovement,
		OverallScore:         response.OverallScore,
		Criteria:             response.Criteria,
	})
	if err != nil {
		return domain.Evaluation{}, err
	}

	_ = s.store.CompleteSimulationSession(ctx, sessionID)
	return evaluation, nil
}
