package repository

import (
	"context"
	"encoding/json"
	"fmt"

	"github.com/nexus-edu/nexus/apps/api/internal/domain"
)

func (s *Store) UpsertAgent(ctx context.Context, id, name, description string) error {
	_, err := s.db.Exec(ctx, `
		INSERT INTO agents (id, name, description)
		VALUES ($1, $2, $3)
		ON CONFLICT (id) DO UPDATE
		SET name = EXCLUDED.name,
		    description = EXCLUDED.description
	`, id, name, description)
	if err != nil {
		return fmt.Errorf("upsert agent %s: %w", id, err)
	}

	return nil
}

func (s *Store) UpsertDocument(ctx context.Context, doc domain.SeedDocument) error {
	_, err := s.db.Exec(ctx, `
		INSERT INTO documents (slug, title, type, summary, content)
		VALUES ($1, $2, $3, $4, $5)
		ON CONFLICT (slug) DO UPDATE
		SET title = EXCLUDED.title,
		    type = EXCLUDED.type,
		    summary = EXCLUDED.summary,
		    content = EXCLUDED.content
	`, doc.Slug, doc.Title, doc.Type, doc.Summary, doc.Content)
	if err != nil {
		return fmt.Errorf("upsert document %s: %w", doc.Slug, err)
	}

	return nil
}

func (s *Store) UpsertSimulationCase(ctx context.Context, seedCase domain.SeedCase) error {
	payload, err := json.Marshal(seedCase.Data)
	if err != nil {
		return fmt.Errorf("marshal case %s: %w", seedCase.Slug, err)
	}

	_, err = s.db.Exec(ctx, `
		INSERT INTO simulation_cases (slug, title, chief_complaint, difficulty, data)
		VALUES ($1, $2, $3, $4, $5::jsonb)
		ON CONFLICT (slug) DO UPDATE
		SET title = EXCLUDED.title,
		    chief_complaint = EXCLUDED.chief_complaint,
		    difficulty = EXCLUDED.difficulty,
		    data = EXCLUDED.data
	`, seedCase.Slug, seedCase.Title, seedCase.ChiefComplaint, seedCase.Difficulty, payload)
	if err != nil {
		return fmt.Errorf("upsert simulation case %s: %w", seedCase.Slug, err)
	}

	return nil
}

