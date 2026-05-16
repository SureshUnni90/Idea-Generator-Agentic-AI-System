"""
Domain availability lookup.
Uses GoDaddy API when credentials are set; falls back to length-based heuristic.
"""
import asyncio
import logging

logger = logging.getLogger(__name__)


async def check_domain_availability(domain: str) -> bool:
    """Returns True if domain is available, False if taken."""
    from config.settings import settings

    if settings.godaddy_api_key and settings.godaddy_api_secret:
        return await _godaddy_check(domain)

    return await _heuristic_check(domain)


async def _godaddy_check(domain: str) -> bool:
    import httpx
    from config.settings import settings
    url     = f"https://api.godaddy.com/v1/domains/available?domain={domain}"
    headers = {
        "Authorization": f"sso-key {settings.godaddy_api_key}:{settings.godaddy_api_secret}",
    }
    try:
        async with httpx.AsyncClient(timeout=8) as client:
            r    = await client.get(url, headers=headers)
            data = r.json()
            return bool(data.get("available", False))
    except Exception as e:
        logger.warning(f"GoDaddy check failed for {domain}: {e}")
        return await _heuristic_check(domain)


async def _heuristic_check(domain: str) -> bool:
    """
    Simple heuristic when no API key is set.
    .ai and .io with longer names are more likely available.
    Short .com names (< 7 chars) are almost certainly taken.
    """
    await asyncio.sleep(0.05)
    name = domain.split(".")[0]
    tld  = domain.rsplit(".", 1)[-1]
    if tld in ("ai", "io") and len(name) >= 5:
        return True
    if tld == "com" and len(name) <= 6:
        return False
    return len(name) >= 7
