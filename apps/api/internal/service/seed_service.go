package service

import (
	"context"
	"encoding/json"
	"fmt"

	"golang.org/x/crypto/bcrypt"

	seedfs "github.com/nexus-edu/nexus/apps/api/db/seed"
	"github.com/nexus-edu/nexus/apps/api/internal/config"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

type SeedService struct {
	store *repository.Store
	cfg   config.Config
}

func NewSeedService(store *repository.Store, cfg config.Config) *SeedService {
	return &SeedService{
		store: store,
		cfg:   cfg,
	}
}

func (s *SeedService) SeedDemoData(ctx context.Context) error {
	if err := s.seedUsers(ctx); err != nil {
		return err
	}

	agents := []struct {
		ID          string
		Name        string
		Description string
	}{
		{"orchestrator", "Orchestrator", "Routes general clinical reasoning and study support requests."},
		{"librarian", "Librarian", "Helps summarize and contextualize medical learning resources."},
		{"notes", "Notes Assistant", "Turns content into concise study notes, rewrites, and simplified explanations."},
		{"patient-simulator", "Patient Simulator", "Plays a realistic patient during a virtual consultation."},
		{"clinical-coach", "Clinical Coach", "Evaluates questioning, reasoning, safety, and communication."},
	}

	for _, agent := range agents {
		if err := s.store.UpsertAgent(ctx, agent.ID, agent.Name, agent.Description); err != nil {
			return err
		}
	}

	if err := s.seedDocuments(ctx); err != nil {
		return err
	}

	if err := s.seedCases(ctx); err != nil {
		return err
	}

	return nil
}

func (s *SeedService) seedUsers(ctx context.Context) error {
	users := []struct {
		Email    string
		Password string
		FullName string
		Role     domain.UserRole
	}{
		{Email: s.cfg.DemoUserEmail, Password: s.cfg.DemoUserPassword, FullName: "Demo Student", Role: domain.UserRoleStudent},
		{Email: s.cfg.DemoAdminEmail, Password: s.cfg.DemoAdminPassword, FullName: "Demo Admin", Role: domain.UserRoleAdmin},
	}

	for _, entry := range users {
		hash, err := bcrypt.GenerateFromPassword([]byte(entry.Password), bcrypt.DefaultCost)
		if err != nil {
			return fmt.Errorf("hash password for %s: %w", entry.Email, err)
		}

		if err := s.store.UpsertUser(ctx, entry.Email, string(hash), entry.FullName, entry.Role); err != nil {
			return err
		}
	}

	return nil
}

func (s *SeedService) seedDocuments(ctx context.Context) error {
	contents, err := seedfs.Files.ReadFile("demo_documents.json")
	if err != nil {
		return fmt.Errorf("read documents seed: %w", err)
	}

	var documents []domain.SeedDocument
	if err := json.Unmarshal(contents, &documents); err != nil {
		return fmt.Errorf("parse documents seed: %w", err)
	}

	for _, document := range documents {
		if err := s.store.UpsertDocument(ctx, document); err != nil {
			return err
		}
	}

	return nil
}

func (s *SeedService) seedCases(ctx context.Context) error {
	contents, err := seedfs.Files.ReadFile("demo_cases.json")
	if err != nil {
		return fmt.Errorf("read cases seed: %w", err)
	}

	var cases []domain.SeedCase
	if err := json.Unmarshal(contents, &cases); err != nil {
		return fmt.Errorf("parse cases seed: %w", err)
	}

	for _, simulationCase := range cases {
		if err := s.store.UpsertSimulationCase(ctx, simulationCase); err != nil {
			return err
		}
	}

	return nil
}

