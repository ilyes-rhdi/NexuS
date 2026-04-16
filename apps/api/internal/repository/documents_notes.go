package repository

import (
	"context"

	"github.com/jackc/pgx/v5"
	"github.com/nexus-edu/nexus/apps/api/internal/domain"
)

func (s *Store) ListDocuments(ctx context.Context) ([]domain.Document, error) {
	rows, err := s.db.Query(ctx, `
		SELECT id, slug, title, type, summary, content, created_at
		FROM documents
		ORDER BY title ASC
	`)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	items := make([]domain.Document, 0)
	for rows.Next() {
		document, err := scanDocument(rows)
		if err != nil {
			return nil, err
		}
		items = append(items, document)
	}
	return items, rows.Err()
}

func (s *Store) GetDocumentByID(ctx context.Context, id string) (domain.Document, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, slug, title, type, summary, content, created_at
		FROM documents
		WHERE id = $1
	`, id)
	return scanDocument(row)
}

func (s *Store) ListNotes(ctx context.Context, userID string) ([]domain.Note, error) {
	rows, err := s.db.Query(ctx, `
		SELECT id, user_id, source_document_id, title, content, created_at, updated_at
		FROM notes
		WHERE user_id = $1
		ORDER BY updated_at DESC
	`, userID)
	if err != nil {
		return nil, err
	}
	defer rows.Close()

	items := make([]domain.Note, 0)
	for rows.Next() {
		note, err := scanNote(rows)
		if err != nil {
			return nil, err
		}
		items = append(items, note)
	}
	return items, rows.Err()
}

func (s *Store) GetNote(ctx context.Context, userID, noteID string) (domain.Note, error) {
	row := s.db.QueryRow(ctx, `
		SELECT id, user_id, source_document_id, title, content, created_at, updated_at
		FROM notes
		WHERE id = $1 AND user_id = $2
	`, noteID, userID)
	return scanNote(row)
}

func (s *Store) CreateNote(ctx context.Context, userID, title, content string, sourceDocumentID *string) (domain.Note, error) {
	row := s.db.QueryRow(ctx, `
		INSERT INTO notes (user_id, source_document_id, title, content)
		VALUES ($1, $2, $3, $4)
		RETURNING id, user_id, source_document_id, title, content, created_at, updated_at
	`, userID, sourceDocumentID, title, content)
	return scanNote(row)
}

func (s *Store) UpdateNote(ctx context.Context, noteID, userID, title, content string) (domain.Note, error) {
	row := s.db.QueryRow(ctx, `
		UPDATE notes
		SET title = $3,
		    content = $4,
		    updated_at = NOW()
		WHERE id = $1 AND user_id = $2
		RETURNING id, user_id, source_document_id, title, content, created_at, updated_at
	`, noteID, userID, title, content)
	return scanNote(row)
}

func (s *Store) CreateNoteVersion(ctx context.Context, noteID, operation, content string) (domain.NoteVersion, error) {
	row := s.db.QueryRow(ctx, `
		INSERT INTO note_versions (note_id, operation, content)
		VALUES ($1, $2, $3)
		RETURNING id, note_id, operation, content, created_at
	`, noteID, operation, content)
	return scanNoteVersion(row)
}

func scanDocument(row pgx.Row) (domain.Document, error) {
	var document domain.Document
	if err := row.Scan(
		&document.ID,
		&document.Slug,
		&document.Title,
		&document.Type,
		&document.Summary,
		&document.Content,
		&document.CreatedAt,
	); err != nil {
		return domain.Document{}, err
	}
	return document, nil
}

func scanNote(row pgx.Row) (domain.Note, error) {
	var note domain.Note
	if err := row.Scan(
		&note.ID,
		&note.UserID,
		&note.SourceDocumentID,
		&note.Title,
		&note.Content,
		&note.CreatedAt,
		&note.UpdatedAt,
	); err != nil {
		return domain.Note{}, err
	}
	return note, nil
}

func scanNoteVersion(row pgx.Row) (domain.NoteVersion, error) {
	var noteVersion domain.NoteVersion
	if err := row.Scan(
		&noteVersion.ID,
		&noteVersion.NoteID,
		&noteVersion.Operation,
		&noteVersion.Content,
		&noteVersion.CreatedAt,
	); err != nil {
		return domain.NoteVersion{}, err
	}
	return noteVersion, nil
}

