"use client";

import { useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { createClient } from "@/lib/supabase/client";

type AuthMode = "login" | "signup" | "forgot";

const copy: Record<AuthMode, { title: string; description: string; submit: string }> = {
  login: { title: "Welcome back", description: "Sign in to manage your customer conversations and workspace.", submit: "Sign in" },
  signup: { title: "Create your workspace account", description: "Start organizing customer conversations with CommercePilot.", submit: "Create account" },
  forgot: { title: "Reset your password", description: "We will email you a secure link to choose a new password.", submit: "Send reset link" },
};

export function AuthForm({ mode }: { mode: AuthMode }) {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    setMessage("");

    try {
      const supabase = createClient();
      const origin = window.location.origin;

      if (mode === "login") {
        const { error: authError } = await supabase.auth.signInWithPassword({ email, password });
        if (authError) throw authError;
        router.replace("/");
        router.refresh();
      } else if (mode === "signup") {
        const { data, error: authError } = await supabase.auth.signUp({
          email,
          password,
          options: { emailRedirectTo: `${origin}/auth/callback` },
        });
        if (authError) throw authError;
        if (data.session) {
          router.replace("/");
          router.refresh();
        } else {
          setMessage("Account created. Check your email to confirm your address before signing in.");
        }
      } else {
        const { error: authError } = await supabase.auth.resetPasswordForEmail(email, {
          redirectTo: `${origin}/auth/callback?next=/reset-password`,
        });
        if (authError) throw authError;
        setMessage("If an account exists for this email, a password reset link has been sent.");
      }
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Authentication failed. Please try again.");
    } finally {
      setBusy(false);
    }
  }

  const config = copy[mode];

  return (
    <main className="auth-page">
      <section className="auth-card">
        <Link className="auth-brand" href="/login"><span className="auth-brand-mark">c</span><span>commerce<span>pilot</span></span></Link>
        <div className="auth-heading">
          <span className="auth-eyebrow">COMMERCE AUTOMATION</span>
          <h1>{config.title}</h1>
          <p>{config.description}</p>
        </div>
        <form className="auth-form" onSubmit={handleSubmit}>
          <label htmlFor="auth-email">Email address</label>
          <input id="auth-email" type="email" autoComplete="email" required value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@company.com" />
          {mode !== "forgot" && <>
            <label htmlFor="auth-password">Password</label>
            <input id="auth-password" type="password" minLength={mode === "login" ? 1 : 8} autoComplete={mode === "login" ? "current-password" : "new-password"} required value={password} onChange={(event) => setPassword(event.target.value)} placeholder="At least 8 characters" />
          </>}
          {mode === "login" && <div className="auth-inline-link"><Link href="/forgot-password">Forgot password?</Link></div>}
          {error && <p className="auth-alert error" role="alert">{error}</p>}
          {message && <p className="auth-alert success" role="status">{message}</p>}
          {!process.env.NEXT_PUBLIC_SUPABASE_URL || !process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY
            ? <p className="auth-alert warning">Supabase is not configured. Add NEXT_PUBLIC_SUPABASE_URL and NEXT_PUBLIC_SUPABASE_ANON_KEY to the web app environment.</p>
            : null}
          <button className="auth-submit" type="submit" disabled={busy || !process.env.NEXT_PUBLIC_SUPABASE_URL || !process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY}>{busy ? "Please wait…" : config.submit}</button>
        </form>
        <div className="auth-footer">
          {mode === "login" ? <>New to CommercePilot? <Link href="/signup">Create an account</Link></> : mode === "signup" ? <>Already have an account? <Link href="/login">Sign in</Link></> : <>Remembered your password? <Link href="/login">Back to sign in</Link></>}
        </div>
      </section>
      <p className="auth-legal">Secure authentication powered by Supabase</p>
    </main>
  );
}
