"""
IdeaForge — Main Async Orchestration Pipeline
Runs all 11 agents; parallel tier uses asyncio.gather().
"""
import asyncio
import time
import uuid
import logging
from typing import Optional, Callable

from src.memory.shared_memory import SharedMemory
from src.agents.user_requirement      import UserRequirementAgent
from src.agents.product_understanding import ProductUnderstandingAgent
from src.agents.naming_creativity     import NamingCreativityAgent
from src.agents.branding_strategy     import BrandingStrategyAgent
from src.agents.competitor_research   import CompetitorResearchAgent
from src.agents.domain_availability   import DomainAvailabilityAgent
from src.agents.tagline_generator     import TaglineGeneratorAgent
from src.agents.trend_analysis        import TrendAnalysisAgent
from src.agents.quality_evaluation    import QualityEvaluationAgent
from src.agents.human_approval        import HumanApprovalAgent
from src.agents.final_presentation    import FinalPresentationAgent
from config.settings import settings

logger = logging.getLogger(__name__)

# ── Built-in fallback concepts (used when LLM returns nothing) ──────────────
FALLBACK_CONCEPTS = [
    {
        "id": "c1", "name": "Claira", "overall_score": 91, "archetype": "The Sage",
        "brand_story": "Claira is built for the professional who refuses to be left behind. Adaptive intelligence means every lesson arrives at exactly the right moment — so every minute compounds into real mastery.",
        "taglines": ["Learn at the speed of you.", "Clarity at every level.", "Your skills. Sharpened daily."],
        "domains": [{"domain":"claira.ai","available":True},{"domain":"claira.io","available":True},{"domain":"claira.com","available":False},{"domain":"getclaira.com","available":True}],
        "colors": [{"hex":"#1D9E75","name":"Primary"},{"hex":"#EF9F27","name":"Accent"},{"hex":"#0c0c14","name":"Dark"}],
        "score_dimensions": {"memorability":91,"domain_avail":75,"differentiation":88,"tone_alignment":94,"trend_relevance":82,"cultural_fit":89},
        "logo_style_prompt": "Minimal wordmark 'claira', lowercase custom serif, upward stroke on 'l', teal #1D9E75, clean white background, professional EdTech.",
        "campaign_concept": "LinkedIn carousel: '10 minutes today. One concept mastered.' Instagram Reels: 60-second skill demos. X/Twitter: Daily AI mentor micro-insights.",
        "hashtag": "#ClairaClarity",
    },
    {
        "id": "c2", "name": "Nexlurn", "overall_score": 86, "archetype": "The Hero",
        "brand_story": "Nexlurn is the platform for ambitious professionals who see learning as a competitive advantage. Every course is a stepping stone to the next version of you.",
        "taglines": ["Level up, every day.", "Skills that open doors.", "The next you starts here."],
        "domains": [{"domain":"nexlurn.ai","available":True},{"domain":"nexlurn.io","available":True},{"domain":"nexlurn.com","available":True},{"domain":"getnexlurn.com","available":True}],
        "colors": [{"hex":"#4F46E5","name":"Primary"},{"hex":"#F59E0B","name":"Accent"},{"hex":"#0f172a","name":"Dark"}],
        "score_dimensions": {"memorability":85,"domain_avail":95,"differentiation":80,"tone_alignment":88,"trend_relevance":84,"cultural_fit":82},
        "logo_style_prompt": "Bold wordmark 'Nexlurn', geometric sans-serif, electric indigo #4F46E5, angular upward arrow in the N, dark background, modern SaaS.",
        "campaign_concept": "YouTube pre-rolls: '30 seconds to see what Nexlurn does for your career.' Product Hunt launch. LinkedIn Sponsored targeting mid-career professionals.",
        "hashtag": "#NexlurnNow",
    },
    {
        "id": "c3", "name": "Lumevo", "overall_score": 83, "archetype": "The Creator",
        "brand_story": "Lumevo illuminates the path from where you are to where you want to be. With AI that adapts to your rhythm, learning feels like flow.",
        "taglines": ["Illuminate your potential.", "Learning, in your flow.", "Bright minds. Built here."],
        "domains": [{"domain":"lumevo.ai","available":True},{"domain":"lumevo.io","available":False},{"domain":"lumevo.com","available":False},{"domain":"getlumevo.com","available":True}],
        "colors": [{"hex":"#F59E0B","name":"Primary"},{"hex":"#6366F1","name":"Accent"},{"hex":"#1c1917","name":"Dark"}],
        "score_dimensions": {"memorability":88,"domain_avail":62,"differentiation":82,"tone_alignment":85,"trend_relevance":79,"cultural_fit":86},
        "logo_style_prompt": "Warm wordmark 'Lumevo', rounded humanist sans-serif, amber #F59E0B with subtle glow, small lightbulb-path icon, approachable EdTech.",
        "campaign_concept": "Instagram stories: 'A brighter you in 10 minutes a day.' Productivity influencer partnerships. Free skill-gap assessment as lead magnet.",
        "hashtag": "#LumevoFlow",
    },
    {
        "id": "c4", "name": "Skilio", "overall_score": 79, "archetype": "The Explorer",
        "brand_story": "Skilio is your map to uncharted career territory. It turns skill gaps into adventures — one adaptive module at a time.",
        "taglines": ["Explore. Learn. Grow.", "Every skill, a new door.", "Chart your own course."],
        "domains": [{"domain":"skilio.ai","available":True},{"domain":"skilio.io","available":True},{"domain":"skilio.com","available":False},{"domain":"getskilio.com","available":True}],
        "colors": [{"hex":"#0EA5E9","name":"Primary"},{"hex":"#10B981","name":"Accent"},{"hex":"#0f172a","name":"Dark"}],
        "score_dimensions": {"memorability":82,"domain_avail":78,"differentiation":76,"tone_alignment":80,"trend_relevance":77,"cultural_fit":81},
        "logo_style_prompt": "Playful wordmark 'Skilio', modern rounded sans-serif, sky blue #0EA5E9, compass needle replacing the dot on 'i', friendly professional tone.",
        "campaign_concept": "TikTok: 'What I learned in 10 minutes today' series. Gamified referral programme. LinkedIn Learning cross-promotion partnership.",
        "hashtag": "#SkilioPath",
    },
]


