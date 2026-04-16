package handlers

import (
	"encoding/json"
	"net/http"

	"github.com/nexus-edu/nexus/apps/api/internal/clients"
)

// VoiceHandler handles speech-to-text and text-to-speech requests.
type VoiceHandler struct {
	aiClient *clients.AIServiceClient
}

// NewVoiceHandler creates a new voice handler.
func NewVoiceHandler(aiClient *clients.AIServiceClient) *VoiceHandler {
	return &VoiceHandler{
		aiClient: aiClient,
	}
}

// SpeechToText transcribes audio to text.
func (h *VoiceHandler) SpeechToText(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	var req clients.SpeechToTextRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope(
			"invalid_request",
			"Failed to parse speech-to-text request: "+err.Error(),
		))
		return
	}

	if req.AudioBase64 == "" {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope(
			"invalid_request",
			"audio_base64 is required",
		))
		return
	}

	resp, err := h.aiClient.SpeechToText(ctx, req)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope(
			"provider_error",
			"Speech-to-text failed: "+err.Error(),
		))
		return
	}

	WriteJSON(w, http.StatusOK, resp)
}

// TextToSpeech synthesizes text to audio.
func (h *VoiceHandler) TextToSpeech(w http.ResponseWriter, r *http.Request) {
	ctx := r.Context()

	var req clients.TextToSpeechRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope(
			"invalid_request",
			"Failed to parse text-to-speech request: "+err.Error(),
		))
		return
	}

	if req.Text == "" {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope(
			"invalid_request",
			"text is required",
		))
		return
	}

	resp, err := h.aiClient.TextToSpeech(ctx, req)
	if err != nil {
		WriteJSON(w, http.StatusBadRequest, ErrorEnvelope(
			"provider_error",
			"Text-to-speech failed: "+err.Error(),
		))
		return
	}

	WriteJSON(w, http.StatusOK, resp)
}
