"use client";

import { useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import type { ReactNode } from "react";

type Channel = "WhatsApp" | "Messenger" | "Instagram" | "Website chat";
type WorkspaceOption = { id: string; name: string; slug: string; role: "owner" | "admin" | "agent" | "analyst" };
type Conversation = { initials: string; name: string; channel: Channel; message: string; time: string; status: string; tone: string; color: string };

const seedConversations: Conversation[] = [
  { initials: "SR", name: "Sarah Rahman", channel: "WhatsApp", message: "Is the premium package available in blue?", time: "2 min ago", status: "Needs reply", tone: "amber", color: "mint" },
  { initials: "MA", name: "Mohammad A.", channel: "Messenger", message: "I’d like to know more about delivery options.", time: "8 min ago", status: "AI handled", tone: "green", color: "lavender" },
  { initials: "TN", name: "Tanvir N.", channel: "Website chat", message: "Can someone help me with my previous order?", time: "14 min ago", status: "Escalated", tone: "blue", color: "peach" },
  { initials: "FK", name: "Fatema K.", channel: "Instagram", message: "Thank you! I’ve received my order.", time: "21 min ago", status: "Resolved", tone: "green", color: "sky" },
  { initials: "AR", name: "Ahsan R.", channel: "WhatsApp", message: "Do you deliver outside Dhaka?", time: "32 min ago", status: "Needs reply", tone: "amber", color: "sand" },
];

const periods = ["7 days", "30 days", "90 days"] as const;
type Period = (typeof periods)[number];

const chartSeries: Record<Period, { labels: string[]; values: number[] }> = {
  "7 days": { labels: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"], values: [42, 61, 48, 76, 58, 88, 69] },
  "30 days": { labels: ["Week 1", "Week 2", "Week 3", "Week 4"], values: [58, 72, 64, 91] },
  "90 days": { labels: ["Oct", "Nov", "Dec"], values: [52, 74, 91] },
};

const channelNames: Channel[] = ["WhatsApp", "Messenger", "Instagram", "Website chat"];

function Icon({ name, size = 18 }: { name: string; size?: number }) {
  const common = { width: size, height: size, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.8, strokeLinecap: "round" as const, strokeLinejoin: "round" as const, "aria-hidden": true as const };
  const paths: Record<string, ReactNode> = {
    grid: <><rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></>,
    inbox: <><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 13h5l2 3h4l2-3h5"/></>,
    spark: <><path d="m12 3 1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z"/><path d="m19 14 .9 2.1L22 17l-2.1.9L19 20l-.9-2.1L16 17l2.1-.9L19 14Z"/></>,
    phone: <><path d="M7 3H5a2 2 0 0 0-2 2c0 8.8 7.2 16 16 16a2 2 0 0 0 2-2v-2l-5-2-2 3a14 14 0 0 1-7-7l3-2-2-5Z"/></>,
    bag: <><path d="M5 8h14l1 13H4L5 8Z"/><path d="M9 9V6a3 3 0 0 1 6 0v3"/></>,
    chart: <><path d="M4 19V5M4 19h17"/><path d="m7 15 4-4 3 2 6-7"/></>,
    settings: <><circle cx="12" cy="12" r="3"/><path d="m19.4 15 .1.1 1.4 1.1-1.4 2.4-1.7-.6a8 8 0 0 1-1.6.9l-.3 1.8h-2.8l-.3-1.8a8 8 0 0 1-1.6-.9l-1.7.6-1.4-2.4 1.4-1.1a7 7 0 0 1 0-1.9l-1.4-1.1 1.4-2.4 1.7.6a8 8 0 0 1 1.6-.9l.3-1.8h2.8l.3 1.8a8 8 0 0 1 1.6.9l1.7-.6 1.4 2.4-1.4 1.1a7 7 0 0 1-.1 1.8Z"/></>,
    help: <><circle cx="12" cy="12" r="9"/><path d="M9.6 9a2.5 2.5 0 1 1 4.4 1.6c-1.1 1.1-2 1.4-2 3"/><path d="M12 17h.01"/></>,
    bell: <><path d="M18 9a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/><path d="M10 21h4"/></>,
    search: <><circle cx="10.8" cy="10.8" r="6.8"/><path d="m16 16 5 5"/></>,
    arrow: <><path d="M5 12h14M13 6l6 6-6 6"/></>,
    chevron: <path d="m9 18 6-6-6-6"/>,
    plus: <><path d="M12 5v14M5 12h14"/></>,
    dots: <><circle cx="5" cy="12" r="1"/><circle cx="12" cy="12" r="1"/><circle cx="19" cy="12" r="1"/></>,
    globe: <><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/></>,
    close: <><path d="m18 6-12 12M6 6l12 12"/></>,
    check: <path d="m5 12 4 4L19 6"/>,
  };
  return <svg {...common}>{paths[name] ?? paths.grid}</svg>;
}

function MetricCard({ title, value, change, detail, icon, color, index }: { title: string; value: string; change: string; detail: string; icon: string; color: string; index: number }) {
  return <article className="metric-card reveal-card" style={{ animationDelay: `${index * 75}ms` }}>
    <div className="metric-top"><span className={`metric-icon ${color}`}><Icon name={icon}/></span><span className="metric-change">{change}</span></div>
    <p className="metric-label">{title}</p><div className="metric-value">{value}</div><p className="metric-detail">{detail}</p>
  </article>;
}

export default function DashboardClient({ userEmail, workspaces, activeWorkspaceId: initialWorkspaceId }: { userEmail: string; workspaces: WorkspaceOption[]; activeWorkspaceId: string }) {
  const router = useRouter();
  const [period, setPeriod] = useState<Period>("30 days");
  const [query, setQuery] = useState("");
  const [channelFilter, setChannelFilter] = useState<"All" | Channel>("All");
  const [activeNav, setActiveNav] = useState("Overview");
  const [workspaceOpen, setWorkspaceOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [connectOpen, setConnectOpen] = useState(false);
  const [selectedChannel, setSelectedChannel] = useState<Channel>("WhatsApp");
  const [toast, setToast] = useState("");
  const [activeWorkspaceId, setActiveWorkspaceId] = useState(initialWorkspaceId);
  const activeWorkspace = workspaces.find((item) => item.id === activeWorkspaceId) ?? workspaces[0];
  const workspace = activeWorkspace?.name ?? "Workspace";

  const filteredConversations = useMemo(() => seedConversations.filter((item) => {
    const matchesQuery = `${item.name} ${item.message} ${item.channel} ${item.status}`.toLowerCase().includes(query.toLowerCase());
    return matchesQuery && (channelFilter === "All" || item.channel === channelFilter);
  }), [query, channelFilter]);

  const series = chartSeries[period];
  const metrics = period === "7 days"
    ? [{ title: "Total conversations", value: "326", change: "+8.4%", detail: "vs. previous 7 days", icon: "inbox", color: "violet" }, { title: "AI resolution rate", value: "84.2%", change: "+2.1%", detail: "of conversations resolved", icon: "spark", color: "green" }, { title: "Qualified leads", value: "61", change: "+11.2%", detail: "captured this week", icon: "chart", color: "orange" }, { title: "Orders generated", value: "৳ 21,480", change: "+6.8%", detail: "revenue attributed to chat", icon: "bag", color: "blue" }]
    : period === "90 days"
    ? [{ title: "Total conversations", value: "3,842", change: "+19.6%", detail: "vs. previous 90 days", icon: "inbox", color: "violet" }, { title: "AI resolution rate", value: "87.1%", change: "+5.6%", detail: "of conversations resolved", icon: "spark", color: "green" }, { title: "Qualified leads", value: "724", change: "+24.3%", detail: "captured this quarter", icon: "chart", color: "orange" }, { title: "Orders generated", value: "৳ 2,46,820", change: "+16.1%", detail: "revenue attributed to chat", icon: "bag", color: "blue" }]
    : [{ title: "Total conversations", value: "1,284", change: "+12.8%", detail: "vs. previous 30 days", icon: "inbox", color: "violet" }, { title: "AI resolution rate", value: "86.4%", change: "+4.2%", detail: "of conversations resolved", icon: "spark", color: "green" }, { title: "Qualified leads", value: "248", change: "+18.6%", detail: "captured this month", icon: "chart", color: "orange" }, { title: "Orders generated", value: "৳ 84,520", change: "+9.3%", detail: "revenue attributed to chat", icon: "bag", color: "blue" }];

  const notify = (message: string) => {
    setToast(message);
    window.setTimeout(() => setToast(""), 2600);
  };

  const navigate = (label: string, href?: string) => {
    setActiveNav(label);
    if (href) document.getElementById(href)?.scrollIntoView({ behavior: "smooth", block: "start" });
    else notify(`${label} module is planned for the next implementation milestone.`);
  };

  const navItems = [
    { label: "Overview", icon: "grid", href: "overview" },
    { label: "Inbox", icon: "inbox", href: "inbox", count: "12" },
    { label: "AI agents", icon: "spark", href: "agents" },
    { label: "Voice center", icon: "phone", href: "voice" },
    { label: "Orders", icon: "bag" },
    { label: "Analytics", icon: "chart" },
  ];

  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#overview" onClick={() => navigate("Overview", "overview")}><span className="brand-mark">c</span><span>commerce<span className="brand-light">pilot</span></span></a>
        <div className="workspace-menu-wrap">
          <button className={`workspace-switch ${workspaceOpen ? "is-open" : ""}`} onClick={() => setWorkspaceOpen(!workspaceOpen)} aria-expanded={workspaceOpen}>
            <span className="workspace-avatar">{workspace.slice(0,1)}</span><span className="workspace-copy"><strong>{workspace}</strong><small>{activeWorkspace?.role ?? "member"}</small></span><span className="workspace-caret">⌄</span>
          </button>
          {workspaceOpen && (
            <div className="workspace-dropdown">
              <span className="dropdown-label">YOUR WORKSPACES</span>
              {workspaces.map((workspaceItem) => (
                <button
                  key={workspaceItem.id}
                  className="workspace-option"
                  onClick={() => {
                    setActiveWorkspaceId(workspaceItem.id);
                    const secure = window.location.protocol === "https:" ? "; Secure" : "";
                    document.cookie = `commercepilot_workspace_id=${encodeURIComponent(workspaceItem.id)}; Path=/; Max-Age=31536000; SameSite=Lax${secure}`;
                    setWorkspaceOpen(false);
                    notify(`Switched to ${workspaceItem.name}`);
                  }}
                >
                  <span className="workspace-avatar small">{workspaceItem.name.slice(0, 1)}</span>
                  <span>{workspaceItem.name}</span>
                  {activeWorkspaceId === workspaceItem.id ? <Icon name="check" size={15} /> : null}
                </button>
              ))}
              <button
                className="workspace-add"
                onClick={() => router.push("/onboarding")}
              >
                <Icon name="plus" size={14} /> Create workspace
              </button>
            </div>
          )}
        </div>
        <div className="nav-label">WORKSPACE</div>
        <nav className="main-nav" aria-label="Main navigation">
          {navItems.map((item) => <button key={item.label} className={`nav-item ${activeNav === item.label ? "active" : ""}`} onClick={() => navigate(item.label, item.href)}><Icon name={item.icon}/><span>{item.label}</span>{item.count && <em>{item.count}</em>}</button>)}
        </nav>
        <div className="nav-label channels-label">CHANNELS <button aria-label="Add channel" onClick={() => setConnectOpen(true)}><Icon name="plus" size={15}/></button></div>
        <div className="channel-item"><span className="channel-dot whatsapp">w</span>WhatsApp <i className="connected-dot"/></div>
        <div className="channel-item"><span className="channel-dot messenger">m</span>Messenger <i className="connected-dot"/></div>
        <div className="channel-item"><span className="channel-dot instagram">◎</span>Instagram <i className="connected-dot"/></div>
        <div className="channel-item"><span className="channel-dot website"><Icon name="globe" size={14}/></span>Website chat <i className="connected-dot"/></div>
        <div className="sidebar-bottom">
          <button className="nav-item" onClick={() => notify("Settings module is planned for the next milestone.")}><Icon name="settings"/>Settings</button>
          <button className="nav-item" onClick={() => notify("Help center is not configured yet.")}><Icon name="help"/>Help center</button>
          <div className="profile-card"><div className="profile-avatar">TH</div><div className="profile-copy"><strong>{userEmail.split("@")[0]}</strong><small>{userEmail}</small></div><form action="/auth/signout" method="post"><button className="signout-button" type="submit">Sign out</button></form></div>
        </div>
      </aside>

      <section className="main-panel" id="overview">
        <header className="topbar">
          <div className="breadcrumbs">Workspace <Icon name="chevron" size={14}/> <strong>{activeNav}</strong></div>
          <div className="topbar-actions">
            <label className="search-box"><Icon name="search" size={17}/><input aria-label="Search conversations" value={query} onChange={(event) => { setQuery(event.target.value); if (event.target.value) setActiveNav("Inbox"); }} placeholder="Search conversations..."/><kbd>⌘ K</kbd>{query && <button className="clear-search" onClick={() => setQuery("")} aria-label="Clear search"><Icon name="close" size={13}/></button>}</label>
            <div className="notification-wrap"><button className={`icon-button ${notificationsOpen ? "selected" : ""}`} aria-label="Notifications" aria-expanded={notificationsOpen} onClick={() => setNotificationsOpen(!notificationsOpen)}><Icon name="bell"/><i className="notification-dot"/></button>{notificationsOpen && <div className="notification-popover"><div className="popover-heading"><strong>Notifications</strong><span>2 new</span></div><div className="notification-item"><i className="notification-mark amber-mark"/><div><strong>Conversation needs attention</strong><p>Sarah Rahman is waiting for a reply.</p><small>2 minutes ago</small></div></div><div className="notification-item"><i className="notification-mark green-mark"/><div><strong>AI handled a conversation</strong><p>A customer asked about delivery options.</p><small>8 minutes ago</small></div></div><button className="popover-action" onClick={() => { setNotificationsOpen(false); navigate("Inbox", "inbox"); }}>Open inbox <Icon name="arrow" size={14}/></button></div>}</div>
            <div className="top-avatar" title={userEmail}>{userEmail.slice(0, 1).toUpperCase()}</div>
          </div>
        </header>

        <div className="content-wrap">
          <div className="welcome-row"><div><div className="eyebrow">{new Intl.DateTimeFormat("en-US", { weekday: "long", month: "long", day: "numeric", year: "numeric" }).format(new Date()).toUpperCase()}</div><h1>Good afternoon, Tarek <span>✦</span></h1><p>Here’s what’s happening across your workspace today.</p></div><button className="primary-button" onClick={() => setConnectOpen(true)}><Icon name="plus" size={17}/> Connect a channel</button></div>

          <div className="dashboard-toolbar"><div><span className="toolbar-title">Performance overview</span><span className="demo-label"><i/> DEMO DATA</span></div><div className="period-switch" role="group" aria-label="Select reporting period">{periods.map((item) => <button key={item} onClick={() => setPeriod(item)} className={period === item ? "active" : ""}>{item}</button>)}</div></div>

          <section className="metrics-grid" aria-label="Workspace metrics">
            {metrics.map((item, index) => <MetricCard key={item.title} {...item} index={index}/>)}
          </section>

          <div className="dashboard-grid">
            <section className="panel conversation-panel" id="inbox">
              <div className="panel-heading"><div><h2>Recent conversations</h2><p>Search and filter recent customer interactions</p></div><button className="text-link link-button" onClick={() => { setActiveNav("Inbox"); notify("Inbox view is using sample conversations for now."); }}>View inbox <Icon name="arrow" size={15}/></button></div>
              <div className="conversation-filters"><div className="channel-filter-list"><button className={channelFilter === "All" ? "chosen" : ""} onClick={() => setChannelFilter("All")}>All</button>{channelNames.map((name) => <button key={name} className={channelFilter === name ? "chosen" : ""} onClick={() => setChannelFilter(name)}>{name}</button>)}</div><span className="result-count">{filteredConversations.length} results</span></div>
              <div className="conversation-list">{filteredConversations.length ? filteredConversations.map((item) => <article className="conversation-row" key={item.name}><div className={`person-avatar ${item.color}`}>{item.initials}</div><div className="conversation-main"><div className="conversation-name">{item.name}<span>{item.channel}</span></div><p>{item.message}</p></div><div className="conversation-meta"><time>{item.time}</time><span className={`status-pill ${item.tone}`}>{item.status}</span></div></article>) : <div className="empty-search"><Icon name="search" size={21}/><strong>No conversations found</strong><span>Try another search or channel filter.</span><button onClick={() => { setQuery(""); setChannelFilter("All"); }}>Clear filters</button></div>}</div>
              <button className="mobile-view-link" onClick={() => notify("Full inbox module is planned for the next milestone.")}>View all conversations <Icon name="arrow" size={15}/></button>
            </section>

            <section className="panel channel-panel">
              <div className="panel-heading"><div><h2>Channel performance</h2><p>Conversation activity · {period}</p></div><span className="chart-live-label"><i/> Sample</span></div>
              <div className="channel-chart"><div className="chart-y"><span>100</span><span>75</span><span>50</span><span>25</span><span>0</span></div><div className="chart-bars"><div className="chart-grid-lines"><i/><i/><i/><i/><i/></div>{series.values.map((value, index)=><div className="bar-column" key={series.labels[index]}><div className={`bar ${["bar-whatsapp","bar-messenger","bar-instagram","bar-website"][index % 4]}`} style={{height:`${value}%`}} title={`${series.labels[index]}: ${value}`}/><span>{series.labels[index]}</span></div>)}</div></div>
              <div className="channel-legend"><span><i className="legend-dot bar-whatsapp"/>WhatsApp</span><span><i className="legend-dot bar-messenger"/>Messenger</span><span><i className="legend-dot bar-instagram"/>Instagram</span><span><i className="legend-dot bar-website"/>Website</span></div>
            </section>
          </div>

          <div className="bottom-grid">
            <section className="panel agent-panel" id="agents"><div className="panel-heading"><div><h2>AI agent status</h2><p>Your automated team at a glance</p></div><button className="text-link link-button" onClick={() => notify("Agent management will be enabled after AI services are connected.")}>Manage agents <Icon name="arrow" size={15}/></button></div><div className="agent-status"><span className="agent-orb"><Icon name="spark" size={20}/></span><div><strong>Sales & Support Agent</strong><small><i className="online-dot"/> Demo status · not connected</small></div><span className="agent-stat">86.4% <small>sample resolution</small></span></div><div className="agent-foot"><span>Knowledge base <strong>24 sample sources</strong></span><span>Last synced <strong>Demo only</strong></span></div></section>
            <section className="panel voice-panel" id="voice"><div className="panel-heading"><div><h2>Voice center</h2><p>Inbound & outbound calling</p></div><span className="coming-tag">SETUP NEEDED</span></div><div className="voice-empty"><span className="voice-icon"><Icon name="phone" size={21}/></span><div><strong>Connect your voice provider</strong><p>Set up AI-powered calls to handle customer questions and follow-ups.</p></div></div><button className="text-link link-button" onClick={() => notify("Voice provider setup is pending integration.")}>Configure voice <Icon name="arrow" size={15}/></button></section>
          </div>
          <footer className="footer-note"><span>CommercePilot</span><span>Workspace overview <b>·</b> Demo data shown <b>·</b> <button onClick={() => notify("Settings module is planned for the next milestone.")}>Settings</button></span></footer>
        </div>
      </section>

      {connectOpen && <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) setConnectOpen(false); }}><section className="connect-modal" role="dialog" aria-modal="true" aria-labelledby="connect-title"><div className="modal-top"><div><span className="modal-eyebrow">CHANNEL SETUP</span><h2 id="connect-title">Connect a channel</h2><p>Choose the channel you want to configure for this workspace.</p></div><button className="modal-close" onClick={() => setConnectOpen(false)} aria-label="Close"><Icon name="close"/></button></div><div className="connect-options">{channelNames.map((name) => <button key={name} className={selectedChannel === name ? "connect-option selected" : "connect-option"} onClick={() => setSelectedChannel(name)}><span className={`channel-dot ${name === "WhatsApp" ? "whatsapp" : name === "Messenger" ? "messenger" : name === "Instagram" ? "instagram" : "website"}`}>{name === "Website chat" ? <Icon name="globe" size={14}/> : name.slice(0,1).toLowerCase()}</span><span><strong>{name}</strong><small>{name === "Website chat" ? "Add a chat widget to your store" : `Connect your ${name} business account`}</small></span><span className="radio-indicator">{selectedChannel === name && <i/>}</span></button>)}</div><div className="modal-note">Provider authorization and live messaging will be enabled in the channel integration milestone. This selection does not connect an account yet.</div><div className="modal-actions"><button className="secondary-button" onClick={() => setConnectOpen(false)}>Cancel</button><button className="primary-button" onClick={() => { setConnectOpen(false); notify(`${selectedChannel} selected · provider integration pending`); }}>Continue <Icon name="arrow" size={15}/></button></div></section></div>}

      {toast && <div className="toast-message" role="status"><span><Icon name="check" size={15}/></span>{toast}</div>}
    </main>
  );
}
