import { redirect } from "next/navigation";

import { WorkspaceOnboarding } from "@/components/workspaces/workspace-onboarding";
import { createClient } from "@/lib/supabase/server";

export default async function OnboardingPage() {
  const supabase = await createClient().catch(() => null);
  if (!supabase) redirect("/login");

  const { data: { user }, error } = await supabase.auth.getUser();
  if (error || !user) redirect("/login");

  return <WorkspaceOnboarding />;
}
