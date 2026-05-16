"""
AutoGen GroupChat manager — orchestrates agents in a round-robin conversation.
This is the AutoGen-native alternative to the direct workflow.py orchestration.
Use this if you want full AutoGen GroupChat behaviour (agent-to-agent messaging).
"""
import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

try:
    from autogen_agentchat.agents import AssistantAgent
    from autogen_agentchat.teams import RoundRobinGroupChat
    from autogen_core import CancellationToken
    AUTOGEN_AVAILABLE = True
except ImportError:
    AUTOGEN_AVAILABLE = False
    logger.info("autogen-agentchat not installed — GroupChat disabled. "
                "The workflow.py orchestrator is used instead (recommended).")

from config.settings import settings


def build_autogen_agent(name: str, system_prompt: str) -> Optional[object]:
    """Create an AutoGen AssistantAgent using gpt-4o-mini."""
    if not AUTOGEN_AVAILABLE:
        return None

    llm_config = {
        "config_list": [{
            "model":   settings.llm_model,       # gpt-4o-mini
            "api_key": settings.openai_api_key,
            "temperature": settings.llm_temperature_creative,
        }],
        "timeout": 120,
        "cache_seed": None,
    }
    return AssistantAgent(
        name=name,
        system_message=system_prompt,
        llm_config=llm_config,
    )


class IdeaForgeGroupChat:
    """
    AutoGen GroupChat orchestrator.
    Wraps the 11 IdeaForge agents in a RoundRobinGroupChat for multi-agent messaging.

    NOTE: For production use, workflow.py (direct async orchestration) is faster
    and gives more control. Use this class for AutoGen-native multi-agent experiments.
    """

    AGENT_PROMPTS = {
        "UserRequirementAgent":      "You validate and normalise brand brief inputs.",
        "ProductUnderstandingAgent": "You extract the brand opportunity and archetype from product briefs.",
        "NamingCreativityAgent":     "You generate creative brand name candidates.",
        "BrandingStrategyAgent":     "You define brand personality, visual direction, and brand stories.",
        "CompetitorResearchAgent":   "You audit competitor brands and identify differentiation whitespace.",
        "DomainAvailabilityAgent":   "You check domain availability for brand name candidates.",
        "TaglineGeneratorAgent":     "You write memorable brand taglines.",
        "TrendAnalysisAgent":        "You assess cultural relevance and trend alignment of brand names.",
        "QualityEvaluationAgent":    "You score and rank brand concepts using a multi-dimensional rubric.",
        "HumanApprovalAgent":        "You present ranked concepts and collect human approval decisions.",
        "FinalPresentationAgent":    "You assemble the complete brand package for delivery.",
    }

    def __init__(self):
        self.agents = {}
        self.group_chat = None

        if not AUTOGEN_AVAILABLE:
            logger.warning("AutoGen not installed — IdeaForgeGroupChat is unavailable. "
                           "Use IdeaGeneratorWorkflow from orchestration/workflow.py instead.")
            return

        self.agents = {
            name: build_autogen_agent(name, prompt)
            for name, prompt in self.AGENT_PROMPTS.items()
        }
        self.group_chat = RoundRobinGroupChat(
            participants=list(self.agents.values()),
            max_turns=len(self.agents) * 2,
        )
        logger.info("IdeaForgeGroupChat initialised with AutoGen RoundRobinGroupChat")

    async def run(self, initial_message: str) -> str:
        """Run the group chat with an initial brand brief message."""
        if not self.group_chat:
            return "AutoGen not available — use IdeaGeneratorWorkflow instead."

        token  = CancellationToken()
        result = await self.group_chat.run(
            task=initial_message,
            cancellation_token=token,
        )
        return str(result)
