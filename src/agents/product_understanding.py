"""Agent 2 — Product Understanding Agent: extracts brand opportunity."""
from src.agents.base import BaseAgent


class ProductUnderstandingAgent(BaseAgent):
    AGENT_NAME    = "Product Understanding Agent"
    SYSTEM_PROMPT = (
        "You are a senior brand strategist with 20 years of experience. "
        "You identify the deep brand opportunity beneath what founders describe literally. "
        "You surface emotional register, brand archetype signals, and cultural positioning."
    )

    async def run(self, ctx: dict = None) -> dict:
        self.log("Extracting brand opportunity")
        req = await self.memory.read("branding_request")

        result = await self.llm_json(f"""
Analyse this product brief and return a JSON object:

Product: {req['product_description']}
Category: {req['business_category']}
Audience: {req['target_audience']}
Tone: {', '.join(req.get('brand_tone', []))}
Emotions: {', '.join(req.get('desired_emotions', []))}
Competitors: {', '.join(req.get('competitor_names', []))}
Region: {req.get('country_region', 'Global')}
{f"Revision constraint: {req['revision_constraint']}" if req.get('revision_constraint') else ''}

Return:
{{
  "core_brand_opportunity": "2 sentences on the real opportunity",
  "emotional_promise": "What emotional transformation this product delivers",
  "primary_archetype": "One of: Hero, Sage, Creator, Caregiver, Explorer, Ruler",
  "secondary_archetype": "Second archetype",
  "naming_direction": "Key qualities names should evoke",
  "differentiation_whitespace": "Gap vs competitors"
}}
""")
        result = self._expect_dict(result)
        if result:
            await self.memory.write("product_context", result)
            self.log(f"Archetype identified: {result.get('primary_archetype')}")
        return result
