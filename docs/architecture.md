# IdeaForge — Architecture

## Model
All 11 agents use **OpenAI gpt-4o-mini** via the `OPENAI_API_KEY` in your `.env`.
No other LLM keys are needed.

## Pipeline Stages

```
User Input (JSON)
      │
      ▼
[1] User Requirement Agent       ← validates schema, writes to Redis
      │
      ▼
[2] Product Understanding Agent  ← extracts archetype, opportunity
      │
      ▼ asyncio.gather() ──────────────────────────────────────────┐
[3] Naming Creativity Agent                                        │
[4] Branding Strategy Agent    ← all 6 run concurrently           │
[5] Competitor Research Agent                                      │
[6] Domain Availability Agent                                      │
[7] Tagline Generator Agent                                        │
[8] Trend Analysis Agent                                           │
      └──────────────────────────────────────────────────────────┘
      │  (all write results to Redis; none blocks another)
      ▼
[9] Quality Evaluation Agent    ← reads all parallel outputs, ranks top 4
      │
      ▼
[10] Human Approval Agent       ← HITL: present → approve/revise
      │
      ▼
[11] Final Presentation Agent   ← assembles package + PDF
      │
      ▼
Brand Package (JSON + PDF)
```

## Shared Memory (Redis)

Every agent reads and writes through `SharedMemory`, scoped by `session_id`:

| Key | Written by | Read by |
|-----|-----------|---------|
| `branding_request` | Agent 1 | All |
| `product_context` | Agent 2 | 3,4,5,6,7,8,9 |
| `name_candidates` | Agent 3 | 6,7,8,9 |
| `brand_directions` | Agent 4 | 9 |
| `competitor_insights` | Agent 5 | 9 |
| `domain_results` | Agent 6 | 9 |
| `taglines` | Agent 7 | 9 |
| `trend_scores` | Agent 8 | 9 |
| `ranked_concepts` | Agent 9 | 10 |
| `approved_concepts` | Agent 10 | 11 |
| `final_package` | Agent 11 | API |

## Why gpt-4o-mini?

- Fast enough for parallel execution (~8–12s per agent)
- Cheap enough for multiple revision cycles
- Sufficient quality for creative brand ideation
- Single API key — no multi-provider complexity
