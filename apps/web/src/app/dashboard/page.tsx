"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { StatePanel } from "@/components/state-panel";
import { WorkspaceShell } from "@/components/workspace-shell";
import { DashboardSummary } from "@/lib/contracts";
import {
  formatAgentId,
  formatDifficulty,
  formatRelativeTime,
  summarizeText,
} from "@/lib/formatters";
import { fetchDashboardSummary } from "@/lib/workspace-api";

const quickActions = [
  {
    title: "Continue study chat",
    description:
      "Use the centralized multi-agent workspace to clarify frameworks and test your reasoning.",
    href: "/chat",
    cta: "Open chat",
  },
  {
    title: "Review resources",
    description:
      "Move from reading into structured note-making using the library and note actions.",
    href: "/library",
    cta: "Open library",
  },
  {
    title: "Run a simulation",
    description:
      "Practice a synthetic consultation and end with a coach-style evaluation rubric.",
    href: "/simulation",
    cta: "Start simulation",
  },
];

export default function DashboardPage() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  async function loadSummary() {
    setLoading(true);
    setError("");

    try {
      const data = await fetchDashboardSummary();
      setSummary(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load the dashboard.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadSummary();
  }, []);

  return (
    <WorkspaceShell
      title="Learning command center"
      description="Track where you are, resume active work, and move smoothly from reading to note-making to simulated practice."
      headerActions={
        <>
          <Link className="button button--secondary" href="/notes">
            Open notes
          </Link>
          <Link className="button" href="/simulation">
            Start a case
          </Link>
        </>
      }
    >
      {error ? (
        <div className="banner banner--error">
          <p>{error}</p>
          <button
            className="button button--ghost"
            onClick={() => void loadSummary()}
            type="button"
          >
            Retry
          </button>
        </div>
      ) : null}

      {loading ? (
        <StatePanel
          eyebrow="Dashboard"
          title="Loading your current study picture"
          description="We're gathering your recent conversations, notes, and available simulation cases."
        />
      ) : null}

      {!loading && !summary ? (
        <StatePanel
          eyebrow="Dashboard"
          title="Unable to build your dashboard view"
          description="Try reloading the summary to restore your current activity snapshot."
          action={
            <button
              className="button button--secondary"
              onClick={() => void loadSummary()}
              type="button"
            >
              Reload dashboard
            </button>
          }
        />
      ) : null}

      {!loading && summary ? (
        <div className="dashboard-hero">
          <div className="metric-grid">
            <article className="metric-card">
              <span>Conversations</span>
              <strong>{summary.conversationCount}</strong>
              <p>Saved reasoning threads across the multi-agent workspace.</p>
            </article>
            <article className="metric-card">
              <span>Notes</span>
              <strong>{summary.noteCount}</strong>
              <p>Editable study notes ready for refinement and transforms.</p>
            </article>
            <article className="metric-card">
              <span>Library items</span>
              <strong>{summary.documentCount}</strong>
              <p>Demo resources available for reading and note generation.</p>
            </article>
            <article className="metric-card">
              <span>Simulation sessions</span>
              <strong>{summary.simulationCount}</strong>
              <p>
                Practice encounters already stored in your educational
                workspace.
              </p>
            </article>
          </div>

          <div className="dashboard-quick-grid">
            {quickActions.map((item) => (
              <article key={item.title} className="dashboard-quick-card">
                <p className="eyebrow">Next action</p>
                <h3>{item.title}</h3>
                <p>{item.description}</p>
                <Link className="button button--secondary" href={item.href}>
                  {item.cta}
                </Link>
              </article>
            ))}
          </div>

          <div className="section-grid">
            <div className="workspace-column">
              <section className="section-card">
                <div className="section-card__header">
                  <div>
                    <p className="eyebrow">Recent chat activity</p>
                    <h3>Continue recent clinical reasoning threads</h3>
                  </div>
                  <Link className="button button--ghost" href="/chat">
                    View all
                  </Link>
                </div>

                {summary.recentConversations.length ? (
                  <div className="activity-list">
                    {summary.recentConversations.map((conversation) => (
                      <div
                        key={conversation.id}
                        className="activity-list__item"
                      >
                        <div>
                          <strong>{conversation.title}</strong>
                          <span className="activity-list__meta">
                            {formatAgentId(conversation.agentId)} / updated{" "}
                            {formatRelativeTime(conversation.updatedAt)}
                          </span>
                        </div>
                        <Link
                          className="button button--secondary"
                          href={`/chat?conversationId=${conversation.id}`}
                        >
                          Resume
                        </Link>
                      </div>
                    ))}
                  </div>
                ) : (
                  <StatePanel
                    compact
                    eyebrow="No chat history yet"
                    title="Start your first reasoning thread"
                    description="Begin with the chat workspace to build frameworks, summarize topics, or generate study notes."
                    actionLabel="Open chat"
                    actionHref="/chat"
                  />
                )}
              </section>

              <section className="section-card">
                <div className="section-card__header">
                  <div>
                    <p className="eyebrow">Notes in progress</p>
                    <h3>Return to your saved study materials</h3>
                  </div>
                  <Link className="button button--ghost" href="/notes">
                    Open notes
                  </Link>
                </div>

                {summary.recentNotes.length ? (
                  <div className="activity-list">
                    {summary.recentNotes.map((note) => (
                      <div key={note.id} className="activity-list__item">
                        <div>
                          <strong>{note.title}</strong>
                          <span className="activity-list__meta">
                            {summarizeText(
                              note.content || "Saved study note",
                              110,
                            )}
                          </span>
                        </div>
                        <div className="notes-status">
                          <span className="pill pill--subtle">
                            {formatRelativeTime(note.updatedAt)}
                          </span>
                          <Link
                            className="button button--ghost"
                            href={`/notes?noteId=${note.id}`}
                          >
                            Open
                          </Link>
                        </div>
                      </div>
                    ))}
                  </div>
                ) : (
                  <StatePanel
                    compact
                    eyebrow="No saved notes yet"
                    title="Create a study note from a resource"
                    description="Open the library to generate a note from a document, then continue editing it in the notes workspace."
                    actionLabel="Open library"
                    actionHref="/library"
                  />
                )}
              </section>
            </div>

            <div className="workspace-column">
              <section className="section-card">
                <div className="section-card__header">
                  <div>
                    <p className="eyebrow">Available cases</p>
                    <h3>Choose your next simulation</h3>
                  </div>
                  <Link className="button button--ghost" href="/simulation">
                    All cases
                  </Link>
                </div>

                {summary.simulationCases.length ? (
                  <div className="resource-list">
                    {summary.simulationCases.map((simulationCase) => (
                      <div
                        key={simulationCase.id}
                        className="resource-list__item"
                      >
                        <div>
                          <strong>{simulationCase.title}</strong>
                          <span className="activity-list__meta">
                            {simulationCase.chiefComplaint} /{" "}
                            {formatDifficulty(simulationCase.difficulty)}
                          </span>
                        </div>
                        <Link
                          className="button button--secondary"
                          href={`/simulation?caseId=${simulationCase.id}`}
                        >
                          Launch
                        </Link>
                      </div>
                    ))}
                  </div>
                ) : (
                  <StatePanel
                    compact
                    eyebrow="Simulation"
                    title="No cases available"
                    description="Add or seed simulation cases before launching a consultation flow."
                  />
                )}
              </section>

              <section className="section-card">
                <p className="eyebrow">Study rhythm</p>
                <h3>Suggested workflow for this session</h3>
                <p>
                  Review a resource, create or refine a note, then test the same
                  reasoning pattern in simulation and compare your questioning
                  against the coach feedback.
                </p>
                <div className="notes-status">
                  <span className="pill">Learn</span>
                  <span className="pill">Summarize</span>
                  <span className="pill">Practice</span>
                  <span className="pill">Reflect</span>
                </div>
              </section>
            </div>
          </div>
        </div>
      ) : null}
    </WorkspaceShell>
  );
}
