package clients

import (
	"bytes"
	"context"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"strings"
	"time"
)

type AIServiceClient struct {
	baseURL    string
	httpClient *http.Client
}

func NewAIServiceClient(baseURL string) *AIServiceClient {
	return &AIServiceClient{
		baseURL: strings.TrimRight(baseURL, "/"),
		httpClient: &http.Client{
			Timeout: 60 * time.Second,
		},
	}
}

type ChatMessage struct {
	Role    string `json:"role"`
	Content string `json:"content"`
}

type ChatRequest struct {
	ConversationID string         `json:"conversation_id,omitempty"`
	AgentID        string         `json:"agent_id"`
	Messages       []ChatMessage  `json:"messages"`
	Context        map[string]any `json:"context,omitempty"`
	Stream         bool           `json:"stream"`
}

type ChatResponse struct {
	AgentID     string         `json:"agent_id"`
	Content     string         `json:"content"`
	Disclaimers []string       `json:"disclaimers"`
	Mode        string         `json:"mode"`
	Provider    *ProviderTrace `json:"provider,omitempty"`
}

type ProviderTrace struct {
	LLMProvider  string         `json:"llm_provider"`
	LLMModel     string         `json:"llm_model,omitempty"`
	STTProvider  string         `json:"stt_provider,omitempty"`
	TTSProvider  string         `json:"tts_provider,omitempty"`
	FallbackUsed bool           `json:"fallback_used"`
	Details      map[string]any `json:"details,omitempty"`
}

type TransformRequest struct {
	SourceType   string `json:"source_type"`
	Title        string `json:"title,omitempty"`
	Text         string `json:"text"`
	Instructions string `json:"instructions,omitempty"`
}

type TransformResponse struct {
	Operation string `json:"operation"`
	Content   string `json:"content"`
}

type SimulationEvent struct {
	Role      string `json:"role"`
	Content   string `json:"content"`
	InputMode string `json:"input_mode"`
}

type PatientTurnRequest struct {
	CaseDefinition       map[string]any    `json:"case_definition"`
	Transcript           []SimulationEvent `json:"transcript"`
	LatestStudentMessage string            `json:"latest_student_message"`
}

type PatientTurnResponse struct {
	Content        string   `json:"content"`
	RevealedTopics []string `json:"revealed_topics"`
}

type EvaluationRequest struct {
	CaseDefinition map[string]any    `json:"case_definition"`
	Transcript     []SimulationEvent `json:"transcript"`
}

type EvaluationResponse struct {
	Strengths            []string       `json:"strengths"`
	MissingQuestions     []string       `json:"missing_questions"`
	ReasoningFeedback    string         `json:"reasoning_feedback"`
	SafetyConcerns       []string       `json:"safety_concerns"`
	SuggestedImprovement string         `json:"suggested_improvement"`
	OverallScore         int            `json:"overall_score"`
	Criteria             map[string]int `json:"criteria"`
}

type SpeechToTextRequest struct {
	AudioBase64   string `json:"audio_base64,omitempty"`
	MimeType      string `json:"mime_type,omitempty"`
	Language      string `json:"language,omitempty"`
	MockTranscript string `json:"mock_transcript,omitempty"`
}

type SpeechToTextResponse struct {
	Transcript string `json:"transcript"`
	Provider   string `json:"provider"`
	Mode       string `json:"mode"`
}

type TextToSpeechRequest struct {
	Text        string `json:"text"`
	Voice       string `json:"voice,omitempty"`
	AudioFormat string `json:"audio_format,omitempty"`
}

type TextToSpeechResponse struct {
	AudioText   string `json:"audio_text"`
	AudioBase64 string `json:"audio_base64,omitempty"`
	Provider    string `json:"provider"`
	Mode        string `json:"mode"`
}

func (c *AIServiceClient) GenerateChat(ctx context.Context, request ChatRequest) (ChatResponse, error) {
	return doJSON[ChatRequest, ChatResponse](ctx, c.httpClient, c.baseURL+"/ai/v1/chat/respond", request)
}

func (c *AIServiceClient) Transform(ctx context.Context, operation string, request TransformRequest) (TransformResponse, error) {
	path := map[string]string{
		"summary":     "/ai/v1/transforms/summarize",
		"rewrite":     "/ai/v1/transforms/rewrite",
		"simplify":    "/ai/v1/transforms/simplify",
		"study_notes": "/ai/v1/transforms/study-notes",
		"audio_ready": "/ai/v1/transforms/audio-ready",
	}[operation]
	if path == "" {
		return TransformResponse{}, fmt.Errorf("unsupported transform operation: %s", operation)
	}
	return doJSON[TransformRequest, TransformResponse](ctx, c.httpClient, c.baseURL+path, request)
}

func (c *AIServiceClient) PatientTurn(ctx context.Context, request PatientTurnRequest) (PatientTurnResponse, error) {
	return doJSON[PatientTurnRequest, PatientTurnResponse](ctx, c.httpClient, c.baseURL+"/ai/v1/simulation/patient-turn", request)
}

func (c *AIServiceClient) Evaluate(ctx context.Context, request EvaluationRequest) (EvaluationResponse, error) {
	return doJSON[EvaluationRequest, EvaluationResponse](ctx, c.httpClient, c.baseURL+"/ai/v1/simulation/evaluate", request)
}

func (c *AIServiceClient) SpeechToText(ctx context.Context, request SpeechToTextRequest) (SpeechToTextResponse, error) {
	return doJSON[SpeechToTextRequest, SpeechToTextResponse](ctx, c.httpClient, c.baseURL+"/ai/v1/voice/stt", request)
}

func (c *AIServiceClient) TextToSpeech(ctx context.Context, request TextToSpeechRequest) (TextToSpeechResponse, error) {
	return doJSON[TextToSpeechRequest, TextToSpeechResponse](ctx, c.httpClient, c.baseURL+"/ai/v1/voice/tts", request)
}

func doJSON[Req any, Res any](ctx context.Context, client *http.Client, url string, request Req) (Res, error) {
	var zero Res

	payload, err := json.Marshal(request)
	if err != nil {
		return zero, fmt.Errorf("marshal request: %w", err)
	}

	httpRequest, err := http.NewRequestWithContext(ctx, http.MethodPost, url, bytes.NewReader(payload))
	if err != nil {
		return zero, fmt.Errorf("create request: %w", err)
	}
	httpRequest.Header.Set("Content-Type", "application/json")

	response, err := client.Do(httpRequest)
	if err != nil {
		return zero, fmt.Errorf("perform request: %w", err)
	}
	defer response.Body.Close()

	if response.StatusCode >= 400 {
		body, _ := io.ReadAll(response.Body)
		var errorEnvelope struct {
			Error struct {
				Message string `json:"message"`
				Code    string `json:"code"`
			} `json:"error"`
		}
		if err := json.Unmarshal(body, &errorEnvelope); err == nil && errorEnvelope.Error.Message != "" {
			return zero, fmt.Errorf("ai service returned status %d: %s", response.StatusCode, errorEnvelope.Error.Message)
		}
		return zero, fmt.Errorf("ai service returned status %d", response.StatusCode)
	}

	var decoded Res
	if err := json.NewDecoder(response.Body).Decode(&decoded); err != nil {
		return zero, fmt.Errorf("decode response: %w", err)
	}

	return decoded, nil
}
