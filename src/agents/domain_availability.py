"""Agent 6 — Domain Availability Agent: checks domains for name candidates (parallel)."""
import asyncio
from src.agents.base import BaseAgent
from src.tools.domain_lookup import check_domain_availability


class DomainAvailabilityAgent(BaseAgent):
    AGENT_NAME = "Domain Availability Agent"
    TLDS       = [".ai", ".io", ".com", ".co"]

    async def run(self, ctx: dict = None) -> dict:
        self.log("Checking domain availability")
        candidates = await self.memory.read("name_candidates") or []
        names = [c["name"].lower().replace(" ", "") for c in candidates[:8]]

        sem = asyncio.Semaphore(5)

        async def check(name: str, tld: str) -> dict:
            async with sem:
                available = await check_domain_availability(f"{name}{tld}")
                return {"domain": f"{name}{tld}", "available": available}

        tasks = [check(name, tld) for name in names for tld in self.TLDS]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        domain_map: dict = {}
        for r in results:
            if isinstance(r, dict):
                name = r["domain"].split(".")[0]
                domain_map.setdefault(name, []).append(r)

        await self.memory.write("domain_results", domain_map)
        self.log(f"Checked domains for {len(domain_map)} names")
        return domain_map
