# IdeaForge — Agent Prompts Reference

All agents call **OpenAI gpt-4o-mini** via `BaseAgent.llm()` or `BaseAgent.llm_json()`.

## Agent 1 — User Requirement Agent
**Role:** Input validation and schema normalisation.
**Input:** Raw form dict. **Output:** `BrandingRequest` written to Redis.

## Agent 2 — Product Understanding Agent
**Role:** Extracts brand archetype, emotional promise, and differentiation opportunity.
**Prompt returns:** `core_brand_opportunity`, `primary_archetype`, `naming_direction`.

## Agent 3 — Naming Creativity Agent
**Role:** Generates 16 name candidates using portmanteau, metaphor, invented word, compound strategies.
**Prompt returns:** Array of `{name, strategy, rationale, syllables}`.

## Agent 4 — Branding Strategy Agent
**Role:** Defines 4 brand directions — archetype, visual style, colour rationale, logo prompt.
**Prompt returns:** Array of direction objects with hex colours and Midjourney prompts.

## Agent 5 — Competitor Research Agent
**Role:** Audits competitor naming conventions, identifies differentiation whitespace.
**Prompt returns:** `naming_conventions`, `differentiation_opportunities`, `names_to_avoid_similarity`.

## Agent 6 — Domain Availability Agent
**Role:** Checks `.ai`, `.io`, `.com`, `.co` availability for top 8 name candidates.
**Uses:** GoDaddy API (if key set) or length-based heuristic fallback.

## Agent 7 — Tagline Generator Agent
**Role:** Generates 3 taglines per top-6 name using benefit-led, emotion-led, aspirational frameworks.
**Prompt returns:** Dict of `{BrandName: [tagline1, tagline2, tagline3]}`.

## Agent 8 — Trend Analysis Agent
**Role:** Scores names for cultural relevance, virality potential, and saturation risk.
**Prompt returns:** Array of `{name, trend_score, virality_potential, cultural_fit}`.

## Agent 9 — Quality Evaluation Agent
**Role:** Reads all parallel outputs, scores on 6 dimensions, returns ranked top-4 concepts.
**Scoring weights:** memorability 25%, domain_avail 20%, differentiation 20%, tone_alignment 15%, trend_relevance 10%, cultural_fit 10%.

## Agent 10 — Human Approval Agent
**Role:** Presents ranked concepts to the user. Accepts approve / revise decision.
**HITL:** Supports up to 3 revision cycles (configurable via `MAX_REVISION_CYCLES`).

## Agent 11 — Final Presentation Agent
**Role:** Assembles the complete brand package — JSON, social handles, 30-day content plan, PDF.
**Output:** Written to Redis + `outputs/pdfs/` directory.
