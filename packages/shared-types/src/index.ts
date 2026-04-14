export type AgentId =
  | "orchestrator"
  | "clinical-coach"
  | "patient-simulator"
  | "librarian"
  | "notes";

export interface UserDTO {
  id: string;
  email: string;
  fullName: string;
  role: "student" | "admin";
}

export interface ConversationDTO {
  id: string;
  title: string;
  agentId: AgentId;
  createdAt: string;
  updatedAt: string;
}

export interface MessageDTO {
  id: string;
  conversationId: string;
  role: "user" | "assistant" | "system";
  content: string;
  createdAt: string;
}

export interface DocumentDTO {
  id: string;
  title: string;
  summary: string;
  type: "book" | "guideline" | "article" | "handout";
}

export interface NoteDTO {
  id: string;
  title: string;
  content: string;
  sourceDocumentId?: string | null;
  createdAt: string;
  updatedAt: string;
}

export interface SimulationCaseDTO {
  id: string;
  slug: string;
  title: string;
  chiefComplaint: string;
  difficulty: "intro" | "intermediate";
}

