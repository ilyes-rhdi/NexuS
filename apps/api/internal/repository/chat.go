package repository

import (
	"context"
	"fmt"

	"github.com/jackc/pgx/v5"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
)

func (s *Store) ListConversations(ctx context.Context, userID string) ([]domain.Conversation, error) {
	rows, err := s.db.Query(ctx, `
		SELECT id, user_id, title, agent_id, created_at, updated_at
		FROM conversations
		WHERE user_id = $1
		ORDER BY updated_at DESC
	`, userID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	items := make([]domain.Conversation, 0)
	for rows.Next() {
		conversation, err := scanConversation(rows)
		if err != nil {
			return nil, err
		}
		items = append(items, conversation)
	}

	return items, rows.Err()
}

func (s *Store) GetConversation(ctx context.Context, userID, conversationID string) (domain.Conversation, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, user_id, title, agent_id, created_at, updated_at
		FROM conversations
		WHERE id = $1 AND user_id = $2
	`, conversationID, userID)

	return scanConversation(row)
}

func (s *Store) CreateConversation(ctx context.Context, userID, title, agentID string) (domain.Conversation, error) {
	row := s.db.QueryRow(ctx, `
		INSERT INTO conversations (user_id, title, agent_id)
		VALUES ($1, $2, $3)
		RETURNING id, user_id, title, agent_id, created_at, updated_at
	`, userID, title, agentID)

	return scanConversation(row)
}

func (s *Store) UpdateConversation(ctx context.Context, conversationID, title, agentID string) error {
	_, err := s.db.Exec(ctx, `
		UPDATE conversations
		SET title = $2,
		    agent_id = $3,
		    updated_at = NOW()
		WHERE id = $1
	`, conversationID, title, agentID)
	return err
}

func (s *Store) TouchConversation(ctx context.Context, conversationID string) error {
	_, err := s.db.Exec(ctx, `
		UPDATE conversations
		SET updated_at = NOW()
		WHERE id = $1
	`, conversationID)
	return err
}

func (s *Store) ListMessages(ctx context.Context, conversationID string) ([]domain.Message, error) {
	rows, err := s.db.Query(ctx, `
		SELECT id, conversation_id, role, content, status, created_at
		FROM messages
		WHERE conversation_id = $1
		ORDER BY created_at ASC
	`, conversationID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	items := make([]domain.Message, 0)
	for rows.Next() {
		message, err := scanMessage(rows)
		if err != nil {
			return nil, err
		}
		items = append(items, message)
	}

	return items, rows.Err()
}

func (s *Store) GetMessage(ctx context.Context, messageID string) (domain.Message, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, conversation_id, role, content, status, created_at
		FROM messages
		WHERE id = $1
	`, messageID)

	return scanMessage(row)
}

func (s *Store) CreateMessage(ctx context.Context, conversationID, role, content, status string) (domain.Message, error) {
	row := s.db.QueryRow(ctx, `
		INSERT INTO messages (conversation_id, role, content, status)
		VALUES ($1, $2, $3, $4)
		RETURNING id, conversation_id, role, content, status, created_at
	`, conversationID, role, content, status)

	message, err := scanMessage(row)
	if err != nil {
		return domain.Message{}, err
	}

	if err := s.TouchConversation(ctx, conversationID); err != nil {
		return domain.Message{}, err
	}

	return message, nil
}

func (s *Store) UpdateMessage(ctx context.Context, messageID, content, status string) (domain.Message, error) {
	row := s.db.QueryRow(ctx, `
		UPDATE messages
		SET content = $2,
		    status = $3
		WHERE id = $1
		RETURNING id, conversation_id, role, content, status, created_at
	`, messageID, content, status)

	return scanMessage(row)
}

func scanConversation(row pgx.Row) (domain.Conversation, error) {
	var conversation domain.Conversation
	if err := row.Scan(
		&conversation.ID,
		&conversation.UserID,
		&conversation.Title,
		&conversation.AgentID,
		&conversation.CreatedAt,
		&conversation.UpdatedAt,
	); err != nil {
		return domain.Conversation{}, err
	}
	return conversation, nil
}

func scanMessage(row pgx.Row) (domain.Message, error) {
	var message domain.Message
	if err := row.Scan(
		&message.ID,
		&message.ConversationID,
		&message.Role,
		&message.Content,
		&message.Status,
		&message.CreatedAt,
	); err != nil {
		return domain.Message{}, err
	}
	return message, nil
}

func GenerateConversationTitle(content string) string {
	if content == "" {
		return "New conversation"
	}

	runes := []rune(content)
	if len(runes) > 48 {
		return string(runes[:48]) + "..."
	}

	return content
}

func EnsureAgent(agentID string) error {
	switch agentID {
	case "orchestrator", "librarian", "notes", "patient-simulator", "clinical-coach":
		return nil
	default:
		return fmt.Errorf("unknown agent: %s", agentID)
	}
}

