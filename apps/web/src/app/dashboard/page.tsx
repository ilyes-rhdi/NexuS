import Link from "next/link";

import { WorkspaceShell } from "@/components/workspace-shell";

const cards = [
  {
    title: "Centralized Chat",
    text: "Ask orchestrator, library, and notes agents for guided study support.",
    href: "/chat",
  },
  {
    title: "Library and Notes",
    text: "Browse demo resources and turn them into reusable study notes.",
    href: "/library",
  },
  {
    title: "Clinical Simulation",
    text: "Run a virtual patient encounter and review coaching feedback afterward.",
    href: "/simulation/demo",
  },
];

export default function DashboardPage() {
  return (
    <WorkspaceShell
      title="Dashboard"
      description="Your main hub for study, simulation, and reflection."
    >
      <div className="card-grid">
        {cards.map((card) => (
          <article key={card.title} className="panel">
            <p className="eyebrow">MVP module</p>
            <h3>{card.title}</h3>
            <p>{card.text}</p>
            <Link href={card.href} className="button button--ghost">
              Open
            </Link>
          </article>
        ))}
      </div>
      <section className="panel panel--notice">
        <p className="eyebrow">Scope note</p>
        <h3>Educational-only environment</h3>
        <p>
          This platform is intentionally framed for learning and reflection. It does not provide
          real-patient diagnosis, emergency triage, or treatment advice.
        </p>
      </section>
    </WorkspaceShell>
  );
}

