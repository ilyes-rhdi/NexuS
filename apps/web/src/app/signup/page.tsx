"use client";

import Link from "next/link";
import { useEffect } from "react";
import { useRouter } from "next/navigation";

import { useAuth } from "@/lib/auth-context";

export default function SignupPage() {
  const router = useRouter();
  const { loading, user } = useAuth();

  useEffect(() => {
    if (!loading && user) {
      router.replace("/dashboard");
    }
  }, [loading, router, user]);

  return (
    <main className="login-page">
      <section className="login-panel">
        <div className="login-copy">
          <div className="login-copy__hero">
            <p className="eyebrow">The Clinical Atelier</p>
            <h1>Request access to the learning workspace.</h1>
            <p>
              This MVP uses instructor-provisioned or demo accounts. The
              product remains an educational platform for clinical reasoning
              practice and not a live-patient diagnostic tool.
            </p>
          </div>

          <div className="login-highlight-grid">
            <article className="login-highlight">
              <strong>Structured study flow</strong>
              <p>Move from resources to notes to simulation in one workspace.</p>
            </article>
            <article className="login-highlight">
              <strong>Coach-style feedback</strong>
              <p>
                Review strengths, missed questions, and safety concerns after
                each synthetic consultation.
              </p>
            </article>
            <article className="login-highlight">
              <strong>Educational boundary</strong>
              <p>
                Built for training, reflection, and communication practice.
              </p>
            </article>
          </div>
        </div>
      </section>

      <section className="login-panel">
        <div className="login-card">
          <div className="login-card__shell">
            <p className="eyebrow">Signup</p>
            <h2>Self-service signup is not enabled in this MVP.</h2>
            <p className="login-card__hint">
              Use a provided demo account or continue to login if your account
              has already been provisioned.
            </p>

            <div className="form-stack">
              <Link className="button button--full" href="/login">
                Go to login
              </Link>
              <Link className="button button--secondary button--full" href="/landing">
                Back to landing
              </Link>
            </div>

            <div className="login-card__demo">
              <strong>Demo credentials</strong>
              <span>
                Email: <code>student@nexus.local</code>
              </span>
              <span>
                Password: <code>Passw0rd!</code>
              </span>
            </div>
          </div>
        </div>
      </section>
    </main>
  );
}
