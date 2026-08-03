# KrishiVani AI — Intelligent Agricultural Decision Support Platform

KrishiVani AI ("Voice of Agriculture") is a multilingual, voice-first AI decision-support
platform for farmers. It is **not a chatbot** — every response is produced by a reasoning
pipeline that grounds an LLM's explanation in a rule + knowledge-based **decision engine**,
not the other way around.

```
Voice Input → STT → Language Detection → Intent Classification → Entity Recognition
   → Context Builder → RAG Retrieval → Recommendation Engine → Sustainability Engine
   → LLM Explanation → TTS → Farmer Response
```

Built for the ZeAI Hackathon 2026.

## Repository layout

```
zenai/
├── backend/          FastAPI service: API, DB models, AI pipeline, RAG engine
├── frontend/          React 19 + TypeScript + Vite + Tailwind + shadcn/ui
└── docs/              Architecture, API reference, deployment guide
```

## Quick start

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # fill in GROQ_API_KEY at minimum
python scripts/seed_db.py          # creates tables + seeds demo data
python scripts/ingest_knowledge.py # builds the RAG vector index
uvicorn app.main:app --reload --port 8000
```

API docs: http://localhost:8000/api/docs

### Frontend

```bash
cd frontend
npm install
cp .env.example .env   # VITE_API_URL=http://localhost:8000/api/v1
npm run dev
```

App: http://localhost:5173

## What's fully implemented vs. scaffolded

This build targets **depth on the core differentiator, breadth on the rest** — see
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#build-scope) for the exact line.

- **Deep (real, working AI reasoning):** Voice Assistant, Crop Advisory, RAG knowledge
  retrieval, the rule-based Recommendation + Sustainability Decision Engine, the Farmer
  Dashboard, and JWT auth.
- **Scaffolded (real API + DB + UI, seeded/cached data instead of live third-party
  integrations):** Weather, Market Prices, Government Schemes, Livestock Advisory,
  Knowledge Hub, Notifications, Expert Connect, Admin Dashboard. Each has a documented
  extension point (`docs/ARCHITECTURE.md#extension-points`) to plug in a live data source.

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for shipping to Vercel + Railway/Render + Supabase.
