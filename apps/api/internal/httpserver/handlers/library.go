package handlers

import (
	"encoding/json"
	"net/http"

	"github.com/go-chi/chi/v5"

	authmiddleware "github.com/nexus-edu/nexus/apps/api/internal/httpserver/middleware"
	"github.com/nexus-edu/nexus/apps/api/internal/service"
)

type LibraryHandler struct {
	libraryService *service.LibraryService
	notesService   *service.NotesService
}

func NewLibraryHandler(libraryService *service.LibraryService, notesService *service.NotesService) *LibraryHandler {
	return &LibraryHandler{
		libraryService: libraryService,
		notesService:   notesService,
	}
}

type createNoteRequest struct {
	Title            string  `json:"title"`
	Content          string  `json:"content"`
	SourceDocumentID *string `json:"sourceDocumentId"`
}

type updateNoteRequest struct {
	Title   string `json:"title"`
	Content string `json:"content"`
}

type transformNoteRequest struct {
	Operation        string  `json:"operation"`
	SourceType       string  `json:"sourceType"`
	SourceDocumentID *string `json:"sourceDocumentId"`
	Text             string  `json:"text"`
	Instructions     string  `json:"instructions"`
}

func (h *LibraryHandler) ListDocuments(w http.ResponseWriter, r *http.Request) {
	documents, err := h.libraryService.ListDocuments(r.Context())
	if err != nil {
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("documents_failed", "Unable to load documents."))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"documents": documents})
}

func (h *LibraryHandler) GetDocument(w http.ResponseWriter, r *http.Request) {
	documentID := chi.URLParam(r, "documentId")
	document, err := h.libraryService.GetDocument(r.Context(), documentID)
	if err != nil {
		WriteJSON(w, http.StatusNotFound, ErrorEnvelope("document_not_found", "Document not found."))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"document": document})
}

func (h *LibraryHandler) ListNotes(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	notes, err := h.notesService.ListNotes(r.Context(), claims.UserID)
	if err != nil {
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("notes_failed", "Unable to load notes."))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"notes": notes})
}

func (h *LibraryHandler) CreateNote(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	var req createNoteRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid note payload."))
		return
	}

	note, err := h.notesService.CreateNote(r.Context(), claims.UserID, req.Title, req.Content, req.SourceDocumentID)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("create_note_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusCreated, map[string]any{"note": note})
}

func (h *LibraryHandler) UpdateNote(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	var req updateNoteRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid note payload."))
		return
	}

	noteID := chi.URLParam(r, "noteId")
	note, err := h.notesService.UpdateNote(r.Context(), claims.UserID, noteID, req.Title, req.Content)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("update_note_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"note": note})
}

func (h *LibraryHandler) TransformNote(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	var req transformNoteRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid transform payload."))
		return
	}

	noteID := chi.URLParam(r, "noteId")
	note, err := h.notesService.TransformNote(
		r.Context(),
		claims.UserID,
		noteID,
		req.Operation,
		req.SourceType,
		req.SourceDocumentID,
		req.Text,
		req.Instructions,
	)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("transform_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"note": note})
}

