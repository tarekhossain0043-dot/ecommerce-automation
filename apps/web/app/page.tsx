const navigation = [
  { label: "Overview", icon: "grid", href: "#overview", active: true },
  { label: "Inbox", icon: "inbox", href: "#inbox", count: "12" },
  { label: "AI agents", icon: "spark", href: "#agents" },
  { label: "Voice center", icon: "phone", href: "#voice" },
  { label: "Orders", icon: "bag", href: "#orders" },
  { label: "Analytics", icon: "chart", href: "#analytics" },
];

const conversations = [
  { initials: "SR", name: "Sarah Rahman", channel: "WhatsApp", message: "Is the premium package available in blue?", time: "2 min ago", status: "Needs reply", tone: "amber", color: "mint" },
  { initials: "MA", name: "Mohammad A.", channel: "Messenger", message: "I’d like to know more about delivery options.", time: "8 min ago", status: "AI handled", tone: "green", color: "lavender" },
  { initials: "TN", name: "Tanvir N.", channel: "Website chat", message: "Can someone help me with my previous order?", time: "14 min ago", status: "Escalated", tone: "blue", color: "peach" },
  { initials: "FK", name: "Fatema K.", channel: "Instagram", message: "Thank you! I’ve received my order.", time: "21 min ago", status: "Resolved", tone: "green", color: "sky" },
];

function Icon({ name, size = 18 }: { name: string; size?: number }) {
  const common = { width: size, height: size, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: 1.8, strokeLinecap: "round" as const, strokeLinejoin: "round" as const };
  const paths: Record<string, React.ReactNode> = {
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
    mail: <><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3 7 9 6 9-6"/></>,
  };
  return <svg {...common} aria-hidden="true">{paths[name] ?? paths.grid}</svg>;
}

function MetricCard({ title, value, change, detail, icon, color }: { title: string; value: string; change: string; detail: string; icon: string; color: string }) {
  return <article className="metric-card">
    <div className="metric-top"><span className={`metric-icon ${color}`}><Icon name={icon}/></span><span className="metric-change">{change}</span></div>
    <p className="metric-label">{title}</p><div className="metric-value">{value}</div><p className="metric-detail">{detail}</p>
  </article>;
}

