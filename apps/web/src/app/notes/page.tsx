import { StatePanel } from "@/components/state-panel";
import { WorkspaceShell } from "@/components/workspace-shell";

export default function Page() {
  return (
    <WorkspaceShell
      title="Notes"
      description="Create, refine, and save study notes from chats, simulations, or learning resources."
    >
      <StatePanel
        eyebrow="Study notes"
        title="This workspace is ready for the next product slice"
        description="Keep manual notes and AI-transformed versions together so your reasoning stays reviewable and reusable."
        actionLabel="Open library"
        actionHref="/library"
      />
    </WorkspaceShell>
  );
}
