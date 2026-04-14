import { WorkspaceShell } from "@/components/workspace-shell";

export default function LibraryPage() {
  return (
    <WorkspaceShell
      title="Library"
      description="Browse resources and convert them into concise learning assets."
    >
      <section className="panel">
        <p className="eyebrow">Next slice</p>
        <h3>Document browsing and AI transforms land here.</h3>
        <p>
          This route will soon show demo resources, quick summaries, and note-generation actions
          backed by the AI service.
        </p>
      </section>
    </WorkspaceShell>
  );
}

