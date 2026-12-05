# CommercePilot Project Skill & Handoff

## Product
Multi-tenant e-commerce automation SaaS for multiple businesses. Planned channels: WhatsApp, Messenger, Instagram, Website Chat. Voice MVP scope is inbound and outbound. AI must answer from verified business knowledge, never invent prices/policies/order status, capture leads/orders, and escalate uncertain or sensitive customer interactions to a human.

## Engineering workflow
- Repository: https://github.com/tarekhossain0043-dot/ecommerce-automation
- Work on `develop`; use PRs into `main`.
- Do not merge to `main` without the user's explicit instruction.
- Inspect branch heads and existing files before editing.
- Never commit real credentials. Keep secrets server-side and use safe placeholders in `.env.example`.
- Report tests/builds as unverified unless actually run.

## Completed milestones

### Milestone 1 — Foundation scaffold (merged to main)
- FastAPI backend scaffold and health endpoint.
- Next.js App Router frontend scaffold.
- PostgreSQL + pgvector and Redis Docker Compose foundation.
- Environment example, README, .gitignore.
- Architecture and database schema planning docs.
- PR #1 merged to main; merge commit: `67303cb298fa5160df9cd7d7820b2853287ea7be`.
- No dependency install, test suite, or production build was run at that time.

### Milestone 1.1 — Workspace dashboard UI (implemented on develop)
- Replaced the temporary four-card landing page with a responsive SaaS workspace overview.
- Added sidebar navigation and workspace switcher presentation.
- Added channel connection status presentation for WhatsApp, Messenger, Instagram, and Website Chat.
- Added topbar, search field presentation, notification control presentation, owner profile.
- Added KPI cards, recent conversation list, channel performance chart, AI agent status, and voice setup panel.
- Added desktop, tablet, and mobile responsive styling.
- Added accessible labels and keyboard focus styling.
- Demo metrics, conversations, channel states, and agent status are static mock data. UI controls and links are presentation/navigation placeholders, not connected product functionality.
- This UI milestone is committed on `develop`; it has not been merged to `main` unless a later verified merge is recorded here.

## Current implementation limits / remaining work
- Run npm install, lint, TypeScript checks, and Next.js production build; none are confirmed for the dashboard UI yet.
- Replace all demo metrics and conversation rows with authenticated API data.
- Implement actual navigation routes/pages for Inbox, AI Agents, Voice, Orders, Analytics, and Settings.
- Make search, notification, workspace switcher, connect-channel and action controls functional.
- Authentication and session management.
- Workspace creation, membership, switching, and role-based access control (Owner, Admin, Agent, Analyst).
- PostgreSQL migrations, workspace-scoped data model, and Row-Level Security.
- Server-side tenant authorization for every tenant-owned operation.
- AI orchestration, verified knowledge retrieval, guardrails, lead capture, order capture, and human handoff.
- WhatsApp, Messenger, Instagram, and website chat integrations.
- Inbound and outbound voice provider integration.
- Order workflows, analytics backed by real events, billing, usage metering, and subscription management.
- Production deployment configuration, observability, rate limiting, security hardening, and end-to-end tests.

## Tenant security rules
- Every tenant-owned row must carry a workspace identifier.
- Verify workspace membership and permissions server-side on every request.
- Never trust a client-supplied workspace ID without authorization checks.
- Enforce tenant isolation with database RLS as defense in depth.
- Add tests proving one workspace cannot read or modify another workspace's data.
- Keep service-role credentials on the server only.

## Next recommended milestone
1. Validate dashboard build/lint/typecheck.
2. Implement authentication and workspace onboarding.
3. Add workspace and membership migrations with role model.
4. Enforce tenant authorization and RLS.
5. Add automated tests for tenant isolation and roles.
6. Connect dashboard to real workspace/session data.
7. Open a PR from develop to main; wait for explicit user approval before merge.

## Status reporting
Always distinguish **implemented**, **functional**, **demo-only**, **pending**, and **unverified**. A visual mockup does not mean the underlying integration or workflow is complete.
