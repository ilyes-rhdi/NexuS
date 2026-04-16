package service

import (
	"context"

	"github.com/nexus-edu/nexus/apps/api/internal/domain"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

type DashboardService struct {
	store *repository.Store
}

func NewDashboardService(store *repository.Store) *DashboardService {
	return &DashboardService{store: store}
}

func (s *DashboardService) Summary(ctx context.Context, userID string) (domain.DashboardSummary, error) {
	return s.store.DashboardSummary(ctx, userID)
}

