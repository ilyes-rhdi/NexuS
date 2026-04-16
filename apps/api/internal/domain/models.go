package domain

import (
	"encoding/json"
	"time"
)

type UserRole string

const (
	UserRoleStudent UserRole = "student"
	UserRoleAdmin   UserRole = "admin"
)

type User struct {
	ID           string    `json:"id"`
	Email        string    `json:"email"`
	PasswordHash string    `json:"-"`
	FullName     string    `json:"fullName"`
	Role         UserRole  `json:"role"`
	CreatedAt    time.Time `json:"createdAt"`
}

type Agent struct {
	ID          string    `json:"id"`
	Name        string    `json:"name"`
	Description string    `json:"description"`
	CreatedAt   time.Time `json:"createdAt"`
}

type Conversation struct {
	ID        string    `json:"id"`
	UserID    string    `json:"userId"`
	Title     string    `json:"title"`
	AgentID   string    `json:"agentId"`
	CreatedAt time.Time `json:"createdAt"`
	UpdatedAt time.Time `json:"updatedAt"`
}

type Message struct {
	ID             string    `json:"id"`
	ConversationID string    `json:"conversationId"`
	Role           string    `json:"role"`
	Content        string    `json:"content"`
	Status         string    `json:"status"`
	CreatedAt      time.Time `json:"createdAt"`
}

type Document struct {
	ID        string    `json:"id"`
	Slug      string    `json:"slug"`
	Title     string    `json:"title"`
	Type      string    `json:"type"`
	Summary   string    `json:"summary"`
	Content   string    `json:"content"`
	CreatedAt time.Time `json:"createdAt"`
}

type Note struct {
	ID               string     `json:"id"`
	UserID           string     `json:"userId"`
	SourceDocumentID *string    `json:"sourceDocumentId,omitempty"`
	Title            string     `json:"title"`
	Content          string     `json:"content"`
	CreatedAt        time.Time  `json:"createdAt"`
	UpdatedAt        time.Time  `json:"updatedAt"`
}

type NoteVersion struct {
	ID        string    `json:"id"`
	NoteID    string    `json:"noteId"`
	Operation string    `json:"operation"`
	Content   string    `json:"content"`
	CreatedAt time.Time `json:"createdAt"`
}

type SimulationCase struct {
	ID             string          `json:"id"`
	Slug           string          `json:"slug"`
	Title          string          `json:"title"`
	ChiefComplaint string          `json:"chiefComplaint"`
	Difficulty     string          `json:"difficulty"`
	Data           json.RawMessage `json:"data"`
	CreatedAt      time.Time       `json:"createdAt"`
}

type SimulationEvent struct {
	ID        string    `json:"id"`
	SessionID string    `json:"sessionId"`
	Role      string    `json:"role"`
	Content   string    `json:"content"`
	InputMode string    `json:"inputMode"`
	CreatedAt time.Time `json:"createdAt"`
}

type Evaluation struct {
	ID                   string         `json:"id"`
	SessionID            string         `json:"sessionId"`
	Strengths            []string       `json:"strengths"`
	MissingQuestions     []string       `json:"missingQuestions"`
	ReasoningFeedback    string         `json:"reasoningFeedback"`
	SafetyConcerns       []string       `json:"safetyConcerns"`
	SuggestedImprovement string         `json:"suggestedImprovement"`
	OverallScore         int            `json:"overallScore"`
	Criteria             map[string]int `json:"criteria"`
	CreatedAt            time.Time      `json:"createdAt"`
}

type SimulationSession struct {
	ID          string      `json:"id"`
	UserID      string      `json:"userId"`
	CaseID      string      `json:"caseId"`
	Status      string      `json:"status"`
	StartedAt   time.Time   `json:"startedAt"`
	CompletedAt *time.Time  `json:"completedAt,omitempty"`
	Case        SimulationCase `json:"case"`
	Events      []SimulationEvent `json:"events"`
	Evaluation  *Evaluation  `json:"evaluation,omitempty"`
}

type DashboardSummary struct {
	ConversationCount int              `json:"conversationCount"`
	NoteCount         int              `json:"noteCount"`
	DocumentCount     int              `json:"documentCount"`
	SimulationCount   int              `json:"simulationCount"`
	RecentConversations []Conversation `json:"recentConversations"`
	RecentNotes       []Note           `json:"recentNotes"`
	SimulationCases   []SimulationCase `json:"simulationCases"`
}

type SeedDocument struct {
	Slug    string `json:"slug"`
	Title   string `json:"title"`
	Type    string `json:"type"`
	Summary string `json:"summary"`
	Content string `json:"content"`
}

type SeedCase struct {
	Slug           string         `json:"slug"`
	Title          string         `json:"title"`
	ChiefComplaint string         `json:"chiefComplaint"`
	Difficulty     string         `json:"difficulty"`
	Data           map[string]any `json:"data"`
}
