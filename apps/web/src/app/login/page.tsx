"use client";

import { FormEvent, useState } from "react";
import { useRouter } from "next/navigation";

import { ApiError } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";

export default function LoginPage() {
  const router = useRouter();
  const { signIn } = useAuth();
  const [email, setEmail] = useState("student@nexus.local");
  const [password, setPassword] = useState("Passw0rd!");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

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
      <section className="login-hero">
        <p className="eyebrow">Educational platform</p>
        <h1>Practice clinical reasoning with guided multi-agent workflows.</h1>
        <p>
          NexuS is built for medical education. It helps students rehearse history taking,
          organize notes, and reflect on reasoning without acting as a real-patient diagnostic
          tool.
        </p>
      </section>
      <section className="login-card">
        <div>
          <p className="eyebrow">Demo access</p>
          <h2>Sign in</h2>
        </div>
        <form className="form-stack" onSubmit={handleSubmit}>
          <label className="field">
            <span>Email</span>
            <input value={email} onChange={(event) => setEmail(event.target.value)} />
          </label>
          <label className="field">
            <span>Password</span>
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
            />
          </label>
          {error ? <p className="form-error">{error}</p> : null}
          <button className="button" disabled={submitting} type="submit">
            {submitting ? "Signing in..." : "Enter workspace"}
          </button>
        </form>
      </section>
    </main>
  );
}

