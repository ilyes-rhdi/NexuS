export type User = {
  id: string;
  email: string;
  fullName: string;
  role: "student" | "admin";
};

export type Agent = {
  id:
    | "orchestrator"
    | "clinical-coach"
    | "patient-simulator"
    | "librarian"
    | "notes";
  name: string;
  description: string;
  createdAt?: string;
};

export type Conversation = {
  id: string;
  title: string;
  agentId: Agent["id"];
  createdAt: string;
  updatedAt: string;
};

export type Message = {
  id: string;
  conversationId: string;
  role: "user" | "assistant" | "system";
  content: string;
  status: "pending" | "streaming" | "complete" | "failed";
  createdAt: string;
};

export type Document = {
  id: string;
  slug: string;
  title: string;
  type: string;
  summary: string;
  content: string;
  createdAt: string;
};

export type Note = {
  id: string;
  userId: string;
  sourceDocumentId?: string | null;
  title: string;
  content: string;
  createdAt: string;
  updatedAt: string;
};

export type SimulationCase = {
  id: string;
  slug: string;
  title: string;
  chiefComplaint: string;
  difficulty: string;
  data?: Record<string, unknown>;
  createdAt?: string;
};

export type SimulationEvent = {
  id: string;
  sessionId: string;
  role: "student" | "patient" | "coach";
  content: string;
  inputMode: "text" | "voice";
  createdAt: string;
};

export type Evaluation = {
  id: string;
  sessionId: string;
  strengths: string[];
  missingQuestions: string[];
  reasoningFeedback: string;
  safetyConcerns: string[];
  suggestedImprovement: string;
  overallScore: number;
  criteria: Record<string, number>;
  createdAt: string;
};

export type SimulationSession = {
  id: string;
  userId: string;
  caseId: string;
  status: "active" | "completed";
  startedAt: string;
  completedAt?: string | null;
  case: SimulationCase;
  events: SimulationEvent[];
  evaluation?: Evaluation | null;
};

export type DashboardSummary = {
  conversationCount: number;
  noteCount: number;
  documentCount: number;
  simulationCount: number;
  recentConversations: Conversation[];
  recentNotes: Note[];
  simulationCases: SimulationCase[];
};
