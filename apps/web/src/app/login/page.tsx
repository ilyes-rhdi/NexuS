"use client";

import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

const highlights = [
  {
    title: "Multi-agent study chat",
    description:
      "Practice frameworks, explore differentials, and turn rough thinking into structured learning.",
  },
  {
    title: "Library and notes workflow",
    description:
      "Read, summarize, simplify, and build reusable clinical reasoning notes from one workspace.",
  },
  {
    title: "Simulation with coaching",
    description:
      "Run a virtual patient consultation and review structured feedback on questioning, reasoning, and safety.",
  },
];

export default function LoginPage() {
  const router = useRouter();
  const { loading, signIn, user } = useAuth();
  const [email, setEmail] = useState("student@nexus.local");
  const [password, setPassword] = useState("Passw0rd!");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!loading && user) {
      router.replace("/dashboard");
    }
  }, [loading, router, user]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSubmitting(true);
    setError("");

    try {
      await signIn(email, password);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Unable to sign in.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="login-page">
      <section className="login-panel">
        <div className="login-copy">
          <div className="login-copy__hero">
            <p className="eyebrow">The Clinical Atelier</p>
            <h1>Clinical reasoning practice for serious medical learning.</h1>
            <p>
              The Clinical Atelier is a premium educational workspace for
              medical students and early clinicians. It supports structured
              study, intelligent note workflows, and simulated patient
              encounters while remaining clearly outside real-patient care.
            </p>
          </div>

          <div className="login-highlight-grid">
            {highlights.map((item) => (
              <article key={item.title} className="login-highlight">
                <strong>{item.title}</strong>
                <p>{item.description}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      <section className="login-panel">
        <div className="login-card">
          <div className="login-card__shell">
            <p className="eyebrow">Educational access</p>
            <h2>Enter your workspace</h2>
            <p className="login-card__hint">
              This platform supports clinical reasoning training only. It does
              not diagnose or manage real patients.
            </p>

            <form className="form-stack" onSubmit={handleSubmit}>
              <label className="field">
                <span>Email</span>
                <input
                  className="input-control"
                  type="email"
                  autoComplete="email"
                  required
                  spellCheck={false}
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                />
              </label>

              <label className="field">
                <span>Password</span>
                <input
                  className="input-control"
                  type="password"
                  autoComplete="current-password"
                  required
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                />
              </label>

              {error ? <p className="form-error">{error}</p> : null}

              <button
                className="button button--full"
                disabled={submitting || loading}
                type="submit"
              >
                {loading
                  ? "Checking session..."
                  : submitting
                    ? "Signing in..."
                    : "Open the atelier"}
              </button>
            </form>

            <div className="login-card__demo">
              <strong>Demo credentials</strong>
              <span>
                Email: <code>student@nexus.local</code>
              </span>
              <span>
                Password: <code>Passw0rd!</code>
              </span>
            </div>

            <p className="auth-helper-links">
              Need access first? <Link href="/signup">Review signup options</Link>
            </p>
          </div>
        </div>
      </section>
    </main>
  );
}
