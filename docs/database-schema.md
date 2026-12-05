# Initial Data Model

This schema is implemented incrementally with Alembic migrations. Migration `0001_identity_workspaces` creates the identity and tenancy foundation. Row Level Security is enabled on these tables immediately; membership policies are added in the tenant-security milestone.

## Identity and tenancy
- `users`: platform identity, mapped to the authentication provider subject.
- `workspaces`: one business tenant; name, slug, status, timezone, locale, and plan.
- `workspace_members`: workspace/user membership and role (owner, admin, agent, analyst).
- `subscriptions`: plan, billing identifiers, status, renewal dates, and limits.

## Business data
- `business_profiles`: workspace brand, contact, address, hours, policies, and settings.
- `products`: SKU, title, description, price, currency, status, and metadata.
- `inventory_items`: product/location quantities and reservation state.
- `knowledge_documents`: source, content, indexing state, and metadata.
- `knowledge_chunks`: chunk text, embedding, source reference, and workspace scope.

## Customer operations
- `channels`: provider, external account identifiers, encrypted credential reference, status, workspace.
- `customers`: workspace-scoped customer profile and normalized contact details.
- `conversations`: channel, customer, assignment, status, and timestamps.
- `messages`: direction, provider message ID, content, delivery state, and timestamps.
- `leads`: customer intent, requested product/service, status, and follow-up metadata.
- `orders`: customer, items, totals, payment/delivery state, and idempotency key.
- `order_items`: immutable product/price snapshots and quantities.

## Voice and platform operations
- `calls`: direction, provider call ID, lifecycle state, duration, and recording metadata.
- `call_transcripts`: timestamped utterances and speaker labels.
- `usage_events`: metered AI tokens, messages, call seconds, and billable event references.
- `audit_logs`: actor, workspace, action, resource, and structured metadata.

## Implemented identity migration
- Alembic config: `apps/api/alembic.ini`; migrations live in `apps/api/migrations/versions`.
- Migration `0001_identity_workspaces` creates `public.users`, `public.workspaces`, and `public.workspace_members`.
- `public.users.id` references Supabase `auth.users.id`; an Auth trigger synchronizes email, full name, and avatar metadata.
- Workspace slugs are lowercase and URL-safe; workspace status and member role/status values are constrained.
- Membership is unique per `(workspace_id, user_id)`; supporting indexes and updated-at triggers are installed.
- RLS is enabled on all three tables. No permissive policies are added in this migration, so direct browser access remains denied until explicit policies are introduced.
- Run locally from `apps/api`: `alembic upgrade head` (requires `DATABASE_URL` and a Supabase-compatible `auth.users` table).

## Implemented workspace onboarding RPCs
- Migration `0002_workspace_onboarding` adds `public.create_workspace` and `public.list_my_workspaces`.
- Both functions derive the caller from `auth.uid()`; caller identity is never accepted as a function parameter.
- `create_workspace` atomically creates the workspace and its active `owner` membership.
- Only the Supabase `authenticated` role can execute these RPCs; public execution is revoked.
- The FastAPI workspace endpoints validate the Supabase bearer token and forward that same user JWT to PostgREST.
- Workspace listing returns only active memberships for the authenticated identity.

## Implemented server-side workspace authorization
- Migration `0003_workspace_authorization` adds `is_workspace_member`, `has_workspace_role`, `get_workspace_access`, and `list_workspace_members`.
- Every function derives the caller from Supabase `auth.uid()`; caller identity is not accepted as an argument.
- FastAPI requires `X-Workspace-ID` for workspace-scoped endpoints, validates it as a UUID, and checks active membership with the caller's verified JWT.
- `GET /api/v1/workspaces/current` exposes the caller's role in the selected workspace.
- `GET /api/v1/workspaces/current/members` is restricted to owner/admin both in FastAPI dependencies and in the database RPC.
- The workspace cookie/header is a selector only, never an authorization credential.

## Implemented tenant RLS policies
- Migration `0004_workspace_rls` revokes broad privileges from PUBLIC, `anon`, and `authenticated`, then grants only the minimum required table/column privileges.
- `users`: authenticated users may select/update their own profile only; updates are limited to `full_name` and `avatar_url`.
- `workspaces`: select requires active membership; update requires owner/admin and is limited to `name`, `timezone`, and `locale`.
- `workspace_members`: select is limited to the current member or an owner/admin of that workspace. Direct writes are not granted.
- RLS is both enabled and forced on all three tables.
- Workspace creation and member listing use narrowly scoped authenticated SECURITY DEFINER RPCs; browser-supplied IDs are never accepted as identity.
- CI runs PostgreSQL 16 isolation tests covering cross-workspace read/write denial and role-based permissions.

## Required invariants
- Every tenant-owned table has a non-null `workspace_id`.
- Composite foreign keys prevent cross-workspace references.
- Index tenant-owned tables by workspace ID for tenant-scoped access.
- Use PostgreSQL RLS; policies derive workspace membership from trusted identity context.
- Store money as integer minor units plus ISO currency code, never floating point.
- Store timestamps in UTC; retain workspace timezone for display and business-hour calculations.
- Snapshot order item price/title so catalog changes do not rewrite historical orders.
- Keep provider tokens encrypted or in a secrets manager, never plaintext in logs.
- Use idempotency keys for webhook processing and order creation.
