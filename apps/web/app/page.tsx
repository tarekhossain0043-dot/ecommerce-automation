import { cookies } from "next/headers";
import { redirect } from "next/navigation";

import DashboardClient from "./dashboard-client";
import { createClient } from "@/lib/supabase/server";

export default async function HomePage() {
  const supabase = await createClient().catch(() => null);
  if (!supabase) redirect("/login?error=supabase_not_configured");

  const { data: { user }, error } = await supabase.auth.getUser();
  if (error || !user) redirect("/login");

  const { data: { session } } = await supabase.auth.getSession();
  if (!session?.access_token) redirect("/login");

  const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
  const response = await fetch(`${apiUrl}/api/v1/workspaces`, {
    headers: { Authorization: `Bearer ${session.access_token}` },
    cache: "no-store",
  }).catch(() => null);

  if (!response?.ok) redirect("/onboarding?error=workspace_api_unavailable");

  const workspaces = (await response.json()) as Array<{
    id: string;
    name: string;
    slug: string;
    role: "owner" | "admin" | "agent" | "analyst";
  }>;

  if (!Array.isArray(workspaces) || workspaces.length === 0) {
    redirect("/onboarding");
  }

  const cookieStore = await cookies();
  const requestedWorkspaceId = cookieStore.get("commercepilot_workspace_id")?.value;
  const activeWorkspace = workspaces.find((item) => item.id === requestedWorkspaceId) ?? workspaces[0];

  return (
    <DashboardClient
      userEmail={user.email ?? "Workspace member"}
      workspaces={workspaces}
      activeWorkspaceId={activeWorkspace.id}
    />
  );
}
