package handlers

import (
	"encoding/json"
	"errors"
	"net/http"
	"time"

	"github.com/nexus-edu/nexus/apps/api/internal/auth"
	"github.com/nexus-edu/nexus/apps/api/internal/config"
	authmiddleware "github.com/nexus-edu/nexus/apps/api/internal/httpserver/middleware"
	"github.com/nexus-edu/nexus/apps/api/internal/service"
)

type AuthHandler struct {
	authService *service.AuthService
	cfg         config.Config
}

func NewAuthHandler(authService *service.AuthService, cfg config.Config) *AuthHandler {
	return &AuthHandler{
		authService: authService,
		cfg:         cfg,
	}
}

type loginRequest struct {
	Email    string `json:"email"`
	Password string `json:"password"`
}

func (h *AuthHandler) Login(w http.ResponseWriter, r *http.Request) {
	var req loginRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid login payload."))
		return
	}

	user, token, err := h.authService.Login(r.Context(), req.Email, req.Password)
	if err != nil {
		if errors.Is(err, service.ErrInvalidCredentials) {
			WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("invalid_credentials", "Email or password is incorrect."))
			return
		}
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("login_failed", "Unable to sign in right now."))
		return
	}

	http.SetCookie(w, &http.Cookie{
		Name:     auth.SessionCookieName,
		Value:    token,
		Path:     "/",
		HttpOnly: true,
		SameSite: http.SameSiteLaxMode,
		Secure:   h.cfg.AppEnv == "production",
		Expires:  time.Now().Add(h.cfg.JWTTTL),
	})

	WriteJSON(w, http.StatusOK, map[string]any{"user": user})
}

func (h *AuthHandler) Logout(w http.ResponseWriter, _ *http.Request) {
	http.SetCookie(w, &http.Cookie{
		Name:     auth.SessionCookieName,
		Value:    "",
		Path:     "/",
		HttpOnly: true,
		MaxAge:   -1,
		SameSite: http.SameSiteLaxMode,
		Secure:   h.cfg.AppEnv == "production",
	})

	WriteJSON(w, http.StatusOK, map[string]any{"ok": true})
}

func (h *AuthHandler) Me(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	user, err := h.authService.CurrentUser(r.Context(), claims.UserID)
	if err != nil {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "Session is no longer valid."))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"user": user})
}

