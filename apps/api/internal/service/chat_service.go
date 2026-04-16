package service

import (
	"context"
	"errors"
	"log"
	"strings"

	"github.com/jackc/pgx/v5"

	"github.com/nexus-edu/nexus/apps/api/internal/clients"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
	"github.com/nexus-edu/nexus/apps/api/internal/repository"
)

var ErrConversationNotFound = errors.New("conversation not found")

type ChatService struct {
	store    *repository.Store
	aiClient *clients.AIServiceClient
}

func NewChatService(store *repository.Store, aiClient *clients.AIServiceClient) *ChatService {
	return &ChatService{
		store:    store,
		aiClient: aiClient,
	}
}

func (s *ChatService) ListAgents(ctx context.Context) ([]domain.Agent, error) {
	return s.store.ListAgents(ctx)
}

func (s *ChatService) ListConversations(ctx context.Context, userID string) ([]domain.Conversation, error) {
	return s.store.ListConversations(ctx, userID)
}

func (s *ChatService) CreateConversation(ctx context.Context, userID, title, agentID string) (domain.Conversation, error) {
	title = strings.TrimSpace(title)
	if err := repository.EnsureAgent(agentID); err != nil {
		return domain.Conversation{}, err
	}
	if title == "" {
		title = "New conversation"
	}
	return s.store.CreateConversation(ctx, userID, title, agentID)
}

func (s *ChatService) ListMessages(ctx context.Context, userID, conversationID string) ([]domain.Message, error) {
	if _, err := s.store.GetConversation(ctx, userID, conversationID); err != nil {
		if errors.Is(err, pgx.ErrNoRows) {
			return nil, ErrConversationNotFound
		}
		return nil, err
	}
	return s.store.ListMessages(ctx, conversationID)
}

func (s *ChatService) CreateTurn(ctx context.Context, userID, conversationID, agentID, content string) (domain.Message, domain.Message, error) {
	content = strings.TrimSpace(content)
	if content == "" {
		return domain.Message{}, domain.Message{}, errors.New("message content cannot be empty")
	}

	conversation, err := s.store.GetConversation(ctx, userID, conversationID)
	if err != nil {
		if errors.Is(err, pgx.ErrNoRows) {
			return domain.Message{}, domain.Message{}, ErrConversationNotFound
		}
		return domain.Message{}, domain.Message{}, err
	}

	if err := repository.EnsureAgent(agentID); err != nil {
		return domain.Message{}, domain.Message{}, err
	}

	if conversation.Title == "New conversation" {
		if err := s.store.UpdateConversation(ctx, conversationID, repository.GenerateConversationTitle(content), agentID); err != nil {
			return domain.Message{}, domain.Message{}, err
		}
	} else if conversation.AgentID != agentID {
		if err := s.store.UpdateConversation(ctx, conversationID, conversation.Title, agentID); err != nil {
			return domain.Message{}, domain.Message{}, err
		}
	}

	userMessage, err := s.store.CreateMessage(ctx, conversationID, "user", content, "complete")
	if err != nil {
		return domain.Message{}, domain.Message{}, err
	}

	assistantMessage, err := s.store.CreateMessage(ctx, conversationID, "assistant", "", "pending")
	if err != nil {
		return domain.Message{}, domain.Message{}, err
	}

	return userMessage, assistantMessage, nil
}

func (s *ChatService) GenerateAssistant(ctx context.Context, userID, conversationID, assistantMessageID string) (domain.Message, error) {
	conversation, err := s.store.GetConversation(ctx, userID, conversationID)
	if err != nil {
		if errors.Is(err, pgx.ErrNoRows) {
			return domain.Message{}, ErrConversationNotFound
		}
		return domain.Message{}, err
	}

	assistantMessage, err := s.store.GetMessage(ctx, assistantMessageID)
	if err != nil {
		return domain.Message{}, err
	}
	if assistantMessage.ConversationID != conversation.ID {
		return domain.Message{}, errors.New("message does not belong to conversation")
	}
	if assistantMessage.Status == "complete" && assistantMessage.Content != "" {
		return assistantMessage, nil
	}

	history, err := s.store.ListMessages(ctx, conversation.ID)
	if err != nil {
		return domain.Message{}, err
	}

	chatMessages := make([]clients.ChatMessage, 0, len(history))
	for _, message := range history {
		if message.ID == assistantMessageID {
			continue
		}
		chatMessages = append(chatMessages, clients.ChatMessage{
			Role:    message.Role,
			Content: message.Content,
		})
	}

	response, err := s.aiClient.GenerateChat(ctx, clients.ChatRequest{
		ConversationID: conversation.ID,
		AgentID:        conversation.AgentID,
		Messages:       chatMessages,
		Context: map[string]any{
			"title": conversation.Title,
		},
		Stream: false,
	})
	if err != nil {
		_, _ = s.store.UpdateMessage(ctx, assistantMessageID, "The assistant could not respond right now.", "failed")
		return domain.Message{}, err
	}

	if response.Provider != nil {
		log.Printf(
			"chat_turn conversation=%s requested_agent=%s resolved_agent=%s provider=%s model=%s fallback=%t mode=%s",
			conversation.ID,
			conversation.AgentID,
			response.AgentID,
			response.Provider.LLMProvider,
			response.Provider.LLMModel,
			response.Provider.FallbackUsed,
			response.Mode,
		)
	} else {
		log.Printf(
			"chat_turn conversation=%s requested_agent=%s resolved_agent=%s provider=unknown model=unknown fallback=unknown mode=%s",
			conversation.ID,
			conversation.AgentID,
			response.AgentID,
			response.Mode,
		)
	}

	return s.store.UpdateMessage(ctx, assistantMessageID, response.Content, "complete")
}
