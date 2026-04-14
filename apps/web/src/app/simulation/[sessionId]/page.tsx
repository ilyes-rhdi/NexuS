import { WorkspaceShell } from "@/components/workspace-shell";

export default async function SimulationSessionPage({
  params,
}: {
  params: Promise<{ sessionId: string }>;
}) {
  const { sessionId } = await params;

  return (
    <WorkspaceShell
      title="Clinical Simulation"
      description="Virtual patient interview view for the chest-pain and abdominal-pain demo cases."
    >
      <section className="panel">
        <p className="eyebrow">Session</p>
        <h3>{sessionId}</h3>
        <p>
          The patient-agent exchange, silent coach evaluation, and feedback summary will be wired in
          the simulation slice.
        </p>
      </section>
    </WorkspaceShell>
  );
}

