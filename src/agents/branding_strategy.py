"""Agent 4 — Branding Strategy Agent: visual direction and brand story (parallel)."""
from src.agents.base import BaseAgent


class BrandingStrategyAgent(BaseAgent):
    AGENT_NAME    = "Branding Strategy Agent"
    SYSTEM_PROMPT = (
        "You are a brand identity strategist. You define brand personality, "
        "visual identity systems, color palettes, and brand stories."
    )

    async def run(self, ctx: dict = None) -> list:
        self.log("Building brand strategy directions")
        req  = await self.memory.read("branding_request")
        pctx = await self.memory.read("product_context") or {}

        directions = await self.llm_json(f"""
Create 4 distinct brand strategy directions for:

Product: {req['product_description']}
Archetype: {pctx.get('primary_archetype', 'Sage')}
Tone: {', '.join(req.get('brand_tone', []))}
Audience: {req.get('target_audience', '')}

Return a JSON array of 4 objects:
[{{
  "direction_id": "d1",
  "archetype": "The Sage",
  "visual_style": "minimal|bold|playful|premium|warm",
  "primary_color_hex": "#1D9E75",
  "accent_color_hex": "#EF9F27",
  "dark_color_hex": "#0c0c14",
  "brand_story_template": "2-sentence brand story",
  "logo_prompt": "Midjourney-ready logo prompt for this direction"
}}]
""")
        directions = self._expect_list(directions)
        if directions:
            await self.memory.write("brand_directions", directions)
            self.log(f"Created {len(directions)} directions")
        return directions
