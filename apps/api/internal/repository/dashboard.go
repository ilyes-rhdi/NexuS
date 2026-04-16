package repository

import (
	"context"

	"github.com/nexus-edu/nexus/apps/api/internal/domain"
)

func (s *Store) DashboardSummary(ctx context.Context, userID string) (domain.DashboardSummary, error) {
	var summary domain.DashboardSummary

	if err := s.db.QueryRow(ctx, `SELECT COUNT(*) FROM conversations WHERE user_id = $1`, userID).Scan(&summary.ConversationCount); err != nil {
		return domain.DashboardSummary{}, err
	}
	if err := s.db.QueryRow(ctx, `SELECT COUNT(*) FROM notes WHERE user_id = $1`, userID).Scan(&summary.NoteCount); err != nil {
		return domain.DashboardSummary{}, err
	}
	if err := s.db.QueryRow(ctx, `SELECT COUNT(*) FROM documents`).Scan(&summary.DocumentCount); err != nil {
		return domain.DashboardSummary{}, err
	}
	if err := s.db.QueryRow(ctx, `SELECT COUNT(*) FROM simulation_sessions WHERE user_id = $1`, userID).Scan(&summary.SimulationCount); err != nil {
		return domain.DashboardSummary{}, err
	}

	recentConversations, err := s.ListConversations(ctx, userID)
	if err != nil {
		return domain.DashboardSummary{}, err
	}
	if len(recentConversations) > 5 {
		recentConversations = recentConversations[:5]
	}
	summary.RecentConversations = recentConversations

	recentNotes, err := s.ListNotes(ctx, userID)
	if err != nil {
		return domain.DashboardSummary{}, err
	}
	if len(recentNotes) > 5 {
		recentNotes = recentNotes[:5]
	}
	summary.RecentNotes = recentNotes

	summary.SimulationCases, err = s.ListSimulationCases(ctx)
	if err != nil {
		return domain.DashboardSummary{}, err
	}

	return summary, nil
}

