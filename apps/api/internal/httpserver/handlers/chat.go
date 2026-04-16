package handlers

import (
	"encoding/json"
	"fmt"
	"net/http"
	"strings"
	"time"

	"github.com/go-chi/chi/v5"

	authmiddleware "github.com/nexus-edu/nexus/apps/api/internal/httpserver/middleware"
	"github.com/nexus-edu/nexus/apps/api/internal/service"
)

type ChatHandler struct {
	chatService *service.ChatService
}

func NewChatHandler(chatService *service.ChatService) *ChatHandler {
	return &ChatHandler{chatService: chatService}
}

type createConversationRequest struct {
	Title   string `json:"title"`
	AgentID string `json:"agentId"`
}

type createMessageRequest struct {
	AgentID string `json:"agentId"`
	Content string `json:"content"`
}

func (h *ChatHandler) ListAgents(w http.ResponseWriter, r *http.Request) {
	agents, err := h.chatService.ListAgents(r.Context())
	if err != nil {
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("agents_failed", "Unable to load agents."))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"agents": agents})
}

func (h *ChatHandler) ListConversations(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	conversations, err := h.chatService.ListConversations(r.Context(), claims.UserID)
	if err != nil {
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("conversations_failed", "Unable to load conversations."))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"conversations": conversations})
}

func (h *ChatHandler) CreateConversation(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	var req createConversationRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid conversation payload."))
		return
	}

	conversation, err := h.chatService.CreateConversation(r.Context(), claims.UserID, req.Title, req.AgentID)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("create_conversation_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusCreated, map[string]any{"conversation": conversation})
}

func (h *ChatHandler) ListMessages(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	conversationID := chi.URLParam(r, "conversationId")
	messages, err := h.chatService.ListMessages(r.Context(), claims.UserID, conversationID)
	if err != nil {
		status := http.StatusInternalServerError
		if err == service.ErrConversationNotFound {
			status = http.StatusNotFound
		}
		WriteJSON(w, status, ErrorEnvelope("messages_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusOK, map[string]any{"messages": messages})
}

func (h *ChatHandler) CreateMessage(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	var req createMessageRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("invalid_json", "Invalid message payload."))
		return
	}

	conversationID := chi.URLParam(r, "conversationId")
	userMessage, assistantMessage, err := h.chatService.CreateTurn(r.Context(), claims.UserID, conversationID, req.AgentID, req.Content)
	if err != nil {
		status := http.StatusBadRequest
		if err == service.ErrConversationNotFound {
			status = http.StatusNotFound
		}
		WriteJSON(w, status, ErrorEnvelope("message_failed", err.Error()))
		return
	}

	WriteJSON(w, http.StatusCreated, map[string]any{
		"userMessage":      userMessage,
		"assistantMessage": assistantMessage,
	})
}

func (h *ChatHandler) StreamAssistant(w http.ResponseWriter, r *http.Request) {
	claims, ok := authmiddleware.ClaimsFromContext(r.Context())
	if !ok {
		WriteJSON(w, http.StatusUnauthorized, ErrorEnvelope("unauthorized", "You need to sign in first."))
		return
	}

	conversationID := chi.URLParam(r, "conversationId")
	assistantMessageID := r.URL.Query().Get("assistantMessageId")
	if assistantMessageID == "" {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope("missing_message", "assistantMessageId is required."))
		return
	}

	flusher, ok := w.(http.Flusher)
	if !ok {
		WriteJSON(w, http.StatusInternalServerError, ErrorEnvelope("stream_failed", "Streaming is not supported."))
		return
	}

	w.Header().Set("Content-Type", "text/event-stream")
	w.Header().Set("Cache-Control", "no-cache")
	w.Header().Set("Connection", "keep-alive")

	message, err := h.chatService.GenerateAssistant(r.Context(), claims.UserID, conversationID, assistantMessageID)
	if err != nil {
		fmt.Fprintf(w, "event: error\ndata: %s\n\n", jsonString(err.Error()))
		flusher.Flush()
		return
	}

	for _, chunk := range splitStreamContent(message.Content) {
		fmt.Fprintf(w, "event: chunk\ndata: %s\n\n", jsonString(chunk))
		flusher.Flush()
		time.Sleep(18 * time.Millisecond)
	}
	fmt.Fprintf(w, "event: done\ndata: %s\n\n", jsonString(message.Content))
	flusher.Flush()
}

func splitStreamContent(content string) []string {
	if content == "" {
		return []string{""}
	}

	parts := strings.Fields(content)
	chunks := make([]string, 0, len(parts))
	for _, part := range parts {
		chunks = append(chunks, part+" ")
	}
	return chunks
}

func jsonString(value string) string {
	encoded, _ := json.Marshal(value)
	return string(encoded)
}

