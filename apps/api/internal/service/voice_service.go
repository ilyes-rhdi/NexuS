package service

import (
	"github.com/nexus-edu/nexus/apps/api/internal/clients"
)

// VoiceService handles voice operations by delegating to the AI service client.
type VoiceService struct {
	AIClient *clients.AIServiceClient
}

// NewVoiceService creates a new voice service.
func NewVoiceService(aiClient *clients.AIServiceClient) *VoiceService {
	return &VoiceService{
		AIClient: aiClient,
	}
}
