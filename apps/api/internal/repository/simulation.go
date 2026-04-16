package repository

import (
	"context"
	"encoding/json"

	"github.com/jackc/pgx/v5"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
)

func (s *Store) ListSimulationCases(ctx context.Context) ([]domain.SimulationCase, error) {
	rows, err := s.db.Query(ctx, `
		SELECT id, slug, title, chief_complaint, difficulty, data, created_at
		FROM simulation_cases
		ORDER BY title ASC
	`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	items := make([]domain.SimulationCase, 0)
	for rows.Next() {
		simulationCase, err := scanSimulationCase(rows)
		if err != nil {
			return nil, err
		}
		items = append(items, simulationCase)
	}
	return items, rows.Err()
}

func (s *Store) GetSimulationCase(ctx context.Context, caseID string) (domain.SimulationCase, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, slug, title, chief_complaint, difficulty, data, created_at
		FROM simulation_cases
		WHERE id::text = $1 OR slug = $1
	`, caseID)
	return scanSimulationCase(row)
}

func (s *Store) CreateSimulationSession(ctx context.Context, userID, caseID string) (domain.SimulationSession, error) {
	var session domain.SimulationSession
	row := s.db.QueryRow(ctx, `
		INSERT INTO simulation_sessions (user_id, case_id)
		VALUES ($1, $2)
		RETURNING id, user_id, case_id, status, started_at, completed_at
	`, userID, caseID)
	if err := row.Scan(&session.ID, &session.UserID, &session.CaseID, &session.Status, &session.StartedAt, &session.CompletedAt); err != nil {
		return domain.SimulationSession{}, err
	}
	return session, nil
}

func (s *Store) GetSimulationSession(ctx context.Context, userID, sessionID string) (domain.SimulationSession, error) {
	var session domain.SimulationSession
	row := s.db.QueryRow(ctx, `
		SELECT id, user_id, case_id, status, started_at, completed_at
		FROM simulation_sessions
		WHERE id = $1 AND user_id = $2
	`, sessionID, userID)
	if err := row.Scan(&session.ID, &session.UserID, &session.CaseID, &session.Status, &session.StartedAt, &session.CompletedAt); err != nil {
		return domain.SimulationSession{}, err
	}

	simulationCase, err := s.GetSimulationCaseByID(ctx, session.CaseID)
	if err != nil {
		return domain.SimulationSession{}, err
	}
	session.Case = simulationCase

	events, err := s.ListSimulationEvents(ctx, session.ID)
	if err != nil {
		return domain.SimulationSession{}, err
	}
	session.Events = events

	evaluation, err := s.GetEvaluation(ctx, session.ID)
	if err == nil {
		session.Evaluation = &evaluation
	}

	return session, nil
}

func (s *Store) GetSimulationCaseByID(ctx context.Context, caseID string) (domain.SimulationCase, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, slug, title, chief_complaint, difficulty, data, created_at
		FROM simulation_cases
		WHERE id = $1
	`, caseID)
	return scanSimulationCase(row)
}

func (s *Store) CreateSimulationEvent(ctx context.Context, sessionID, role, content, inputMode string) (domain.SimulationEvent, error) {
	row := s.db.QueryRow(ctx, `
		INSERT INTO simulation_events (session_id, role, content, input_mode)
		VALUES ($1, $2, $3, $4)
		RETURNING id, session_id, role, content, input_mode, created_at
	`, sessionID, role, content, inputMode)
	return scanSimulationEvent(row)
}

