package service

import (
	"context"

	"github.com/nexus-edu/nexus/apps/api/internal/domain"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

type LibraryService struct {
	store *repository.Store
}

func NewLibraryService(store *repository.Store) *LibraryService {
	return &LibraryService{store: store}
}

func (s *LibraryService) ListDocuments(ctx context.Context) ([]domain.Document, error) {
	return s.store.ListDocuments(ctx)
}

func (s *LibraryService) GetDocument(ctx context.Context, documentID string) (domain.Document, error) {
	return s.store.GetDocumentByID(ctx, documentID)
}

