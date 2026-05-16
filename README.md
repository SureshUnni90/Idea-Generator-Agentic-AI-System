# ⚡ IdeaForge — Agentic Branding AI

> 11 specialized AI agents collaborate asynchronously to generate complete brand identities — names, taglines, domains, strategies, and launch campaigns — in ~30 seconds.

**Model:** OpenAI `gpt-4o-mini` — your existing OpenAI API key is all you need.

---

## 🚀 Quick Start (3 commands)

```bash
# 1. Clone and install
git clone https://github.com/SureshUnni90/ideaforge.git
cd ideaforge
pip install -r requirements.txt

# 2. Configure (add your OpenAI key)
cp .env.example .env
# Open .env and set: OPENAI_API_KEY=sk-...

# 3a. Run CLI (simplest)
python main.py run

# 3b. Run API + UI (full experience)
python main.py api        # terminal 1 → http://localhost:8000
streamlit run frontend/streamlit_app.py  # terminal 2 → http://localhost:8501

# 3c. Docker (everything at once)
docker-compose up --build
```

---

## 🤖 The 11 Agents

| # | Agent | Role | Mode |
|---|-------|------|------|
| 1 | User Requirement Agent | Validates and stores input | Sequential |
| 2 | Product Understanding Agent | Extracts archetype & opportunity | Sequential |
| 3 | Naming Creativity Agent | 16 name candidates | **Parallel** |
| 4 | Branding Strategy Agent | Visual direction & brand story | **Parallel** |
| 5 | Competitor Research Agent | Market differentiation audit | **Parallel** |
| 6 | Domain Availability Agent | Real-time domain checks | **Parallel** |
| 7 | Tagline Generator Agent | 3 taglines per concept | **Parallel** |
| 8 | Trend Analysis Agent | Cultural relevance scoring | **Parallel** |
| 9 | Quality Evaluation Agent | Scores & ranks top 4 | Sequential |
| 10 | Human Approval Agent | HITL review (max 3 revisions) | HITL |
| 11 | Final Presentation Agent | Brand package + PDF | Sequential |

---

## 📁 Project Structure

```
ideaforge/
├── main.py                        ← entry point (api / ui / run)
├── .env.example                   ← copy to .env, add OPENAI_API_KEY
├── requirements.txt
├── pyproject.toml
├── Dockerfile
├── docker-compose.yml
│
├── config/
│   ├── settings.py                ← all config from .env
│   └── llm_config.py              ← gpt-4o-mini config
│
├── src/
│   ├── agents/                    ← all 11 agent files
│   │   ├── base.py                ← BaseAgent (llm, llm_json, retry)
│   │   ├── user_requirement.py
│   │   ├── product_understanding.py
│   │   ├── naming_creativity.py
│   │   ├── branding_strategy.py
│   │   ├── competitor_research.py
│   │   ├── domain_availability.py
│   │   ├── tagline_generator.py
│   │   ├── trend_analysis.py
│   │   ├── quality_evaluation.py
│   │   ├── human_approval.py
│   │   └── final_presentation.py
│   │
│   ├── memory/
│   │   ├── shared_memory.py       ← Redis-backed (in-memory fallback)
│   │   └── vector_store.py        ← ChromaDB RAG (optional)
│   │
│   ├── orchestration/
│   │   ├── workflow.py            ← main async pipeline
│   │   └── group_chat.py          ← AutoGen GroupChat (optional)
│   │
│   ├── schemas/
│   │   ├── branding_request.py
│   │   ├── brand_concept.py
│   │   └── shared_state.py
│   │
│   └── tools/
│       ├── domain_lookup.py       ← GoDaddy API + heuristic fallback
│       ├── competitor_search.py   ← Tavily (optional)
│       └── pdf_generator.py       ← ReportLab PDF
│
├── api/
│   └── main.py                    ← FastAPI + WebSocket
│
├── frontend/
│   └── streamlit_app.py           ← Streamlit dashboard
│
├── tests/
│   └── test_workflow.py           ← pytest suite
│
├── docs/
│   ├── architecture.md
│   └── agent_prompts.md
│
└── outputs/
    └── pdfs/                      ← generated brand PDFs
```

---

## ⚙️ Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `OPENAI_API_KEY` | ✅ | — | Your OpenAI key (gpt-4o-mini) |
| `REDIS_URL` | — | `redis://localhost:6379/0` | Redis URL (in-memory fallback if absent) |
| `CHROMA_PERSIST_DIR` | — | `./chroma_db` | ChromaDB path (optional RAG) |
| `GODADDY_API_KEY` | — | — | Domain lookup (heuristic fallback if absent) |
| `TAVILY_API_KEY` | — | — | Web search (LLM fallback if absent) |
| `MAX_REVISION_CYCLES` | — | `3` | Max HITL revision rounds |

---

## 🧪 Run Tests

```bash
pytest tests/ -v
```

---

## 📦 Sample Output

```json
{
  "brand_name": "Claira",
  "tagline": "Learn at the speed of you.",
  "archetype": "The Sage",
  "overall_score": 91,
  "domains": [{"domain": "claira.ai", "available": true}],
  "hashtag": "#ClairaClarity"
}
```

---

## 👤 Author

Built by **Suresh** · [GitHub: SureshUnni90](https://github.com/SureshUnni90)

MIT License
