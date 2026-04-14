package repository

import (
	"context"
	"fmt"

	"github.com/jackc/pgx/v5"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
)

func (s *Store) GetUserByEmail(ctx context.Context, email string) (domain.User, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, email, password_hash, full_name, role, created_at
		FROM users
		WHERE email = $1
	`, email)

	return scanUser(row)
}

func (s *Store) GetUserByID(ctx context.Context, id string) (domain.User, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, email, password_hash, full_name, role, created_at
		FROM users
		WHERE id = $1
	`, id)

	return scanUser(row)
}

func (s *Store) UpsertUser(ctx context.Context, email, passwordHash, fullName string, role domain.UserRole) error {
	_, err := s.db.Exec(ctx, `
		INSERT INTO users (email, password_hash, full_name, role)
		VALUES ($1, $2, $3, $4)
		ON CONFLICT (email) DO UPDATE
		SET password_hash = EXCLUDED.password_hash,
		    full_name = EXCLUDED.full_name,
		    role = EXCLUDED.role
	`, email, passwordHash, fullName, role)
	if err != nil {
		return fmt.Errorf("upsert user %s: %w", email, err)
	}

	return nil
}

func scanUser(row pgx.Row) (domain.User, error) {
	var user domain.User
	if err := row.Scan(
		&user.ID,
		&user.Email,
		&user.PasswordHash,
		&user.FullName,
		&user.Role,
		&user.CreatedAt,
	); err != nil {
		return domain.User{}, err
	}

	return user, nil
}

