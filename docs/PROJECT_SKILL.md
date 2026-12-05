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

### Milestone 1.3 — Frontend validation setup (implemented on develop; execution pending)
- Added `npm run typecheck` script to `apps/web/package.json`.
- Added GitHub Actions workflow at `.github/workflows/web-validation.yml`.
- Workflow is configured to install dependencies, run ESLint, run TypeScript checks, and build the Next.js app on relevant pushes/PRs.
- Workflow execution result has not yet been confirmed; do not mark validation as passed.
- Commits:
  - package script: `faa1f3b3813e2a40973c5a332c4d470151d1acd7`
  - CI workflow: `977d7a3e43dc057e8222776b1cbbd70dd600af12`

## Current validation status
- Dashboard lint: NOT VERIFIED.
- TypeScript check: NOT VERIFIED.
- Next.js production build: NOT VERIFIED.
- GitHub Actions run for the new workflow: no run was returned by the available run lookup at last check.
- There is no root package.json or workspace-level package manager configuration; frontend commands must run from `apps/web`.
- No frontend lockfile was present when inspected. CI currently uses `npm install`, not `npm ci`.

## Remaining work
1. Confirm GitHub Actions is enabled and obtain a successful web-validation run; fix all reported lint/type/build failures.
2. Add and commit a reproducible npm lockfile; switch CI to `npm ci`.
3. Implement authentication and session management.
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
1. Complete and verify frontend CI (lint, typecheck, production build).
2. Add reproducible lockfile and reliable CI install.
3. Implement authentication and workspace onboarding.
4. Add workspace/membership migrations, roles, and RLS.
5. Add tenant-isolation and role-permission tests.
6. Connect dashboard data and workspace controls to authenticated APIs.
7. Implement module routes and channel/voice integrations.
8. Open PR from develop to main; wait for explicit user approval before merging.

## Status discipline
Always label work as implemented, functional, demo-only, pending, or unverified. A UI interaction backed by local React state is not a production backend integration. These repository documents are project references and do not modify the assistant's underlying model or internal skills.
