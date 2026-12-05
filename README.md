# CommercePilot — E-commerce Automation SaaS

Multi-tenant SaaS for AI-powered customer support, sales automation, unified messaging, order workflows, and inbound/outbound voice calling.

## Product scope
- Workspaces with tenant isolation and role-based access.
- WhatsApp, Facebook Messenger, Instagram, Website Chat, and Phone.
- AI agents grounded in verified business knowledge.
- Lead capture, order workflows, human handoff, and usage metering.
- Inbound and outbound voice calling in the first release.

## Repository layout
- `apps/web`: Next.js dashboard.
- `apps/api`: FastAPI core API.
- `services/`: planned AI orchestration, voice engine, and background worker.
- `integrations/`: messaging and telephony provider adapters.
- `database/`: schema and migrations.
- `docs/`: architecture and engineering decisions.

## Local development
Requirements: Node.js 20.9+, Python 3.11+, Docker with Compose.

Start infrastructure: `docker compose up -d postgres redis`

API:
```bash
cd apps/api
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload --port 8000
```
Health: http://localhost:8000/health · OpenAPI: http://localhost:8000/docs

Web:
```bash
cd apps/web
npm install
npm run dev
```
Dashboard: http://localhost:3000

Copy `.env.example` to `.env`. Never commit real credentials.

## Milestone 1
Establishes the monorepo, local infrastructure, minimal web and API applications, health endpoint, and architecture documentation. Authentication, tenant enforcement, migrations, AI, channels, and voice providers are future milestones and are not claimed as implemented.

## Engineering principles
1. Every business-owned record is scoped to a workspace.
2. Authorization is enforced server-side.
3. AI uses trusted business data for prices, stock, policies, and order/payment status.
4. Confirm backend results before claiming an order or payment succeeded.
5. Keep provider credentials server-side and isolate integrations behind adapters.
