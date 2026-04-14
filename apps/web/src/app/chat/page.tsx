import { WorkspaceShell } from "@/components/workspace-shell";

export default function ChatPage() {
  return (
    <WorkspaceShell
      title="Centralized Chat"
      description="This workspace will host the orchestrator, librarian, and notes agents."
    >
      <section className="panel">
        <p className="eyebrow">Next slice</p>
        <h3>Streaming chat is being wired to the Go backend.</h3>
        <p>
          The page shell is ready. The next milestone will add conversation lists, agent selection,
          message persistence, and streamed assistant replies.
        </p>
      </section>
    </WorkspaceShell>
  );
}

