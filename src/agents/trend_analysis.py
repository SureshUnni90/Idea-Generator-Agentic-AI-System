"""Agent 8 — Trend Analysis Agent: cultural relevance scoring (parallel)."""
from src.agents.base import BaseAgent


class TrendAnalysisAgent(BaseAgent):
    AGENT_NAME    = "Trend Analysis Agent"
    SYSTEM_PROMPT = (
        "You are a cultural intelligence analyst. You assess whether brand names feel "
        "timely, dated, or oversaturated in specific markets."
    )

    async def run(self, ctx: dict = None) -> list:
        self.log("Analysing trend alignment")
        req        = await self.memory.read("branding_request")
        candidates = await self.memory.read("name_candidates") or []
        top_names  = [c["name"] for c in candidates[:8]]

        scores = await self.llm_json(f"""
Analyse these brand names for trend alignment in {req.get('country_region', 'Global')}:

Industry: {req['business_category']}
Audience: {req.get('target_audience', '')}
Names: {', '.join(top_names)}

Return a JSON array:
[{{
  "name": "BrandName",
  "trend_score": 82,
  "virality_potential": "high|medium|low",
  "saturation_risk": "Brief note",
  "cultural_fit": "Fit for the target region"
}}]
""")
        scores = self._expect_list(scores)
        if scores:
            await self.memory.write("trend_scores", scores)
            self.log(f"Scored {len(scores)} names")
        return scores
