# NexaPilot Bedrock

**AI Operations Platform for Automating Business Workflows (AWS Bedrock Multi-Model Edition)**

A production-style multi-agent backend featuring FastAPI, a LangGraph orchestrator, async PostgreSQL persistence, AWS Bedrock multi-model routing (`Amazon Nova Micro` + `Claude Sonnet`), Qdrant RAG with Titan Embeddings v2, prompt caching, recursive PII redaction, LangSmith tracing, Apollo.io firmographic enrichment, and Dockerized CI/CD publishing to GitHub Packages (`ghcr.io`).

    User → Auth0 / FastAPI (Nova Micro Input Guardrail) → Intent Router (Cache vs Live) → LangGraph Orchestrator → { Research | Lead | Ops } Agent → PII Sanitizer → Postgres → n8n → Gmail / Slack / APIs

## Stack & Advanced Architecture

- **FastAPI** — async web framework, versioned REST API (`/v1`)
- **LangGraph** — multi-agent orchestration graph (Research, Lead, Ops agents)
- **SQLAlchemy 2.0 (async) + Alembic** — Postgres persistence, session history, and prompt caching tables
- **Auth0 OIDC** — RS256 JWT access token verification
- **AWS Bedrock Multi-Model Gateway** — cost-optimized dual-model routing via `langchain-aws` & `boto3` (`Amazon Nova Micro` for guardrails, intent routing, and lead scoring; `Claude Sonnet` for complex reasoning)
- **Qdrant Vector Store & Titan Embeddings** — semantic RAG search powered by `amazon.titan-embed-text-v2:0` (1024 dimensions)
- **ARQ + Redis** — non-blocking background worker queue for multi-agent workflow execution
- **Output Guardrails** — recursive PII redaction (masking emails, phones, keys, and DB URIs)
- **LangSmith** — native telemetry and multi-agent execution tracing
- **structlog** — structured JSON logging
- **pytest + httpx** — automated test suite against async ASGI app
- **Docker (multi-stage)** — production container image
- **GitHub Actions** — lint → test → build → push to `ghcr.io/waheedweins/nexapilot-ai`

## Project Layout

    nexapilot-bedrock/
    ├── app/
    │   ├── main.py                  # FastAPI app factory & ARQ Redis pool lifespan
    │   ├── config.py                # Typed environment configuration (Pydantic Settings)
    │   ├── logging_config.py        # Structured JSON / console logger
    │   ├── api/
    │   │   ├── deps.py              # Shared dependencies (DB session, Auth0 JWT verification)
    │   │   └── routers/
    │   │       ├── health.py        # Liveness & readiness probes
    │   │       ├── agents.py        # /v1/agents/* — enqueue orchestrator & retrieve sessions
    │   │       └── webhooks.py      # Secured inbound n8n webhook receiver
    │   ├── core/
    │   │   ├── llm.py               # Centralized AWS Bedrock LLM gateway (Nova Micro + Sonnet)
    │   │   ├── cache.py             # PostgreSQL prompt caching layer (SHA-256 signatures)
    │   │   ├── guardrails.py        # Nova Micro semantic prompt-injection input firewall
    │   │   ├── lead_intent.py       # Nova Micro intent router (cache vs live research)
    │   │   ├── output_guardrails.py # Recursive PII redaction and sanitization
    │   │   └── rag.py               # Qdrant RAG client using AWS Titan Embeddings v2
    │   ├── graph/
    │   │   └── orchestrator.py      # LangGraph StateGraph wiring the 3 agents
    │   ├── agents/
    │   │   ├── base.py              # Shared graph state TypedDict & protocol
    │   │   ├── research_agent.py    # Hybrid research (Qdrant RAG, Apollo.io, Tavily Search)
    │   │   ├── lead_agent.py        # B2B lead scoring & qualification (Bedrock Nova Micro)
    │   │   └── ops_agent.py         # Automated execution & Human-in-the-Loop safety gate
    │   ├── tools/
    │   │   ├── web_search.py        # Pluggable search tool (Tavily-compatible interface)
    │   │   └── apollo.py            # Professional B2B firmographic & enrichment client
    │   ├── memory/
    │   │   └── session_store.py     # Session state & message history persisted to Postgres
    │   ├── workers/
    │   │   └── arq_worker.py        # ARQ background worker executing LangGraph tasks
    │   └── database/
    │       ├── session.py           # Async SQLAlchemy engine & session factory
    │       └── models.py            # ORM models (AgentSession, SessionMessage, Lead, PromptCache)
    ├── alembic/                     # Database migrations
    ├── scripts/
    │   └── ingest_docs.py           # Ingests internal playbooks into Qdrant
    ├── tests/                       # Automated unit, API & AI eval test suite
    ├── .github/workflows/ci-cd.yml
    ├── Dockerfile
    ├── docker-compose.yml
    ├── requirements.txt
    ├── requirements-dev.txt
    ├── .env.example
    └── pyproject.toml

## Local Development

Start the stack:

    cp .env.example .env
    docker compose up --build

- API: `http://localhost:8000`
- Docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

Run migrations and ingest initial RAG playbooks (inside the app container, or locally against PostgreSQL/Qdrant):

    alembic upgrade head
    python scripts/ingest_docs.py

Run tests:

    pip install -r requirements.txt -r requirements-dev.txt
    pytest -v

## API Endpoints

All business endpoints are versioned under `/v1` and protected by **Auth0 OIDC JWT Bearer tokens** (verified via JWKS).

- `GET /health` — liveness probe, no auth
- `GET /health/ready` — readiness probe verifying database reachability
- `POST /v1/agents/invoke` — enqueue the orchestrator graph with guardrails, intent routing, and caching

        {
          "task_type": "lead_qualification",
          "session_id": "optional-session-id",
          "payload": { "company_name": "Acme Corp", "website": "[https://acme.com](https://acme.com)" }
        }

- `GET /v1/agents/sessions/{session_id}` — retrieve past session state and history
- `POST /v1/webhooks/n8n` — inbound webhook receiver for self-hosted n8n workflows (secured via HMAC signature)

## CI/CD Pipeline

`.github/workflows/ci-cd.yml` runs on every push/PR to `main`:

1. **lint** — `ruff check .`
2. **test** — runs `pytest` against a live Postgres service container with Alembic migrations
3. **build-and-push** (main branch only) — builds multi-stage Docker image and pushes it to **GitHub Packages** (`ghcr.io/waheedweins/nexapilot-ai`) tagged with commit SHA and `latest`.

To pull the production image:

    docker pull ghcr.io/waheedweins/nexapilot-ai:latest

## Roadmap & Status

- [x] Phase 1: FastAPI, Async SQLAlchemy, Alembic, Docker, CI/CD pipeline
- [x] Phase 2: LangGraph multi-agent orchestrator (Research, Lead, Ops agents)
- [x] Phase 3: PostgreSQL session persistence & prompt caching layer
- [x] Phase 4: Auth0 OIDC security, Nova Micro input guardrails, and PII output redaction
- [x] Phase 5: Centralized AWS Bedrock LLM gateway with multi-model routing (`Amazon Nova Micro` & `Claude Sonnet`)
- [x] Phase 6: Human-in-the-Loop (HITL) safety allowlist and n8n webhook dispatcher
- [x] Phase 7: LangSmith tracing instrumentation & Apollo.io firmographic enrichment tools
- [x] Phase 8: Qdrant vector store RAG integration with AWS Titan Embeddings v2 & automated AI evaluation pipelines
