# CommercePilot Project Skill & Handoff

## Product
Multi-tenant e-commerce automation SaaS for multiple businesses. Planned channels: WhatsApp, Messenger, Instagram, Website Chat. Voice MVP must support inbound and outbound. AI supports Bengali, Banglish, and English; uses verified business knowledge only; never invents prices, policies, delivery terms, or order statuses; captures leads/orders; and escalates uncertain or human-requested cases.

## Engineering workflow
- Repository: https://github.com/tarekhossain0043-dot/ecommerce-automation
- Work on `develop`; use PRs into `main`.
- Do not merge to `main` unless the user explicitly asks.
- Inspect refs and files before editing.
- Never commit secrets. Keep `.env.example` placeholder-only.
- Clearly separate local UI interactions from real backend functionality.
- Never report tests/builds as passing unless execution results confirm success.

## Completed milestones

### Milestone 1 — Foundation (merged to main)
- FastAPI scaffold with configuration, root endpoint, health endpoint, and pytest test scaffold.
- Next.js App Router frontend scaffold.
- PostgreSQL + pgvector and Redis Docker Compose foundation.
- README, .gitignore, .env.example, architecture and database schema docs.
- PR #1 merged; merge SHA: `67303cb298fa5160df9cd7d7820b2853287ea7be`.

### Milestone 1.1 — Workspace dashboard UI (merged to main)
- Responsive dashboard with sidebar, workspace presentation, channel list, topbar, KPI cards, recent conversations, channel chart, AI agent status, and voice setup panel.
- Desktop, tablet, and mobile styling.
- PR #2 merged; merge SHA: `7052d06ebf3dc18782d26b92d7249c299a1b2974`.

### Milestone 1.2 — Interactive dashboard (implemented on develop)
- React state and memoized conversation filtering.
- Search filters sample conversations by name, message, channel, and status.
- Channel filters, result counts, and empty state.
- 7/30/90-day selectors update demo KPIs and chart series.
- Demo workspace switcher, notification popover, connect-channel modal.
- Sidebar active state, section scrolling, explanatory toasts for unavailable modules.
- Toast feedback, entrance animations, chart bar growth, hover lift/shadow, nav/avatar motion, modal/popover/toast transitions.
- Keyboard focus styling and `prefers-reduced-motion` support.
- All data and workspace/channel interactions remain local demo-only; no real API, authentication, persistence, or provider authorization.

### Milestone 1.3 — Frontend validation and reproducible installs (complete on develop)
- Added `npm run typecheck` to `apps/web/package.json`.
- Added GitHub Actions validation for ESLint, TypeScript, and Next.js production build.
- Fixed the workspace dropdown JSX parse error discovered by the first CI run.
- Generated and committed `apps/web/package-lock.json` (npm lockfileVersion 3; 218,790 bytes).
- CI now uses `npm ci --no-audit --no-fund`, with npm cache keyed by the committed lockfile.
- CI permissions were returned to least privilege (`contents: read`); temporary lockfile generation/upload/auto-commit steps were removed.
- Verified GitHub Actions push run #14 and pull-request run #15 passed dependency installation, ESLint, TypeScript check, and Next.js production build.
- Key commits:
  - TypeScript script: `faa1f3b3813e2a40973c5a332c4d470151d1acd7`
  - JSX fix: `fd503ededaadd9e24098d1299e3adbf98331b91b`
  - Lockfile commit: `84a5c26e99c1f78ae956faa210c1e742b6645cc1`
  - Final npm ci workflow: `55faa6aa94d2bfb5ca9ce1dd2033ecc7ec284514`

## Current validation status
- Dependency installation via committed lockfile and `npm ci`: PASSED.
- ESLint: PASSED.
- TypeScript: PASSED.
- Next.js production build: PASSED.
- Verified push run: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47506899350
- Verified pull-request run: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47506902515
- Frontend package commands run from `apps/web`; there is no root package.json/workspace configuration.
- Dashboard interactions remain demo-only; successful frontend CI does not imply live backend/API integration.

## Remaining work
1. Implement authentication and session management.
4. Implement workspace creation, membership, switching, and roles: Owner, Admin, Agent, Analyst.
5. Implement PostgreSQL migrations, workspace-scoped schema, and Row-Level Security.
6. Enforce server-side tenant authorization for every tenant-owned operation.
7. Replace demo dashboard values with authenticated API data.
8. Implement real routes/pages for Inbox, AI Agents, Voice, Orders, Analytics, and Settings.
9. Implement AI orchestration, verified knowledge retrieval, guardrails, lead/order capture, and human handoff.
10. Integrate WhatsApp, Messenger, Instagram, and Website Chat.
11. Integrate inbound and outbound voice.
12. Implement real order workflows, analytics, billing, usage metering, subscriptions, observability, rate limits, security hardening, and end-to-end tests.

## Tenant security requirements
- Every tenant-owned record must include `workspace_id`.
- Validate membership and permissions server-side for every request.
- Never trust a client-supplied workspace_id without authorization checks.
- Use RLS as defense in depth and test cross-workspace access denial.
- Keep privileged credentials server-side.

## Next recommended steps
1. Implement authentication and workspace onboarding.
2. Add workspace/membership migrations, roles, and RLS.
5. Add tenant-isolation and role-permission tests.
6. Connect dashboard data and workspace controls to authenticated APIs.
7. Implement module routes and channel/voice integrations.
8. Open PR from develop to main; wait for explicit user approval before merging.

## Status discipline
Always label work as implemented, functional, demo-only, pending, or unverified. A UI interaction backed by local React state is not a production backend integration. These repository documents are project references and do not modify the assistant's underlying model or internal skills.
