import { StatePanel } from "@/components/state-panel";
import { WorkspaceShell } from "@/components/workspace-shell";

export default function Page() {
  return (
    <WorkspaceShell
      title="Library"
      description="Browse curated study resources and convert them into concise learning assets and note-ready summaries."
    >
      <StatePanel
        eyebrow="Resource library"
        title="This workspace is ready for the next product slice"
        description="This area is designed for reading, summarizing, and turning reference material into practical revision support."
        actionLabel="Open notes"
        actionHref="/notes"
      />
    </WorkspaceShell>
  );
}
