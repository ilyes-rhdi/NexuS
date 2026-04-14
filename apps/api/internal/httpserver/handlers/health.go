package handlers

import (
	"net/http"

	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

type HealthHandler struct {
	store *repository.Store
}

func NewHealthHandler(store *repository.Store) *HealthHandler {
	return &HealthHandler{store: store}
}

func (h *HealthHandler) Get(w http.ResponseWriter, r *http.Request) {
	if err := h.store.Ping(r.Context()); err != nil {
		WriteJSON(w, http.StatusServiceUnavailable, map[string]any{
			"status": "degraded",
			"checks": map[string]any{
				"database": "down",
			},
		})
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{
		"status": "ok",
		"checks": map[string]any{
			"database": "up",
		},
	})
}

