"""
Competitor brand search via Tavily.
Returns empty dict gracefully when TAVILY_API_KEY is not set.
"""
import logging

logger = logging.getLogger(__name__)


async def search_competitor_brands(competitor: str, category: str) -> dict:
    from config.settings import settings
    if not settings.tavily_api_key:
        return {}
    try:
        from tavily import TavilyClient
        client  = TavilyClient(api_key=settings.tavily_api_key)
        results = client.search(
            query=f"{competitor} brand positioning {category}",
            max_results=3,
        )
        return {"name": competitor, "results": results.get("results", [])}
    except Exception as e:
        logger.warning(f"Tavily search failed for {competitor}: {e}")
        return {}