func (s *Store) ListSimulationEvents(ctx context.Context, sessionID string) ([]domain.SimulationEvent, error) {
	rows, err := s.db.Query(ctx, `
		SELECT id, session_id, role, content, input_mode, created_at
		FROM simulation_events
		WHERE session_id = $1
		ORDER BY created_at ASC
	`, sessionID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	items := make([]domain.SimulationEvent, 0)
	for rows.Next() {
		event, err := scanSimulationEvent(rows)
		if err != nil {
			return nil, err
		}
		items = append(items, event)
	}
	return items, rows.Err()
}

func (s *Store) UpsertEvaluation(ctx context.Context, evaluation domain.Evaluation) (domain.Evaluation, error) {
	strengths, err := json.Marshal(evaluation.Strengths)
	if err != nil {
		return domain.Evaluation{}, err
	}
	missingQuestions, err := json.Marshal(evaluation.MissingQuestions)
	if err != nil {
		return domain.Evaluation{}, err
	}
	safetyConcerns, err := json.Marshal(evaluation.SafetyConcerns)
	if err != nil {
		return domain.Evaluation{}, err
	}
	criteria, err := json.Marshal(evaluation.Criteria)
	if err != nil {
		return domain.Evaluation{}, err
	}

	row := s.db.QueryRow(ctx, `
		INSERT INTO evaluations (
			session_id, strengths, missing_questions, reasoning_feedback, safety_concerns, suggested_improvement, overall_score, criteria
		)
		VALUES ($1, $2::jsonb, $3::jsonb, $4, $5::jsonb, $6, $7, $8::jsonb)
		ON CONFLICT (session_id) DO UPDATE
		SET strengths = EXCLUDED.strengths,
		    missing_questions = EXCLUDED.missing_questions,
		    reasoning_feedback = EXCLUDED.reasoning_feedback,
		    safety_concerns = EXCLUDED.safety_concerns,
		    suggested_improvement = EXCLUDED.suggested_improvement,
		    overall_score = EXCLUDED.overall_score,
		    criteria = EXCLUDED.criteria
		RETURNING id, session_id, strengths, missing_questions, reasoning_feedback, safety_concerns, suggested_improvement, overall_score, criteria, created_at
	`, evaluation.SessionID, strengths, missingQuestions, evaluation.ReasoningFeedback, safetyConcerns, evaluation.SuggestedImprovement, evaluation.OverallScore, criteria)

	return scanEvaluation(row)
}

func (s *Store) GetEvaluation(ctx context.Context, sessionID string) (domain.Evaluation, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, session_id, strengths, missing_questions, reasoning_feedback, safety_concerns, suggested_improvement, overall_score, criteria, created_at
		FROM evaluations
		WHERE session_id = $1
	`, sessionID)
	return scanEvaluation(row)
}

func (s *Store) CompleteSimulationSession(ctx context.Context, sessionID string) error {
	_, err := s.db.Exec(ctx, `
		UPDATE simulation_sessions
		SET status = 'completed',
		    completed_at = NOW()
		WHERE id = $1
	`, sessionID)
	return err
}

func scanSimulationCase(row pgx.Row) (domain.SimulationCase, error) {
	var item domain.SimulationCase
	if err := row.Scan(
		&item.ID,
		&item.Slug,
		&item.Title,
		&item.ChiefComplaint,
		&item.Difficulty,
		&item.Data,
		&item.CreatedAt,
	); err != nil {
		return domain.SimulationCase{}, err
	}
	return item, nil
}

func scanSimulationEvent(row pgx.Row) (domain.SimulationEvent, error) {
	var event domain.SimulationEvent
	if err := row.Scan(
		&event.ID,
		&event.SessionID,
		&event.Role,
		&event.Content,
		&event.InputMode,
		&event.CreatedAt,
	); err != nil {
		return domain.SimulationEvent{}, err
	}
	return event, nil
}

func scanEvaluation(row pgx.Row) (domain.Evaluation, error) {
	var (
		evaluation       domain.Evaluation
		strengths        []byte
		missingQuestions []byte
		safetyConcerns   []byte
		criteria         []byte
	)

	if err := row.Scan(
		&evaluation.ID,
		&evaluation.SessionID,
		&strengths,
		&missingQuestions,
		&evaluation.ReasoningFeedback,
		&safetyConcerns,
		&evaluation.SuggestedImprovement,
		&evaluation.OverallScore,
		&criteria,
		&evaluation.CreatedAt,
	); err != nil {
		return domain.Evaluation{}, err
	}

	if err := json.Unmarshal(strengths, &evaluation.Strengths); err != nil {
		return domain.Evaluation{}, err
	}
	if err := json.Unmarshal(missingQuestions, &evaluation.MissingQuestions); err != nil {
		return domain.Evaluation{}, err
	}
	if err := json.Unmarshal(safetyConcerns, &evaluation.SafetyConcerns); err != nil {
		return domain.Evaluation{}, err
	}
	if err := json.Unmarshal(criteria, &evaluation.Criteria); err != nil {
		return domain.Evaluation{}, err
	}

	return evaluation, nil
}
