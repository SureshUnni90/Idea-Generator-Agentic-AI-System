"""Agent 1 — User Requirement Agent: validates and stores input."""
from src.agents.base import BaseAgent
from src.schemas.branding_request import BrandingRequest


class UserRequirementAgent(BaseAgent):
    AGENT_NAME    = "User Requirement Agent"
    SYSTEM_PROMPT = "You are an input validation specialist for a branding AI pipeline."

    async def run(self, raw_input: dict) -> BrandingRequest:
        self.log("Validating and storing branding request")
        request = BrandingRequest(**raw_input)
        await self.memory.write("branding_request", request.model_dump())
        self.log(f"Stored: '{request.product_description[:80]}'")
        return request
