import { StatePanel } from "@/components/state-panel";
import { WorkspaceShell } from "@/components/workspace-shell";

export default function Page() {
  return (
    <WorkspaceShell
      title="Centralized chat"
      description="Continue multi-agent reasoning threads, clarify frameworks, and turn rough thoughts into structured study outputs."
    >
      <StatePanel
        eyebrow="Reasoning workspace"
        title="This workspace is ready for the next product slice"
        description="Use the orchestrator, librarian, notes assistant, and clinical coach to move from uncertainty to a clearer diagnostic path."
        actionLabel="Open dashboard"
        actionHref="/dashboard"
      />
    </WorkspaceShell>
  );
}
