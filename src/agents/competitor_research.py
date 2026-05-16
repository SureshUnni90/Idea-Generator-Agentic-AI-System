"""Agent 5 — Competitor Research Agent: market differentiation audit (parallel)."""
from src.agents.base import BaseAgent


class CompetitorResearchAgent(BaseAgent):
    AGENT_NAME    = "Competitor Research Agent"
    SYSTEM_PROMPT = (
        "You are a competitive intelligence analyst specialising in brand strategy. "
        "You identify naming patterns, visual clichés, and positioning gaps."
    )

    async def run(self, ctx: dict = None) -> dict:
        self.log("Running competitor brand audit")
        req = await self.memory.read("branding_request")
        competitors = req.get("competitor_names", [])

        result = await self.llm_json(f"""
Analyse the competitive brand landscape:

Category: {req['business_category']}
Competitors: {', '.join(competitors)}
Region: {req.get('country_region', 'Global')}

Return a JSON object:
{{
  "naming_conventions": "What naming patterns dominate this category",
  "visual_cliches": "Overused logo/colour patterns",
  "differentiation_opportunities": ["Opp 1", "Opp 2", "Opp 3"],
  "names_to_avoid_similarity": ["Pattern 1", "Pattern 2"],
  "competitor_insights": {{
    "CompetitorName": {{
      "positioning": "How they position",
      "naming_style": "Descriptive/invented/acronym",
      "weakness": "Brand gap"
    }}
  }}
}}
""")
        result = self._expect_dict(result)
        if result:
            await self.memory.write("competitor_insights", result)
            self.log("Competitor audit complete")
        return result
