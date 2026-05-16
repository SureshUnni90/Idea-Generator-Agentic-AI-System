"""Agent 3 — Naming Creativity Agent: generates name candidates (parallel)."""
from src.agents.base import BaseAgent


class NamingCreativityAgent(BaseAgent):
    AGENT_NAME    = "Naming Creativity Agent"
    SYSTEM_PROMPT = (
        "You are a world-class brand naming specialist. "
        "You create memorable, distinctive names using: portmanteau, metaphor, "
        "invented word, compound, Latin/Greek roots, abstract. "
        "Every name must be phonetically clean, globally safe, ideally ≤3 syllables."
    )

    async def run(self, ctx: dict = None) -> list:
        self.log("Generating name candidates")
        req  = await self.memory.read("branding_request")
        pctx = await self.memory.read("product_context") or {}

        candidates = await self.llm_json(f"""
Generate 16 brand name candidates for this product.

Product: {req['product_description']}
Category: {req['business_category']}
Archetype: {pctx.get('primary_archetype', 'Sage')}
Naming direction: {pctx.get('naming_direction', 'evocative, modern')}
Style preference: {req.get('preferred_naming_style', 'short invented word')}
Region: {req.get('country_region', 'Global')}
{f"MUST follow: {req['revision_constraint']}" if req.get('revision_constraint') else ''}

Return a JSON array of 16 objects:
[{{"name":"BrandName","strategy":"portmanteau|metaphor|invented|compound","rationale":"Why it works","syllables":2}}]
""")
        candidates = self._expect_list(candidates)
        if candidates:
            await self.memory.write("name_candidates", candidates)
            self.log(f"Generated {len(candidates)} candidates")
        return candidates
