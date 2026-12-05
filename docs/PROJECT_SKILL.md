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

## Milestone 1.4 — Supabase API authentication boundary (implemented on develop)
- Added Supabase Auth configuration: `SUPABASE_URL` and `SUPABASE_ANON_KEY`.
- Added `httpx` as an API runtime dependency; the backend uses only the public anon key for token verification and never uses the service-role key for end-user authentication.
- Added `get_current_user` dependency. It sends the incoming bearer token to Supabase Auth `/auth/v1/user` and trusts only the verified user identity returned by Supabase.
- Invalid/expired tokens return 401; missing provider configuration and provider outages fail closed with 503; unexpected provider responses return 502.
- Added protected endpoint `GET /api/v1/auth/me`, returning only the authenticated user's ID and email.
- Added automated tests for missing token, valid identity, invalid token, provider outage, and missing auth configuration.
- Extended GitHub Actions to run Ruff and API pytest checks alongside web validation. Pull requests now trigger API checks when `apps/api/**` changes.
- Verified push run #27 and PR run #28 passed; API suite reports 6 passed tests and Ruff reports all checks passed.
- This is backend access-token verification only. Frontend sign-in/sign-up/sign-out, refresh/session persistence, password reset, workspace membership, role checks, and tenant-scoped database access remain pending.
- Verification: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47507224515

## Milestone 1.5 — Frontend Supabase Auth lifecycle (implemented on develop)
- Added Supabase SSR and Supabase JS client dependencies and committed the regenerated npm lockfile.
- Added browser and server Supabase client factories using `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY`.
- Added Next.js 16 `proxy.ts` session refresh and route gating. Unauthenticated visitors to the dashboard are redirected to `/login`; signed-in users visiting `/login` or `/signup` are redirected to the dashboard.
- Added sign-in, sign-up, email confirmation callback, forgot-password, reset-password, and sign-out flows.
- Added a server-side dashboard auth guard using `supabase.auth.getUser()`; the dashboard profile now reflects the signed-in email and exposes sign-out.
- Added responsive auth styling and documented public Supabase environment variables in `.env.example`.
- CI run #32 passed npm install, ESLint, TypeScript, Next.js production build, API Ruff, and API tests before the workflow was restored to `npm ci`.
- Final post-change CI run #35 passed with the restored `npm ci` workflow: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47508655025. Live sign-in/email flows still require real Supabase project credentials and redirect URL configuration.
- Deployment configuration required: set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` in Vercel; configure Supabase Auth Site URL and allowed redirect URL `https://<your-domain>/auth/callback` (plus localhost for development).
- Frontend sign-in/session flows are implemented; workspace membership, workspace roles, tenant authorization, and RLS remain separate milestones.

## Milestone 1.6 — Identity and tenancy database migrations (implemented and CI-verified on develop)
- Added Alembic configuration and migration environment for PostgreSQL.
- Added runtime dependencies: SQLAlchemy 2, Alembic, and psycopg 3.
- Added migration `0001_identity_workspaces` creating `public.users`, `public.workspaces`, and `public.workspace_members`.
- User profile IDs reference Supabase `auth.users`; a database trigger synchronizes email and profile metadata.
- Added workspace slug/name constraints, role/status constraints, unique workspace membership, supporting indexes, and updated-at triggers.
- RLS is enabled immediately on all three tenant identity tables. This migration intentionally creates no permissive policies; access remains denied until policy/function migrations are implemented.
- Added CI PostgreSQL 16 service, a test-only Supabase Auth schema bootstrap, and an actual `alembic upgrade head` step before API tests.
- Added database integration tests for schema existence, RLS flags, and the Auth-to-profile trigger.
- Verified push run #63 passed PostgreSQL 16 bootstrap, `alembic upgrade head`, Ruff, 8 pytest tests (including schema/RLS/profile-trigger integration tests), web lint, TypeScript, and production build: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47509306618.

## Milestone 1.7 — Workspace onboarding and membership selection (implemented and CI-verified on develop)
- Added migration `0002_workspace_onboarding` with `create_workspace` and `list_my_workspaces` PostgreSQL RPCs. Both are `SECURITY DEFINER`, use `auth.uid()`, and are executable only by the authenticated role.
- Workspace creation atomically creates the workspace and grants the creator the `owner` membership; duplicate slugs and invalid names/slugs are rejected by database constraints/validation.
- Added authenticated FastAPI endpoints `GET /api/v1/workspaces` and `POST /api/v1/workspaces`. Requests are validated by Supabase Auth first, then the same user JWT is forwarded to Supabase PostgREST; service-role credentials are not used.
- Added API tests for listing, creating, slug normalization/validation, and duplicate conflict handling.
- Added protected `/onboarding` page for selecting existing workspaces or creating a new one.
- Dashboard now loads only the signed-in user's workspaces from the API, redirects users with no workspace to onboarding, and uses a membership-backed workspace switcher persisted in a same-site cookie.
- Verified push run #83 passed PostgreSQL 16 migration, Ruff, 13 pytest tests, web ESLint, TypeScript, and production build: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47509862086.
- Active workspace cookie is a UI selection hint only. Every workspace-scoped API request must still validate membership server-side in the next authorization milestone.

