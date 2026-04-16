package handlers

import (
	"encoding/json"
	"net/http"

	"github.com/go-chi/chi/v5"

	authmiddleware "github.com/nexus-edu/nexus/apps/api/internal/httpserver/middleware"
	"github.com/nexus-edu/nexus/apps/api/internal/service"
)

type SimulationHandler struct {
	simulationService *service.SimulationService
}

func NewSimulationHandler(simulationService *service.SimulationService) *SimulationHandler {
	return &SimulationHandler{simulationService: simulationService}
}

type createSessionRequest struct {
	CaseID string `json:"caseId"`
}

type createTurnRequest struct {
	Content   string `json:"content"`
	InputMode string `json:"inputMode"`
}

func (h *SimulationHandler) ListCases(w http.ResponseWriter, r *http.Request) {
	cases, err := h.simulationService.ListCases(r.Context())
	if err != nil {
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("cases_failed", "Unable to load simulation cases."))
		return
	}
	WriteJSON(w, http.StatusOK, map[string]any{"cases": cases})
}

func (h *SimulationHandler) CreateSession(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	var req createSessionRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid simulation payload."))
		return
	}

	session, err := h.simulationService.StartSession(r.Context(), claims.UserID, req.CaseID)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("session_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusCreated, map[string]any{"session": session})
}

func (h *SimulationHandler) GetSession(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	sessionID := chi.URLParam(r, "sessionId")
	session, err := h.simulationService.GetSession(r.Context(), claims.UserID, sessionID)
	if err != nil {
		WriteJSON(w, http.StatusNotFound, ErrorEnvelope("session_not_found", "Simulation session not found."))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"session": session})
}

func (h *SimulationHandler) CreateTurn(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	var req createTurnRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid turn payload."))
		return
	}
	if req.InputMode == "" {
		req.InputMode = "text"
	}

	sessionID := chi.URLParam(r, "sessionId")
	session, err := h.simulationService.CreateTurn(r.Context(), claims.UserID, sessionID, req.Content, req.InputMode)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("turn_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"session": session})
}

func (h *SimulationHandler) Finalize(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	sessionID := chi.URLParam(r, "sessionId")
	evaluation, err := h.simulationService.Finalize(r.Context(), claims.UserID, sessionID)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("finalize_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"evaluation": evaluation})
}

