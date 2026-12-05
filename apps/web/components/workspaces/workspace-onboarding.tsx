"use client";

import { useEffect, useState, type FormEvent } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { createClient } from "@/lib/supabase/client";

type Workspace = {
  id: string;
  name: string;
  slug: string;
  role: "owner" | "admin" | "agent" | "analyst";
};

const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

function workspaceSlug(value: string) {
  return value
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 80);
}

function selectWorkspace(workspace: Workspace) {
  const secure = window.location.protocol === "https:" ? "; Secure" : "";
  document.cookie = `commercepilot_workspace_id=${encodeURIComponent(workspace.id)}; Path=/; Max-Age=31536000; SameSite=Lax${secure}`;
}

export function WorkspaceOnboarding() {
  const router = useRouter();
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [name, setName] = useState("");
  const [timezone, setTimezone] = useState("UTC");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  useEffect(() => {
    let active = true;
    async function loadWorkspaces() {
      try {
        const supabase = createClient();
        const { data: { session } } = await supabase.auth.getSession();
        if (!session?.access_token) {
          router.replace("/login");
          return;
        }
        const response = await fetch(`${apiUrl}/api/v1/workspaces`, {
          headers: { Authorization: `Bearer ${session.access_token}` },
          cache: "no-store",
        });
        if (!response.ok) throw new Error("Unable to load your workspaces. Check that the API is running and Supabase is configured.");
        const rows = (await response.json()) as Workspace[];
        if (active) setWorkspaces(rows);
      } catch (cause) {
        if (active) setError(cause instanceof Error ? cause.message : "Unable to load workspaces.");
      } finally {
        if (active) setLoading(false);
      }
    }
    void loadWorkspaces();
    return () => { active = false; };
  }, [router]);

  async function createNewWorkspace(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError("");
    setNotice("");
    const slug = workspaceSlug(name);
    if (slug.length < 2) {
      setError("Use a workspace name containing at least two English letters or numbers.");
      return;
    }

    setSaving(true);
    try {
      const supabase = createClient();
      const { data: { session } } = await supabase.auth.getSession();
      if (!session?.access_token) {
        router.replace("/login");
        return;
      }
      const response = await fetch(`${apiUrl}/api/v1/workspaces`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${session.access_token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ name, slug, timezone, locale: "en" }),
      });
      const result = await response.json();
      if (!response.ok) {
        throw new Error(response.status === 409 ? "That workspace URL is already in use. Change the workspace name and try again." : result.detail ?? "Workspace creation failed.");
      }
      const workspace = result as Workspace;
      selectWorkspace(workspace);
      setNotice("Workspace created. Opening your dashboard…");
      router.replace("/");
      router.refresh();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Workspace creation failed.");
    } finally {
      setSaving(false);
    }
  }

  function openWorkspace(workspace: Workspace) {
    selectWorkspace(workspace);
    router.replace("/");
    router.refresh();
  }

  return (
    <main className="workspace-onboarding-page">
      <section className="workspace-onboarding-card">
        <Link className="auth-brand" href="/"><span className="auth-brand-mark">c</span><span>commerce<span>pilot</span></span></Link>
        <div className="auth-heading">
          <span className="auth-eyebrow">WORKSPACE SETUP</span>
          <h1>Set up your business workspace</h1>
          <p>Create a workspace for your business, or continue to one you already belong to.</p>
        </div>

        {workspaces.length > 0 && <section className="workspace-list">
          <h2>Your workspaces</h2>
          {workspaces.map((workspace) => <button className="workspace-choice" key={workspace.id} onClick={() => openWorkspace(workspace)}>
            <span className="workspace-choice-avatar">{workspace.name.slice(0, 1).toUpperCase()}</span>
            <span><strong>{workspace.name}</strong><small>{workspace.slug} · {workspace.role}</small></span>
            <span className="workspace-choice-arrow">→</span>
          </button>)}
        </section>}

        <form className="auth-form" onSubmit={createNewWorkspace}>
          <h2>Create a new workspace</h2>
          <label htmlFor="workspace-name">Business / workspace name</label>
          <input id="workspace-name" required minLength={2} maxLength={120} value={name} onChange={(event) => setName(event.target.value)} placeholder="e.g. Northstar Store" />
          <label htmlFor="workspace-timezone">Business timezone</label>
          <select id="workspace-timezone" value={timezone} onChange={(event) => setTimezone(event.target.value)}>
            <option value="UTC">UTC</option>
            <option value="Asia/Dhaka">Asia/Dhaka</option>
            <option value="Asia/Kolkata">Asia/Kolkata</option>
            <option value="Asia/Dubai">Asia/Dubai</option>
            <option value="Europe/London">Europe/London</option>
            <option value="America/New_York">America/New_York</option>
          </select>
          {error && <p className="auth-alert error" role="alert">{error}</p>}
          {notice && <p className="auth-alert success" role="status">{notice}</p>}
          <button className="auth-submit" type="submit" disabled={saving || loading}>{saving ? "Creating workspace…" : "Create workspace"}</button>
        </form>
        {loading && <p className="workspace-loading">Loading your workspaces…</p>}
        <form action="/auth/signout" method="post" className="workspace-signout"><button type="submit">Sign out</button></form>
      </section>
    </main>
  );
}
