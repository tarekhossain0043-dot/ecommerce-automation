# CommercePilot Project Skill & Handoff

## Product
Multi-tenant e-commerce automation SaaS for multiple businesses. Planned channels: WhatsApp, Messenger, Instagram, Website Chat. Voice MVP must support inbound and outbound. AI should support Bengali, Banglish, and English; use verified business knowledge only; never invent prices, policies, delivery terms, or order statuses; capture leads/orders; and escalate uncertain or human-requested cases.

## Engineering workflow
- Repository: https://github.com/tarekhossain0043-dot/ecommerce-automation
- Work on `develop`; use PRs into `main`.
- Do not merge to `main` unless the user explicitly asks.
- Inspect current refs and files before editing.
- Never commit secrets. Keep `.env.example` placeholder-only.
- Clearly separate implemented UI interactions from real backend functionality.
- Report tests/builds as unverified unless actually run.

## Completed milestones

### Milestone 1 — Foundation (merged to main)
- FastAPI scaffold with configuration, root endpoint, health endpoint, and pytest test scaffold.
- Next.js App Router frontend scaffold.
- PostgreSQL + pgvector and Redis Docker Compose foundation.
- README, .gitignore, .env.example, architecture and database schema docs.
- PR #1 merged; merge SHA: `67303cb298fa5160df9cd7d7820b2853287ea7be`.
- Dependency installation, automated tests, and production build were not run at that time.

### Milestone 1.1 — Workspace dashboard UI (merged to main)
- Responsive SaaS workspace dashboard with sidebar, workspace presentation, channel list, topbar, KPI cards, recent conversations, channel chart, AI agent status, and voice setup panel.
- Desktop, tablet, and mobile styling.
- PR #2 merged; merge SHA: `7052d06ebf3dc18782d26b92d7249c299a1b2974`.
- Project handoff TXT is stored at `docs/ecommerce_automation_project_skill.txt`.

### Milestone 1.2 — Interactive dashboard (implemented on develop)
- Converted the dashboard page into a client component with React state and memoized conversation filtering.
- Search field filters sample conversations by name, message, channel, and status.
- Channel filter buttons dynamically filter the conversation list and show result counts/empty state.
- 7-day, 30-day, and 90-day controls update demo KPI values and chart series.
- Workspace menu opens and switches between two local demo workspace labels.
- Notification button toggles a notification popover.
- Connect Channel opens a modal with selectable channel options and clear disclosure that provider authorization is not connected.
- Sidebar navigation updates the active section and scrolls to implemented sections; unavailable modules show an explanatory toast.
- Added transient toast feedback for demo actions.
- Added card entrance animation, chart bar growth, hover lift/shadow, nav hover, avatar motion, popover/modal/toast transitions, and focus-visible styling.
- Added `prefers-reduced-motion` support.
- Demo data only: no live API, auth, persistence, messaging provider, or real analytics integration.

## Current limitations / remaining work
- Run npm install, ESLint, TypeScript checks, and Next.js production build; dashboard changes are not yet validated in this environment.
- Replace sample metrics, conversations, workspaces, notifications, and agent status with authenticated API data.
- Implement real routes/pages for Inbox, AI Agents, Voice, Orders, Analytics, and Settings.
- Implement authentication and session management.
- Implement workspace creation, membership, switching, and roles: Owner, Admin, Agent, Analyst.
- Implement PostgreSQL migrations, workspace-scoped schema, and Row-Level Security.
- Enforce server-side tenant authorization for every tenant-owned operation.
- Implement AI orchestration, verified knowledge retrieval, guardrails, lead/order capture, and human handoff.
- Integrate WhatsApp, Messenger, Instagram, and Website Chat.
- Integrate inbound and outbound voice.
- Implement real order workflows, analytics, billing, usage metering, subscriptions, observability, rate limits, security hardening, and end-to-end tests.

## Tenant security requirements
- Every tenant-owned record must include workspace_id.
- Validate membership and permissions server-side for every request.
- Never trust a client-supplied workspace_id without authorization checks.
- Use RLS as defense in depth and test cross-workspace access denial.
- Keep privileged credentials server-side.

## Next recommended steps
1. Run install, lint, typecheck, and production build; fix any errors.
2. Implement authentication and workspace onboarding.
3. Add workspace/membership migrations, roles, and RLS.
4. Add tenant-isolation and role-permission tests.
5. Connect dashboard data and workspace controls to real authenticated APIs.
6. Implement module routes and channel/voice integrations.
7. Open a PR from develop to main; wait for explicit user approval before merging.

## Status discipline
Always label work as implemented, functional, demo-only, pending, or unverified. A UI interaction backed by local React state is not a production backend integration.
