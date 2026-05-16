"""Agent 11 — Final Presentation Agent: assembles the complete brand package."""
from datetime import datetime
from src.agents.base import BaseAgent
from src.tools.pdf_generator import generate_brand_pdf


class FinalPresentationAgent(BaseAgent):
    AGENT_NAME    = "Final Presentation Agent"
    SYSTEM_PROMPT = (
        "You are a brand presentation specialist. "
        "You produce polished, complete brand packages that clients can act on immediately."
    )

    async def run(self, ctx: dict = None) -> dict:
        self.log("Assembling final brand package")

        approved = await self.memory.read("approved_concepts") or []
        req      = await self.memory.read("branding_request")  or {}

        if not approved:
            self.log("No approved concepts in memory", "error")
            return {}

        concept = approved[0]

        # Enrich with social handles
        enriched = await self._enrich(concept, req)

        package = {
            "session_id":       self.memory.session_id,
            "brand_name":       concept.get("name", ""),
            "tagline":          concept.get("taglines", [""])[0],
            "all_taglines":     concept.get("taglines", []),
            "archetype":        concept.get("archetype", ""),
            "brand_story":      concept.get("brand_story", ""),
            "colors":           concept.get("colors", []),
            "domains":          concept.get("domains", []),
            "overall_score":    concept.get("overall_score", 0),
            "score_dimensions": concept.get("score_dimensions", {}),
            "logo_style_prompt": concept.get("logo_style_prompt", ""),
            "campaign_concept": concept.get("campaign_concept", ""),
            "hashtag":          concept.get("hashtag", ""),
            "social_handles":   enriched.get("social_handles", {}),
            "content_plan":     enriched.get("content_plan", []),
            "generated_at":     datetime.utcnow().isoformat(),
            "product_brief":    req.get("product_description", ""),
        }

        await self.memory.write("final_package", package)

        # PDF — graceful skip if ReportLab not installed
        try:
            pdf_path = await generate_brand_pdf(package)
            if pdf_path:
                package["pdf_path"] = pdf_path
                self.log(f"PDF: {pdf_path}")
        except Exception as e:
            self.log(f"PDF skipped: {e}", "warning")

        self.log(f"Package complete: {package['brand_name']}")
        return package

    async def _enrich(self, concept: dict, req: dict) -> dict:
        result = await self.llm_json(f"""
Enrich this brand with social strategy:

Brand: {concept.get('name', '')}
Tagline: {concept.get('taglines', [''])[0]}
Audience: {req.get('target_audience', '')}
Region: {req.get('country_region', 'Global')}

Return JSON:
{{
  "social_handles": {{
    "instagram": "@handle",
    "x_twitter": "@handle",
    "linkedin": "company/handle",
    "tiktok": "@handle"
  }},
  "content_plan": [
    {{"week": 1, "theme": "Launch", "posts": ["Idea 1", "Idea 2"]}},
    {{"week": 2, "theme": "Social proof", "posts": ["Idea 1"]}},
    {{"week": 3, "theme": "Feature spotlight", "posts": ["Idea 1"]}},
    {{"week": 4, "theme": "Community", "posts": ["Idea 1"]}}
  ]
}}
""")
        # Guard against LLM returning a list (or anything non-dict) —
        # callers read `.get("social_handles")` / `.get("content_plan")`.
        if isinstance(result, dict):
            return result
        if isinstance(result, list):
            return {"social_handles": {}, "content_plan": result}
        return {}
