# Architecture Overview

## Product shape
CommercePilot is a multi-tenant SaaS. A workspace represents one business. Users may belong to multiple workspaces through membership records and receive workspace-scoped roles.

## Runtime boundaries
- **Web app:** Next.js dashboard and website-chat client.
- **Core API:** FastAPI authentication boundary, workspace authorization, business APIs, and integration webhooks.
- **AI orchestration:** Builds grounded responses and selects approved tools. It does not own authoritative product, inventory, payment, or order state.
- **Voice engine:** Manages inbound/outbound call sessions, streaming audio, transcription, speech synthesis, interruption, and transfer.
- **Worker:** Executes retries, scheduled follow-ups, indexing, and asynchronous jobs.
- **Provider adapters:** Encapsulate Meta messaging APIs and telephony provider APIs.

## Authentication boundary
- Supabase Auth is the identity provider.
- The API validates bearer access tokens through Supabase Auth `/auth/v1/user` using the public anon key.
- The backend exposes `GET /api/v1/auth/me` for the verified user identity.
- Never use the Supabase service-role key to authenticate an end user.
- Frontend sign-in/session refresh, workspace membership, and tenant authorization are separate implementation milestones.
- Current implementation performs a Supabase Auth verification request for each protected API request; monitor latency and availability before considering local JWKS verification.

## Tenant isolation
1. Resolve the authenticated user and active workspace on the server.
2. Verify workspace membership and role for every protected operation.
3. Scope all tenant-owned database queries by workspace ID.
4. Enforce PostgreSQL Row Level Security as defense in depth.
5. Never trust a workspace ID supplied by the browser without membership validation.
6. Keep service-role credentials and provider secrets server-side.

## Conversation lifecycle
1. Receive a provider webhook or website widget event.
2. Verify provider signature and normalize the event.
3. Resolve the connected channel to exactly one workspace.
4. Load only that workspace's conversation and knowledge context.
5. AI may call allowlisted tools: product lookup, inventory check, lead save, order creation, and human handoff.
6. Validate tool arguments and authorization; execute state changes transactionally.
7. Send the response through the originating provider adapter.
8. Persist message/call events, tool outcomes, and usage records.

## AI trust boundaries
- Ground prices, inventory, delivery rules, offers, and policies in current workspace data.
- Do not claim an order or payment succeeded until the backend confirms it.
- Unknown or conflicting facts trigger clarification or human handoff.
- Tool execution is permission-checked, idempotent where possible, and auditable.

## Voice MVP
Both inbound and outbound calls are in scope. Keep provider-specific code behind a telephony interface. The lifecycle covers ringing, answered, active, interrupted, transferred, completed, failed, and timed out. Store consent/recording configuration per workspace and apply applicable laws and provider policies before recording or automated outreach.

## Initial deployment topology
- Next.js web app: Vercel or Node-compatible hosting.
- FastAPI, worker, and Redis: Render or equivalent container hosting.
- PostgreSQL with pgvector: managed PostgreSQL/Supabase.
- Secrets: hosting provider secret manager; never committed to Git.

## Frontend authentication session
- Browser and server clients use Supabase SSR with the public anon key only.
- Next.js `proxy.ts` refreshes auth cookies and redirects unauthenticated dashboard requests to sign-in.
- Email/password sign-up and sign-in, email confirmation callback, password recovery/update, and sign-out are implemented in the web app.
- The dashboard performs a server-side `auth.getUser()` check before rendering.
- Configure `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` in the web deployment, and allow the callback URL in Supabase Auth settings.
- This establishes identity only. Workspace membership, active workspace selection, roles, tenant-scoped API access, and RLS are enforced in later milestones.

## PostgreSQL identity and workspace schema
- Alembic manages migrations from `apps/api/migrations`.
- The first migration creates `public.users`, `public.workspaces`, and `public.workspace_members`.
- User profiles are linked to Supabase Auth identities through `auth.users(id)`; a database trigger synchronizes basic profile metadata.
- Membership is unique per workspace/user pair and roles are constrained to owner, admin, agent, or analyst.
- RLS is enabled on these tables at creation. Policies are deliberately restrictive until the workspace authorization migration adds explicit access rules.
- CI validates the migration against PostgreSQL 16 with a test-only Supabase Auth schema bootstrap.

## Workspace onboarding and selection
- The authenticated user loads workspace memberships through `GET /api/v1/workspaces`.
- New workspaces are created through `POST /api/v1/workspaces`, which calls the `create_workspace` RPC using the caller's verified Supabase JWT.
- The database atomically assigns the creator the owner role.
- The onboarding page lets users select an existing workspace or create a new one.
- The selected workspace ID is stored in a same-site cookie for UI continuity only. It is not an authorization credential.
- Every workspace-scoped API must validate the selected workspace against the authenticated user's membership and role; never trust the cookie or an X-Workspace-ID header by itself.

## Workspace-scoped authorization
- Workspace-scoped API endpoints require both a verified Supabase bearer token and an `X-Workspace-ID` UUID.
- The API forwards the same user JWT to `get_workspace_access`; the database returns an active workspace membership only when `auth.uid()` is a member.
- The active workspace ID from a browser cookie/header is a selector only. It is never trusted without the database membership check.
- Role checks use `require_workspace_roles` in FastAPI and matching database RPC checks for sensitive operations.
- Workspace member directory access is limited to owner/admin at both API and SQL layers.
- Migration 0003 supplies membership/role helper functions; the next migration adds explicit RLS policies and table grants.

## Tenant data access and RLS
- The identity/tenancy tables `users`, `workspaces`, and `workspace_members` have RLS enabled and forced.
- User profile access is self-only; workspace reads require active membership; workspace updates require owner/admin; membership reads are self or owner/admin only.
- Broad PUBLIC/anon privileges and direct membership writes are revoked. Workspace creation is performed through a narrowly scoped authenticated RPC.
- The browser workspace cookie and `X-Workspace-ID` header are selectors only. API authorization and RLS derive identity from the verified Supabase JWT via `auth.uid()`.
- Cross-workspace read/write isolation is covered by PostgreSQL integration tests.
- Before exposing any new tenant-owned table through an API, add its workspace_id, enable and force RLS, define least-privilege policies, and add cross-tenant integration tests.
