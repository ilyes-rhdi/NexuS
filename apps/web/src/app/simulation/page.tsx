"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState } from "react";

import { StatePanel } from "@/components/state-panel";
import { WorkspaceShell } from "@/components/workspace-shell";
import { SimulationCase } from "@/lib/contracts";
import { formatDifficulty, formatRelativeTime } from "@/lib/formatters";
import { createSimulationSession, fetchSimulationCases } from "@/lib/workspace-api";

export default function SimulationPage() {
  const router = useRouter();
  const [requestedCaseId, setRequestedCaseId] = useState<string | null>(null);

  const [cases, setCases] = useState<SimulationCase[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [launchingCaseId, setLaunchingCaseId] = useState<string | null>(null);

  async function loadCases() {
    setLoading(true);
    setError("");

    try {
      const data = await fetchSimulationCases();
      setCases(data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to load simulation cases.",
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    void loadCases();
  }, []);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    setRequestedCaseId(params.get("caseId"));
  }, []);

  const launchCase = useCallback(async (caseId: string) => {
    setLaunchingCaseId(caseId);
    setError("");

    try {
      const session = await createSimulationSession(caseId);
      router.push(`/simulation/${session.id}`);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Unable to start this consultation.",
      );
      setLaunchingCaseId(null);
    }
  }, [router]);

  useEffect(() => {
    if (
      requestedCaseId &&
      cases.some((item) => item.id === requestedCaseId) &&
      !launchingCaseId
    ) {
      void launchCase(requestedCaseId);
    }
  }, [requestedCaseId, cases, launchingCaseId, launchCase]);

  return (
    <WorkspaceShell
      title="Clinical simulations"
      description="Select a case to begin your diagnostic simulation with adaptive AI coaching."
      headerActions={
        <Link className="button" href="/chat">
          Ask the coaches
        </Link>
      }
    >
      {error ? (
        <div className="banner banner--error">
          <p>{error}</p>
          <button
            className="button button--ghost"
            onClick={() => void loadCases()}
            type="button"
          >
            Retry
          </button>
        </div>
      ) : null}

      {loading ? (
        <StatePanel
          eyebrow="Simulations"
          title="Loading available cases"
          description="We're retrieving your case library and available simulations."
        />
      ) : cases.length === 0 ? (
        <StatePanel
          eyebrow="Simulations"
          title="No cases available"
          description="Check back soon for new clinical simulation cases, or contact your instructor."
        />
      ) : (
        <div className="simulation-hero">
          <div className="simulation-case-grid">
            {cases.map((caseItem) => {
              const isLaunching = launchingCaseId === caseItem.id;

              return (
                <article key={caseItem.id} className="case-card">
                  <strong>{caseItem.title}</strong>
                  <p>{caseItem.chiefComplaint}</p>
                  <div className="case-card__meta">
                    <span className="pill pill--subtle">
                      {formatDifficulty(caseItem.difficulty)}
                    </span>
                    <span className="pill pill--subtle">
                      {formatRelativeTime(caseItem.createdAt || "")}
                    </span>
                  </div>
                  <button
                    className="button button--secondary"
                    type="button"
                    disabled={Boolean(launchingCaseId)}
                    onClick={() => void launchCase(caseItem.id)}
                  >
                    {isLaunching ? "Preparing case..." : "Start case"}
                  </button>
                </article>
              );
            })}
          </div>
        </div>
      )}
    </WorkspaceShell>
  );
}
