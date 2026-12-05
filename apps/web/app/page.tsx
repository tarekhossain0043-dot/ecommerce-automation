const capabilities = [
  ["Unified Inbox", "Bring customer conversations from messaging channels into one workspace."],
  ["AI Support & Sales", "Answer from verified business knowledge and capture qualified leads."],
  ["Voice Automation", "Support inbound and outbound AI calling from the first release."],
  ["Orders & Analytics", "Connect conversations to order workflows and measurable outcomes."],
];

export default function HomePage() {
  return (
    <main style={{ paddingTop: 72, paddingBottom: 72 }}>
      <div style={{ color: "#315efb", fontWeight: 700, letterSpacing: "0.12em", fontSize: 12 }}>
        COMMERCEPILOT · SAAS FOUNDATION
      </div>
      <h1 style={{ maxWidth: 760, fontSize: "clamp(36px, 6vw, 64px)", lineHeight: 1.05, margin: "18px 0" }}>
        One workspace for every customer conversation.
      </h1>
      <p style={{ maxWidth: 680, color: "#64748b", fontSize: 18, lineHeight: 1.7 }}>
        AI-powered support, sales, messaging, order automation, and inbound/outbound voice calling
        for multiple businesses — built on a tenant-aware platform.
      </p>
      <div style={{ display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))", gap: 16, marginTop: 44 }}>
        {capabilities.map(([title, description]) => (
          <section key={title} style={{ background: "#fff", border: "1px solid #e5e9f0", borderRadius: 16, padding: 22 }}>
            <h2 style={{ fontSize: 18, margin: "0 0 10px" }}>{title}</h2>
            <p style={{ color: "#64748b", lineHeight: 1.6, margin: 0 }}>{description}</p>
          </section>
        ))}
      </div>
      <p style={{ color: "#94a3b8", fontSize: 13, marginTop: 48 }}>Milestone 1 · Foundation scaffold</p>
    </main>
  );
}
