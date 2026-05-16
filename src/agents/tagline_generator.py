"""Agent 7 — Tagline Generator Agent: generates tagline variants (parallel)."""
from src.agents.base import BaseAgent


class TaglineGeneratorAgent(BaseAgent):
    AGENT_NAME    = "Tagline Generator Agent"
    SYSTEM_PROMPT = (
        "You are a world-class brand copywriter. "
        "You write taglines using: benefit-led, emotion-led, aspirational, and disruption frameworks. "
        "Every tagline must be under 8 words and instantly memorable."
    )

    async def run(self, ctx: dict = None) -> dict:
        self.log("Generating tagline variants")
        req        = await self.memory.read("branding_request")
        candidates = await self.memory.read("name_candidates") or []
        top_names  = [c["name"] for c in candidates[:6]]

        taglines = await self.llm_json(f"""
Generate taglines for these brand names:

Product: {req['product_description']}
Audience: {req.get('target_audience', '')}
Tone: {', '.join(req.get('brand_tone', []))}
Brand names: {', '.join(top_names)}

Return a JSON object — keys are brand names, values are arrays of 3 taglines:
{{
  "BrandName1": ["Tagline A", "Tagline B", "Tagline C"],
  "BrandName2": ["Tagline A", "Tagline B", "Tagline C"]
}}
""")
        taglines = self._expect_dict(taglines)
        if taglines:
            await self.memory.write("taglines", taglines)
            self.log(f"Taglines for {len(taglines)} names")
        return taglines
