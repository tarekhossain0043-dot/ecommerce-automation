import { redirect } from "next/navigation";

import DashboardClient from "./dashboard-client";
import { createClient } from "@/lib/supabase/server";

export default async function HomePage() {
  const supabase = await createClient().catch(() => null);
  if (!supabase) {
    redirect("/login?error=supabase_not_configured");
  }

  const { data: { user }, error } = await supabase.auth.getUser();
  if (error || !user) {
    redirect("/login");
  }

  return <DashboardClient userEmail={user.email ?? "Workspace member"} />;
}