## Milestone 1.8 — Server-side workspace authorization (implemented and CI-verified on develop)
- Added migration `0003_workspace_authorization` with `is_workspace_member`, `has_workspace_role`, `get_workspace_access`, and `list_workspace_members` SECURITY DEFINER functions. Each derives identity from `auth.uid()`; no user ID is accepted from the browser.
- Added reusable FastAPI `get_workspace_context` dependency. It requires a valid UUID in `X-Workspace-ID`, validates the Supabase bearer token, and calls `get_workspace_access` with the same user JWT. Non-members/inactive members receive 403.
- Added `require_workspace_roles` dependency for owner/admin/agent/analyst authorization.
- Added `GET /api/v1/workspaces/current` for active membership context and `GET /api/v1/workspaces/current/members` restricted to owner/admin.
- Added CORS support for `X-Workspace-ID`; centralized authenticated Supabase RPC calls and preserve 401/403 semantics.
- Database integration test verifies the access and member-list RPCs. API tests cover missing/invalid workspace IDs, non-members, agent access, and owner-only member directory access.
- Verified push run #100 passed PostgreSQL migrations, Ruff, 19 pytest tests, web ESLint, TypeScript, and production build: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47510392320.
- RLS is enabled but explicit table policies and cross-workspace database isolation tests are the next milestone.

## Milestone 1.9 — Tenant RLS and cross-workspace isolation (implemented and CI-verified on develop)
- Added migration `0004_workspace_rls` with explicit least-privilege grants and policies for `users`, `workspaces`, and `workspace_members`.
- All three tables now use both ENABLE and FORCE ROW LEVEL SECURITY.
- Users can read/update only their own profile; profile updates are limited to `full_name` and `avatar_url`.
- Workspace reads require active membership. Workspace updates require owner/admin and are limited to `name`, `timezone`, and `locale`.
- Workspace member rows are readable only by the member themself or an owner/admin of that workspace. Direct membership insert/update/delete privileges are not granted; membership changes must use controlled server-side RPCs.
- Anonymous/public table access is revoked. No direct workspace insert/delete privileges are granted; workspace creation uses the authenticated RPC.
- Added real PostgreSQL 16 RLS integration tests for cross-workspace read denial, cross-workspace write denial, owner-vs-agent permissions, self-profile access, member visibility, and direct membership-write denial.
- Verified push run #106 passed Alembic migrations, Ruff, 20 pytest tests, web ESLint, TypeScript, and production build: https://github.com/tarekhossain0043-dot/ecommerce-automation/actions/runs/47510797083.
- RLS coverage currently applies to the identity/tenancy foundation tables. Every future tenant-owned table must receive an explicit RLS policy and integration test before its API is exposed.

## Remaining work
1. Replace demo dashboard metrics/conversations with authenticated workspace-scoped API data.
2. Implement production Inbox, AI Agents, Voice, Orders, Analytics, and Settings modules.
3. Implement AI orchestration, verified knowledge retrieval, guardrails, lead/order capture, and human handoff.
4. Integrate WhatsApp, Messenger, Instagram, and Website Chat.
5. Integrate inbound and outbound voice.
6. Implement production order workflows, billing, usage metering, subscriptions, observability, rate limits, security hardening, and end-to-end tests.

## Remaining work
1. Add PostgreSQL RLS policies, table grants, and cross-workspace read/write isolation tests.
2. Replace demo dashboard metrics/conversations with authenticated workspace-scoped API data.
3. Implement production Inbox, AI Agents, Voice, Orders, Analytics, and Settings modules.
4. Implement AI orchestration, verified knowledge retrieval, guardrails, lead/order capture, and human handoff.
5. Integrate WhatsApp, Messenger, Instagram, and Website Chat.
6. Integrate inbound and outbound voice.
7. Implement production order workflows, billing, usage metering, subscriptions, observability, rate limits, security hardening, and end-to-end tests.

## Remaining work
1. Enforce server-side workspace membership and role authorization for every workspace-scoped API operation.
2. Add PostgreSQL RLS policies and cross-workspace read/write isolation tests.
3. Replace demo dashboard metrics/conversations with authenticated API data.
4. Implement production Inbox, AI Agents, Voice, Orders, Analytics, and Settings modules.
5. Implement AI orchestration, verified knowledge retrieval, guardrails, lead/order capture, and human handoff.
6. Integrate WhatsApp, Messenger, Instagram, and Website Chat.
7. Integrate inbound and outbound voice.
8. Implement production order workflows, billing, usage metering, subscriptions, observability, rate limits, security hardening, and end-to-end tests.

## Remaining work
1. Enforce server-side workspace membership and role authorization for every tenant-owned operation.
2. Add Row Level Security and cross-workspace isolation tests.
3. Replace demo dashboard values with authenticated API data.
4. Implement real routes/pages for Inbox, AI Agents, Voice, Orders, Analytics, and Settings.
5. Implement AI orchestration, verified knowledge retrieval, guardrails, lead/order capture, and human handoff.
6. Integrate WhatsApp, Messenger, Instagram, and Website Chat.
7. Integrate inbound and outbound voice.
8. Implement real order workflows, analytics, billing, usage metering, subscriptions, observability, rate limits, security hardening, and end-to-end tests.

## Tenant security requirements
- Every tenant-owned record must include `workspace_id`.
- Validate membership and permissions server-side for every request.
- Never trust a client-supplied workspace_id without authorization checks.
- Use RLS as defense in depth and test cross-workspace access denial.
- Keep privileged credentials server-side.

## Next recommended steps
1. Replace dashboard demo KPIs, conversations, and channel analytics with authenticated workspace-scoped APIs.
2. Build production Inbox, AI Agents, Voice, Orders, Analytics, and Settings modules.
3. Implement AI orchestration with verified knowledge and human handoff.
4. Integrate messaging and inbound/outbound voice.
5. Add billing, usage metering, monitoring, security hardening, and end-to-end tests.

## Status discipline
Always label work as implemented, functional, demo-only, pending, or unverified. A UI interaction backed by local React state is not a production backend integration. These repository documents are project references and do not modify the assistant's underlying model or internal skills.
