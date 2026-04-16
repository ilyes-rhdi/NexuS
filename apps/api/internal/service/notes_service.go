package service

import (
	"context"
	"errors"
	"strings"

	"github.com/nexus-edu/nexus/apps/api/internal/clients"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

type NotesService struct {
	store    *repository.Store
	aiClient *clients.AIServiceClient
}

func NewNotesService(store *repository.Store, aiClient *clients.AIServiceClient) *NotesService {
	return &NotesService{
		store:    store,
		aiClient: aiClient,
	}
}

func (s *NotesService) ListNotes(ctx context.Context, userID string) ([]domain.Note, error) {
	return s.store.ListNotes(ctx, userID)
}

func (s *NotesService) CreateNote(ctx context.Context, userID, title, content string, sourceDocumentID *string) (domain.Note, error) {
	title = strings.TrimSpace(title)
	if title == "" {
		title = "Untitled note"
	}

	note, err := s.store.CreateNote(ctx, userID, title, content, sourceDocumentID)
	if err != nil {
		return domain.Note{}, err
	}

	if content != "" {
		_, _ = s.store.CreateNoteVersion(ctx, note.ID, "manual", content)
	}

	return note, nil
}

func (s *NotesService) UpdateNote(ctx context.Context, userID, noteID, title, content string) (domain.Note, error) {
	title = strings.TrimSpace(title)
	if title == "" {
		title = "Untitled note"
	}

	note, err := s.store.UpdateNote(ctx, noteID, userID, title, content)
	if err != nil {
		return domain.Note{}, err
	}
	_, _ = s.store.CreateNoteVersion(ctx, note.ID, "manual", content)
	return note, nil
}

func (s *NotesService) TransformNote(ctx context.Context, userID, noteID, operation, sourceType string, sourceDocumentID *string, rawText, instructions string) (domain.Note, error) {
	note, err := s.store.GetNote(ctx, userID, noteID)
	if err != nil {
		return domain.Note{}, err
	}

	sourceText := rawText
	title := note.Title

	if sourceText == "" {
		switch {
		case sourceType == "document" && sourceDocumentID != nil:
			document, err := s.store.GetDocumentByID(ctx, *sourceDocumentID)
			if err != nil {
				return domain.Note{}, err
			}
			sourceText = document.Content
			title = document.Title
		case note.SourceDocumentID != nil:
			document, err := s.store.GetDocumentByID(ctx, *note.SourceDocumentID)
			if err == nil {
				sourceText = document.Content
				title = document.Title
			}
		default:
			sourceText = note.Content
		}
	}

	if sourceText == "" {
		return domain.Note{}, errors.New("no source text available for transform")
	}

	response, err := s.aiClient.Transform(ctx, operation, clients.TransformRequest{
		SourceType:   sourceType,
		Title:        title,
		Text:         sourceText,
		Instructions: instructions,
	})
	if err != nil {
		return domain.Note{}, err
	}

	note, err = s.store.UpdateNote(ctx, note.ID, userID, note.Title, response.Content)
	if err != nil {
		return domain.Note{}, err
	}
	_, _ = s.store.CreateNoteVersion(ctx, note.ID, operation, response.Content)

	return note, nil
}