export default function HomePage() {
  return (
    <main className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#overview"><span className="brand-mark">c</span><span>commerce<span className="brand-light">pilot</span></span></a>
        <div className="workspace-switch"><span className="workspace-avatar">N</span><span className="workspace-copy"><strong>Northstar Store</strong><small>Free workspace</small></span><span className="workspace-caret">⌄</span></div>
        <div className="nav-label">WORKSPACE</div>
        <nav className="main-nav" aria-label="Main navigation">
          {navigation.map((item) => <a key={item.label} className={`nav-item ${item.active ? "active" : ""}`} href={item.href}><Icon name={item.icon}/><span>{item.label}</span>{item.count && <em>{item.count}</em>}</a>)}
        </nav>
        <div className="nav-label channels-label">CHANNELS <button aria-label="Add channel"><Icon name="plus" size={15}/></button></div>
        <a className="channel-item" href="#inbox"><span className="channel-dot whatsapp">w</span>WhatsApp <i className="connected-dot"/></a>
        <a className="channel-item" href="#inbox"><span className="channel-dot messenger">m</span>Messenger <i className="connected-dot"/></a>
        <a className="channel-item" href="#inbox"><span className="channel-dot instagram">◎</span>Instagram <i className="connected-dot"/></a>
        <a className="channel-item" href="#inbox"><span className="channel-dot website"><Icon name="globe" size={14}/></span>Website chat <i className="connected-dot"/></a>
        <div className="sidebar-bottom">
          <a className="nav-item" href="#settings"><Icon name="settings"/>Settings</a>
          <a className="nav-item" href="#help"><Icon name="help"/>Help center</a>
          <div className="profile-card"><div className="profile-avatar">TH</div><div className="profile-copy"><strong>Tarek Hossain</strong><small>Workspace owner</small></div><Icon name="dots"/></div>
        </div>
      </aside>

      <section className="main-panel" id="overview">
        <header className="topbar">
          <div className="breadcrumbs">Workspace <Icon name="chevron" size={14}/> <strong>Overview</strong></div>
          <div className="topbar-actions"><label className="search-box"><Icon name="search" size={17}/><input aria-label="Search" placeholder="Search anything..."/><kbd>⌘ K</kbd></label><button className="icon-button" aria-label="Notifications"><Icon name="bell"/></button><div className="top-avatar">TH</div></div>
        </header>
        <div className="content-wrap">
          <div className="welcome-row"><div><div className="eyebrow">SATURDAY, DECEMBER 5, 2026</div><h1>Good afternoon, Tarek <span>✦</span></h1><p>Here’s what’s happening across your workspace today.</p></div><button className="primary-button"><Icon name="plus" size={17}/> Connect a channel</button></div>

          <section className="metrics-grid" aria-label="Workspace metrics">
            <MetricCard title="Total conversations" value="1,284" change="+12.8%" detail="vs. previous 30 days" icon="inbox" color="violet"/>
            <MetricCard title="AI resolution rate" value="86.4%" change="+4.2%" detail="of conversations resolved" icon="spark" color="green"/>
            <MetricCard title="Qualified leads" value="248" change="+18.6%" detail="captured this month" icon="chart" color="orange"/>
            <MetricCard title="Orders generated" value="৳ 84,520" change="+9.3%" detail="revenue attributed to chat" icon="bag" color="blue"/>
          </section>

          <div className="dashboard-grid">
            <section className="panel conversation-panel" id="inbox">
              <div className="panel-heading"><div><h2>Recent conversations</h2><p>Latest customer interactions across your channels</p></div><a href="#inbox" className="text-link">View inbox <Icon name="arrow" size={15}/></a></div>
              <div className="conversation-list">{conversations.map((item) => <article className="conversation-row" key={item.name}><div className={`person-avatar ${item.color}`}>{item.initials}</div><div className="conversation-main"><div className="conversation-name">{item.name}<span>{item.channel}</span></div><p>{item.message}</p></div><div className="conversation-meta"><time>{item.time}</time><span className={`status-pill ${item.tone}`}>{item.status}</span></div></article>)}</div>
              <a href="#inbox" className="mobile-view-link">View all conversations <Icon name="arrow" size={15}/></a>
            </section>

            <section className="panel channel-panel">
              <div className="panel-heading"><div><h2>Channel performance</h2><p>Conversation volume by channel</p></div><button className="more-button" aria-label="More options"><Icon name="dots"/></button></div>
              <div className="channel-chart"><div className="chart-y"><span>400</span><span>300</span><span>200</span><span>100</span><span>0</span></div><div className="chart-bars"><div className="chart-grid-lines"><i/><i/><i/><i/></div>{[{name:"WhatsApp",h:78,c:"bar-whatsapp"},{name:"Messenger",h:57,c:"bar-messenger"},{name:"Instagram",h:42,c:"bar-instagram"},{name:"Website",h:29,c:"bar-website"}].map((bar)=><div className="bar-column" key={bar.name}><div className={`bar ${bar.c}`} style={{height:`${bar.h}%`}}/><span>{bar.name}</span></div>)}</div></div>
              <div className="channel-legend"><span><i className="legend-dot bar-whatsapp"/>WhatsApp</span><span><i className="legend-dot bar-messenger"/>Messenger</span><span><i className="legend-dot bar-instagram"/>Instagram</span><span><i className="legend-dot bar-website"/>Website</span></div>
            </section>
          </div>

          <div className="bottom-grid">
            <section className="panel agent-panel" id="agents"><div className="panel-heading"><div><h2>AI agent status</h2><p>Your automated team at a glance</p></div><a href="#agents" className="text-link">Manage agents <Icon name="arrow" size={15}/></a></div><div className="agent-status"><span className="agent-orb"><Icon name="spark" size={20}/></span><div><strong>Sales & Support Agent</strong><small><i className="online-dot"/> Active and responding</small></div><span className="agent-stat">86.4% <small>resolution</small></span></div><div className="agent-foot"><span>Knowledge base <strong>24 sources</strong></span><span>Last synced <strong>12 min ago</strong></span></div></section>
            <section className="panel voice-panel" id="voice"><div className="panel-heading"><div><h2>Voice center</h2><p>Inbound & outbound calling</p></div><span className="coming-tag">SETUP NEEDED</span></div><div className="voice-empty"><span className="voice-icon"><Icon name="phone" size={21}/></span><div><strong>Connect your voice provider</strong><p>Set up AI-powered calls to handle customer questions and follow-ups.</p></div></div><a href="#voice" className="text-link">Configure voice <Icon name="arrow" size={15}/></a></section>
          </div>
          <footer className="footer-note"><span>CommercePilot</span><span>Workspace overview <b>·</b> Demo data shown <b>·</b> <a href="#settings">Settings</a></span></footer>
        </div>
      </section>
    </main>
  );
}
