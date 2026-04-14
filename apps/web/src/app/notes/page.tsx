import { WorkspaceShell } from "@/components/workspace-shell";

export default function NotesPage() {
  return (
    <WorkspaceShell
      title="Notes"
      description="Create, refine, and save study notes from chats or learning resources."
    >
      <section className="panel">
        <p className="eyebrow">Next slice</p>
        <h3>Saved notes and note transforms will appear here.</h3>
        <p>
          The final MVP will let students keep manual notes and AI-generated versions side by side
          for revision.
        </p>
      </section>
    </WorkspaceShell>
  );
}

