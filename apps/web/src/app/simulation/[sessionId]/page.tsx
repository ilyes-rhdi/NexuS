"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";

import { EvaluationReport } from "@/components/evaluation-report";
import { StatePanel } from "@/components/state-panel";
import { WorkspaceShell } from "@/components/workspace-shell";
import { SimulationSession } from "@/lib/contracts";
import {
  formatDifficulty,
  formatRelativeTime,
  formatTimestamp,
} from "@/lib/formatters";
import {
  createSimulationTurn,
  fetchSimulationSession,
  finalizeSimulationSession,
} from "@/lib/workspace-api";

function getCaseData(session: SimulationSession | null) {
  return (session?.case.data ?? {}) as {
    appearance?: string;
    openingStatement?: string;
    persona?: {
      name?: string;
      age?: number;
      gender?: string;
      occupation?: string;
      demeanor?: string;
    };
    expectedDiagnosticAxes?: string[];
    evaluationRubric?: string[];
  };
}

export default function SimulationSessionPage() {
  const params = useParams<{ sessionId: string }>();
  const sessionId = params?.sessionId;
  const transcriptEndRef = useRef<HTMLDivElement | null>(null);
  const evaluationRef = useRef<HTMLDivElement | null>(null);

  const [session, setSession] = useState<SimulationSession | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [draft, setDraft] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [finalizing, setFinalizing] = useState(false);

  const loadSession = useCallback(async () => {
    if (!sessionId) {
      return;
    }

    setLoading(true);
    setError("");

    try {
      const sessionData = await fetchSimulationSession(sessionId);
      setSession(sessionData);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to load this simulation session.",
      );
    } finally {
      setLoading(false);
    }
  }, [sessionId]);

  useEffect(() => {
    void loadSession();
  }, [loadSession]);

  useEffect(() => {
    if (transcriptEndRef.current) {
      transcriptEndRef.current.scrollIntoView({
        behavior: "smooth",
        block: "end",
      });
    }
  }, [session?.events.length]);

  useEffect(() => {
    if (session?.evaluation && evaluationRef.current) {
      evaluationRef.current.scrollIntoView({
        behavior: "smooth",
        block: "start",
      });
    }
  }, [session?.evaluation]);

  const caseData = useMemo(() => getCaseData(session), [session]);
  const hasStudentTurn = useMemo(
    () => Boolean(session?.events.some((event) => event.role === "student")),
    [session?.events],
  );

  useEffect(() => {
    if (!sessionId) {
      setError("Simulation session id is missing from the route.");
      setLoading(false);
    }
  }, [sessionId]);

  async function handleSubmitTurn() {
    if (!session || !draft.trim() || session.status === "completed") {
      return;
    }

    setSubmitting(true);
    setError("");

    try {
      const updatedSession = await createSimulationTurn(session.id, {
        content: draft.trim(),
        inputMode: "text",
      });
      setSession(updatedSession);
      setDraft("");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to send your turn.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  async function handleFinalize() {
    if (!session || session.status === "completed") {
      return;
    }

    setFinalizing(true);
    setError("");

    try {
      const evaluation = await finalizeSimulationSession(session.id);
      const refreshed = await fetchSimulationSession(session.id);
      setSession({
        ...refreshed,
        status: "completed",
        evaluation,
      });
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Unable to finalize this consultation.",
      );
    } finally {
      setFinalizing(false);
    }
  }

  return (
    <WorkspaceShell
      title="Live consultation"
      description="Interview the synthetic patient, keep your differential broad, and finish with a structured coaching review."
      headerActions={
        <>
          <Link className="button button--secondary" href="/simulation">
            All cases
          </Link>
          <button
            className="button"
            disabled={
              !session ||
              session.status === "completed" ||
              finalizing ||
              !hasStudentTurn
            }
            onClick={() => void handleFinalize()}
            type="button"
          >
            {finalizing ? "Finishing..." : "Finish consultation"}
          </button>
        </>
      }
    >
      {error ? (
        <div className="banner banner--error">
          <p>{error}</p>
          <button
            className="button button--ghost"
            onClick={() => void loadSession()}
            type="button"
          >
            Retry
          </button>
        </div>
      ) : null}

      {loading ? (
        <StatePanel
          eyebrow="Simulation"
          title="Loading consultation workspace"
          description="We're restoring the case context, transcript, and evaluation state for this session."
        />
      ) : null}

      {!loading && !session ? (
        <StatePanel
          eyebrow="Simulation"
          title="This consultation could not be loaded"
          description="The session may not exist or may no longer be available for this user."
          actionLabel="Return to simulations"
          actionHref="/simulation"
        />
      ) : null}

      {!loading && session ? (
        <div className="simulation-hero">
          <div className="simulation-session-layout">
            <section className="simulation-stage">
              <div className="simulation-stage__header">
                <div className="simulation-stage__title">
                  <p className="eyebrow">Session transcript</p>
                  <h3>{session.case.title}</h3>
                  <p>
                    {session.case.chiefComplaint} /{" "}
                    {formatDifficulty(session.case.difficulty)}
                  </p>
                </div>
                <div className="simulation-status">
                  <span
                    className={
                      session.status === "completed"
                        ? "pill pill--success"
                        : "pill"
                    }
                  >
                    {session.status === "completed" ? "Completed" : "Active"}
                  </span>
                  <span className="pill pill--subtle">
                    {session.events.length} transcript entries
                  </span>
                </div>
              </div>

              <div className="simulation-stage__notice">
                <span className="pill pill--warning">
                  Synthetic educational patient
                </span>
                <span className="pill pill--subtle">
                  Started {formatTimestamp(session.startedAt)}
                </span>
              </div>

              <div className="simulation-stage__transcript">
                {!session.events.length ? (
                  <StatePanel
                    compact
                    eyebrow="Transcript"
                    title="No turns yet"
                    description="Begin by asking the synthetic patient a focused opening question."
                  />
                ) : null}

                {session.events.map((event) => (
                  <article
                    key={event.id}
                    className={
                      event.role === "student"
                        ? "transcript-entry transcript-entry--student"
                        : "transcript-entry"
                    }
                  >
                    <div className="transcript-entry__meta">
                      <strong>
                        {event.role === "student" ? "Student" : "Patient"}
                      </strong>
                      <span>{formatRelativeTime(event.createdAt)}</span>
                    </div>
                    <p>{event.content}</p>
                  </article>
                ))}
                <div ref={transcriptEndRef} />
              </div>

              {session.status === "completed" ? (
                <StatePanel
                  compact
                  eyebrow="Consultation closed"
                  title="This simulation has been finalized"
                  description="Review the coach evaluation below or start another case from the simulations page."
                />
              ) : (
                <div className="simulation-stage__composer">
                  <label className="field">
                    <span>Your next question</span>
                    <textarea
                      className="textarea-control"
                      placeholder="Ask the patient a focused question about the history, red flags, or relevant context."
                      rows={5}
                      value={draft}
                      onChange={(event) => setDraft(event.target.value)}
                    />
                  </label>
                  <div className="simulation-stage__footer">
                    <p className="composer-support">
                      The patient reveals information progressively. Ask
                      specific, clinically useful questions before finalizing
                      the consultation.
                    </p>
                    <div className="simulation-stage__actions">
                      {!hasStudentTurn ? (
                        <span className="pill pill--subtle">
                          Add at least one student turn before finalizing
                        </span>
                      ) : null}
                      <button
                        className="button button--secondary"
                        disabled={!draft.trim() || submitting || finalizing}
                        onClick={() => void handleSubmitTurn()}
                        type="button"
                      >
                        {submitting ? "Sending..." : "Send question"}
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </section>

            <aside className="workspace-column">
              <section className="simulation-sidebar__section">
                <p className="eyebrow">Case overview</p>
                <h3>{session.case.title}</h3>
                <p>
                  {caseData.appearance ||
                    caseData.openingStatement ||
                    "Synthetic consultation case."}
                </p>
              </section>

              {caseData.persona ? (
                <section className="simulation-sidebar__section">
                  <p className="eyebrow">Patient persona</p>
                  <h4>{caseData.persona.name ?? "Virtual patient"}</h4>
                  <p>
                    {[
                      caseData.persona.age
                        ? `${caseData.persona.age} years old`
                        : null,
                      caseData.persona.gender,
                      caseData.persona.occupation,
                    ]
                      .filter(Boolean)
                      .join(" / ")}
                  </p>
                  {caseData.persona.demeanor ? (
                    <p>{caseData.persona.demeanor}</p>
                  ) : null}
                </section>
              ) : null}

              {caseData.expectedDiagnosticAxes?.length ? (
                <section className="simulation-sidebar__section">
                  <p className="eyebrow">Diagnostic axes</p>
                  <div className="notes-status">
                    {caseData.expectedDiagnosticAxes.map((axis) => (
                      <span key={axis} className="pill pill--subtle">
                        {axis}
                      </span>
                    ))}
                  </div>
                </section>
              ) : null}

              {caseData.evaluationRubric?.length ? (
                <section className="simulation-sidebar__section">
                  <p className="eyebrow">Coach rubric</p>
                  <ul className="detail-list">
                    {caseData.evaluationRubric.map((criterion) => (
                      <li key={criterion}>{criterion}</li>
                    ))}
                  </ul>
                </section>
              ) : null}
            </aside>
          </div>

          <div ref={evaluationRef}>
            {session.evaluation ? (
              <EvaluationReport evaluation={session.evaluation} />
            ) : (
              <StatePanel
                eyebrow="Coach feedback"
                title="Finish the consultation to unlock evaluation"
                description="Once you're satisfied with your history-taking, finalize the case to see strengths, missed questions, safety concerns, and rubric scores."
              />
            )}
          </div>
        </div>
      ) : null}
    </WorkspaceShell>
  );
}