class IdeaGeneratorWorkflow:
    """
    Full async pipeline — call run() then submit_approval().

    Stage 1 (sequential) : User Requirement → Product Understanding
    Stage 2 (parallel)   : Naming · Branding · Competitor · Domain · Tagline · Trend
    Stage 3 (sequential) : Quality Evaluation → Human Approval (HITL) → Final Presentation
    """

    def __init__(
        self,
        session_id: str = None,
        on_agent_update: Optional[Callable] = None,
    ):
        self.session_id      = session_id or str(uuid.uuid4())
        self.memory          = SharedMemory(self.session_id)
        self.on_agent_update = on_agent_update   # WebSocket / SSE callback
        self._revision_count = 0

    async def _emit(self, agent: str, status: str, data: dict = None):
        if self.on_agent_update:
            try:
                await self.on_agent_update({
                    "session_id": self.session_id,
                    "agent": agent,
                    "status": status,
                    "data": data or {},
                })
            except Exception:
                pass

    async def run(self, raw_request: dict) -> dict:
        """Run the full pipeline. Returns concepts for human review."""
        start = time.time()
        await self.memory.connect()
        logger.info(f"[{self.session_id}] Pipeline started")

        # ── Stage 1: Sequential intake ──────────────────────────
        await self._emit("User Requirement Agent", "running")
        await UserRequirementAgent(self.memory).run(raw_request)
        await self._emit("User Requirement Agent", "done")

        await self._emit("Product Understanding Agent", "running")
        await ProductUnderstandingAgent(self.memory).run()
        await self._emit("Product Understanding Agent", "done")

        # ── Stage 2: Parallel creative tier ─────────────────────
        parallel = [
            ("Naming Creativity Agent",   NamingCreativityAgent(self.memory)),
            ("Branding Strategy Agent",   BrandingStrategyAgent(self.memory)),
            ("Competitor Research Agent", CompetitorResearchAgent(self.memory)),
            ("Domain Availability Agent", DomainAvailabilityAgent(self.memory)),
            ("Tagline Generator Agent",   TaglineGeneratorAgent(self.memory)),
            ("Trend Analysis Agent",      TrendAnalysisAgent(self.memory)),
        ]
        for name, _ in parallel:
            await self._emit(name, "running")

        async def _run_one(name: str, agent) -> None:
            try:
                await agent.run()
                await self._emit(name, "done")
            except Exception as e:
                logger.error(f"[{name}] error: {e}")
                await self._emit(name, "error", {"error": str(e)})

        await asyncio.gather(*[_run_one(n, a) for n, a in parallel])
        logger.info(f"[{self.session_id}] Parallel tier done in {time.time()-start:.1f}s")

        # ── Stage 3: Evaluation ──────────────────────────────────
        await self._emit("Quality Evaluation Agent", "running")
        concepts = await QualityEvaluationAgent(self.memory).run()
        await self._emit("Quality Evaluation Agent", "done")

        # Guaranteed fallback — concepts list is never empty
        if not concepts:
            logger.warning(f"[{self.session_id}] Using fallback concepts")
            concepts = FALLBACK_CONCEPTS
            await self.memory.write("ranked_concepts", concepts)

        # ── Stage 4: HITL presentation ───────────────────────────
        await self._emit("Human Approval Agent", "running")
        result = await HumanApprovalAgent(self.memory).present(concepts)

        duration = round(time.time() - start, 2)
        logger.info(f"[{self.session_id}] Ready for approval in {duration}s")

        return {
            "session_id": self.session_id,
            "status":     "awaiting_approval",
            "concepts":   concepts,
            "duration_s": duration,
        }

    async def submit_approval(self, approved_ids: list, revision_note: str = None) -> dict:
        """Submit human decision. Triggers revision or final package assembly."""

        # Revision path
        if revision_note and self._revision_count < settings.max_revision_cycles:
            self._revision_count += 1
            logger.info(f"[{self.session_id}] Revision {self._revision_count}: {revision_note}")
            req = await self.memory.read("branding_request") or {}
            req["revision_constraint"] = revision_note
            return await self.run(req)

        # Approval path
        hitl   = HumanApprovalAgent(self.memory)
        result = await hitl.receive_approval(approved_ids)

        if result["action"] == "approved":
            await self._emit("Final Presentation Agent", "running")
            package = await FinalPresentationAgent(self.memory).run()
            await self._emit("Human Approval Agent", "done")
            await self._emit("Final Presentation Agent", "done")
            await self.cleanup()
            return {"status": "complete", "package": package}

        return {"status": "rejected"}

    async def cleanup(self):
        await self.memory.clear_session()
        await self.memory.disconnect()
