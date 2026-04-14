package service

import (
	"context"
	"errors"

	"golang.org/x/crypto/bcrypt"

	"github.com/nexus-edu/nexus/apps/api/internal/auth"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

var ErrInvalidCredentials = errors.New("invalid email or password")

type AuthService struct {
	store        *repository.Store
	tokenManager *auth.TokenManager
}

func NewAuthService(store *repository.Store, tokenManager *auth.TokenManager) *AuthService {
	return &AuthService{
		store:        store,
		tokenManager: tokenManager,
	}
}

func (s *AuthService) Login(ctx context.Context, email, password string) (domain.User, string, error) {
	user, err := s.store.GetUserByEmail(ctx, email)
	if err != nil {
		return domain.User{}, "", ErrInvalidCredentials
	}

	if err := bcrypt.CompareHashAndPassword([]byte(user.PasswordHash), []byte(password)); err != nil {
		return domain.User{}, "", ErrInvalidCredentials
	}

	token, err := s.tokenManager.Issue(user)
	if err != nil {
		return domain.User{}, "", err
	}

	user.PasswordHash = ""
	return user, token, nil
}

func (s *AuthService) CurrentUser(ctx context.Context, userID string) (domain.User, error) {
	user, err := s.store.GetUserByID(ctx, userID)
	if err != nil {
		return domain.User{}, err
	}

	user.PasswordHash = ""
	return user, nil
}

