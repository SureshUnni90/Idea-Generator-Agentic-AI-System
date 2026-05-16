"""Agent 10 — Human Approval Agent: manages the HITL review loop."""
from src.agents.base import BaseAgent


class HumanApprovalAgent(BaseAgent):
    AGENT_NAME = "Human Approval Agent"

    async def present(self, concepts: list) -> dict:
        """Store concepts and signal that the pipeline is awaiting human review."""
        await self.memory.write("presented_concepts", concepts)
        await self.memory.write("awaiting_approval", True)
        self.log(f"Presenting {len(concepts)} concepts for human review")
        return {
            "status":   "awaiting_approval",
            "concepts": concepts,
            "message":  "Review the brand concepts and approve, or request a revision.",
        }

    async def receive_approval(self, approved_ids: list, revision_note: str = None) -> dict:
        """Called when the human submits their decision via API or Streamlit UI."""
        await self.memory.write("awaiting_approval", False)

        if revision_note:
            await self.memory.write("revision_note", revision_note)
            self.log(f"Revision requested: {revision_note}")
            return {"action": "revise", "revision_note": revision_note}

        if approved_ids:
            concepts = await self.memory.read("presented_concepts") or []
            approved = [c for c in concepts if c.get("id") in approved_ids]
            await self.memory.write("approved_concepts", approved)
            self.log(f"Approved: {[c['name'] for c in approved]}")
            return {"action": "approved", "approved_concepts": approved}

        return {"action": "rejected", "approved_concepts": []}
