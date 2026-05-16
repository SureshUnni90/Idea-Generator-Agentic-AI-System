"""Agent 9 — Quality Evaluation Agent: scores, ranks, returns top 4 concepts."""
from src.agents.base import BaseAgent


class QualityEvaluationAgent(BaseAgent):
    AGENT_NAME    = "Quality Evaluation Agent"
    SYSTEM_PROMPT = (
        "You are a brand evaluation expert. You score brand concepts on a rigorous "
        "multi-dimensional rubric and return only the strongest 4 concepts as a ranked list."
    )

    async def run(self, ctx: dict = None) -> list:
        self.log("Scoring and ranking all concepts")

        req        = await self.memory.read("branding_request") or {}
        candidates = await self.memory.read("name_candidates")  or []
        directions = await self.memory.read("brand_directions") or []
        taglines   = await self.memory.read("taglines")         or {}
        domains    = await self.memory.read("domain_results")   or {}
        comp       = await self.memory.read("competitor_insights") or {}
        trends     = await self.memory.read("trend_scores")     or []

        trend_map = {t["name"]: t.get("trend_score", 75) for t in trends} if isinstance(trends, list) else {}
        top_names = [c["name"] for c in candidates[:8]]

        ranked = await self.llm_json(f"""
Evaluate and rank brand concepts for this product.

Product: {req.get('product_description', '')}
Category: {req.get('business_category', '')}
Tone: {', '.join(req.get('brand_tone', []))}
Region: {req.get('country_region', 'Global')}
Competitors to differentiate from: {', '.join(req.get('competitor_names', []))}

Name candidates: {top_names}
Naming patterns to avoid: {comp.get('names_to_avoid_similarity', [])}
Trend scores available: {trend_map}

Score each on: memorability (25%), domain_avail (20%), differentiation (20%),
tone_alignment (15%), trend_relevance (10%), cultural_fit (10%).

Return a JSON array of your TOP 4 concepts, sorted best first:
[{{
  "id": "c1",
  "name": "BrandName",
  "overall_score": 87,
  "archetype": "The Sage",
  "brand_story": "Two-sentence brand story.",
  "taglines": ["Tagline 1", "Tagline 2", "Tagline 3"],
  "domains": [
    {{"domain": "name.ai", "available": true}},
    {{"domain": "name.io", "available": true}},
    {{"domain": "name.com", "available": false}},
    {{"domain": "getname.com", "available": true}}
  ],
  "colors": [
    {{"hex": "#1D9E75", "name": "Primary"}},
    {{"hex": "#EF9F27", "name": "Accent"}},
    {{"hex": "#0c0c14", "name": "Dark"}}
  ],
  "score_dimensions": {{
    "memorability": 91,
    "domain_avail": 75,
    "differentiation": 88,
    "tone_alignment": 94,
    "trend_relevance": 82,
    "cultural_fit": 89
  }},
  "logo_style_prompt": "Detailed Midjourney-ready logo prompt.",
  "campaign_concept": "Launch campaign strategy with platform-specific ideas.",
  "hashtag": "#BrandHashtag"
}}]
""")
        if ranked and isinstance(ranked, list) and len(ranked) > 0:
            sorted_concepts = sorted(ranked, key=lambda x: x.get("overall_score", 0), reverse=True)[:4]
            await self.memory.write("ranked_concepts", sorted_concepts)
            self.log(f"Top concept: {sorted_concepts[0]['name']} ({sorted_concepts[0].get('overall_score')}/100)")
            return sorted_concepts

        self.log("LLM returned no concepts — will use fallback", "warning")
        return []
