import { apiFetch } from "@/lib/api";
import {
  Agent,
  Conversation,
  DashboardSummary,
  Document,
  Evaluation,
  Message,
  Note,
  SimulationCase,
  SimulationSession,
} from "@/lib/contracts";

export function fetchDashboardSummary() {
  return apiFetch<DashboardSummary>("/v1/dashboard/summary");
}

export async function fetchDocuments() {
  const data = await apiFetch<{ documents: Document[] }>("/v1/documents");
  return data.documents;
}

export async function fetchNotes() {
  const data = await apiFetch<{ notes: Note[] }>("/v1/notes");
  return data.notes;
}

export async function createNote(payload: {
  title: string;
  content: string;
  sourceDocumentId?: string | null;
}) {
  const data = await apiFetch<{ note: Note }>("/v1/notes", {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return data.note;
}

export async function updateNote(
  noteId: string,
  payload: { title: string; content: string },
) {
  const data = await apiFetch<{ note: Note }>(`/v1/notes/${noteId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
  return data.note;
}

export async function transformNote(
  noteId: string,
  payload: {
    operation:
      | "summary"
      | "rewrite"
      | "simplify"
      | "study_notes"
      | "audio_ready";
    sourceType: "document" | "note" | "text";
    sourceDocumentId?: string | null;
    text?: string;
    instructions?: string;
  },
) {
  const data = await apiFetch<{ note: Note }>(`/v1/notes/${noteId}/transform`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
  return data.note;
}

export async function fetchSimulationCases() {
  const data = await apiFetch<{ cases: SimulationCase[] }>(
    "/v1/simulation/cases",
  );
  return data.cases;
}

export async function createSimulationSession(caseId: string) {
  const data = await apiFetch<{ session: SimulationSession }>(
    "/v1/simulation/sessions",
    {
      method: "POST",
      body: JSON.stringify({ caseId }),
    },
  );
  return data.session;
}

export async function fetchSimulationSession(sessionId: string) {
  const data = await apiFetch<{ session: SimulationSession }>(
    `/v1/simulation/sessions/${sessionId}`,
  );
  return data.session;
}

export async function createSimulationTurn(
  sessionId: string,
  payload: { content: string; inputMode: "text" | "voice" },
) {
  const data = await apiFetch<{ session: SimulationSession }>(
    `/v1/simulation/sessions/${sessionId}/turns`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
  return data.session;
}

export async function finalizeSimulationSession(sessionId: string) {
  const data = await apiFetch<{ evaluation: Evaluation }>(
    `/v1/simulation/sessions/${sessionId}/finalize`,
    {
      method: "POST",
    },
  );
  return data.evaluation;
}

export async function fetchAgents() {
  const data = await apiFetch<{ agents: Agent[] }>("/v1/agents");
  return data.agents;
}

export async function fetchConversations() {
  const data = await apiFetch<{ conversations: Conversation[] }>(
    "/v1/conversations",
  );
  return data.conversations;
}

export async function createConversation(payload: {
  title: string;
  agentId: Agent["id"];
}) {
  const data = await apiFetch<{ conversation: Conversation }>(
    "/v1/conversations",
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
  return data.conversation;
}

export async function fetchMessages(conversationId: string) {
  const data = await apiFetch<{ messages: Message[] }>(
    `/v1/conversations/${conversationId}/messages`,
  );
  return data.messages;
}

export async function createMessage(
  conversationId: string,
  payload: { agentId: Agent["id"]; content: string },
) {
  return apiFetch<{ userMessage: Message; assistantMessage: Message }>(
    `/v1/conversations/${conversationId}/messages`,
    {
      method: "POST",
      body: JSON.stringify(payload),
    },
  );
}

// Voice API functions
export interface SpeechToTextResponse {
  provider: string;
  transcript: string;
  language?: string;
  duration_ms?: number;
  raw?: Record<string, unknown>;
}

export interface TextToSpeechResponse {
  provider: string;
  audio_text: string;
  voice?: string;
  audio_format: string;
  audio_base64: string;
  raw?: Record<string, unknown>;
}

export async function speechToText(payload: {
  audio_base64: string;
  mime_type?: string;
  language?: string;
}) {
  return apiFetch<SpeechToTextResponse>("/v1/voice/stt", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function textToSpeech(payload: {
  text: string;
  voice?: string;
  audio_format?: string;
}) {
  return apiFetch<TextToSpeechResponse>("/v1/voice/tts", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
