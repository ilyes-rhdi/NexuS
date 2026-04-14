package domain

import "time"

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

