package handlers

import (
	"net/http"

	authmiddleware "github.com/nexus-edu/nexus/apps/api/internal/httpserver/middleware"
	"github.com/nexus-edu/nexus/apps/api/internal/service"
)

type DashboardHandler struct {
	dashboardService *service.DashboardService
}

func NewDashboardHandler(dashboardService *service.DashboardService) *DashboardHandler {
	return &DashboardHandler{dashboardService: dashboardService}
}

func (h *DashboardHandler) Summary(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	summary, err := h.dashboardService.Summary(r.Context(), claims.UserID)
	if err != nil {
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("dashboard_failed", "Unable to load the dashboard."))
		return
	}

	WriteJSON(w, http.StatusOK, summary)
}

