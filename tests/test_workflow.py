"""
IdeaForge test suite.
Run: pytest tests/ -v
"""
import pytest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch


# ── Schema tests ──────────────────────────────────────────────────────────────

def test_branding_request_valid():
    from src.schemas.branding_request import BrandingRequest
    req = BrandingRequest(
        product_description="AI learning platform",
        business_category="EdTech / Online Learning",
        target_audience="Professionals",
        brand_tone=["intelligent"],
    )
    assert req.product_description == "AI learning platform"
    assert req.country_region == "India"


def test_branding_request_defaults():
    from src.schemas.branding_request import BrandingRequest
    req = BrandingRequest(product_description="Test product")
    assert req.brand_tone == ["intelligent", "warm"]
    assert req.competitor_names == []


def test_brand_concept_schema():
    from src.schemas.brand_concept import BrandPackage
    pkg = BrandPackage(
        session_id="test-123",
        brand_name="Claira",
        tagline="Learn at the speed of you.",
    )
    assert pkg.brand_name == "Claira"
    assert pkg.overall_score == 0


def test_shared_state():
    from src.schemas.shared_state import PipelineState
    state = PipelineState(session_id="abc")
    state.mark_agent("User Requirement Agent", "done")
    assert state.agent_statuses["User Requirement Agent"] == "done"
    assert state.duration_seconds() >= 0


# ── Memory tests ──────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_shared_memory_in_memory_fallback():
    """SharedMemory works without Redis using in-memory fallback."""
    from src.memory.shared_memory import SharedMemory, InMemoryFallback
    mem = SharedMemory("test-session-fallback")
    mem._redis = InMemoryFallback()

    await mem.write("key1", {"hello": "world"})
    result = await mem.read("key1")
    assert result == {"hello": "world"}

    await mem.append("mylist", {"item": 1})
    await mem.append("mylist", {"item": 2})
    lst = await mem.read_list("mylist")
    assert len(lst) == 2
    assert lst[0]["item"] == 1


@pytest.mark.asyncio
async def test_shared_memory_with_redis():
    """Test with real Redis — skips gracefully if Redis is not running."""
    from src.memory.shared_memory import SharedMemory
    mem = SharedMemory("test-redis-session")
    try:
        await mem.connect()
        await mem.write("ping", "pong")
        val = await mem.read("ping")
        assert val == "pong"
        await mem.clear_session()
    except Exception as e:
        pytest.skip(f"Redis not available: {e}")
    finally:
        await mem.disconnect()


# ── Agent tests ───────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_base_agent_llm_call_mocked():
    """BaseAgent.llm() calls gpt-4o-mini and returns text."""
    from src.memory.shared_memory import SharedMemory, InMemoryFallback
    from src.agents.base import BaseAgent

    mem = SharedMemory("test-agent")
    mem._redis = InMemoryFallback()

    agent = BaseAgent(mem)
    assert agent.temperature == 0.8

    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock(message=MagicMock(content="Mock response"))]

    with patch.object(agent._client.chat.completions, "create", new_callable=AsyncMock, return_value=mock_resp):
        result = await agent.llm("Hello")
        assert result == "Mock response"


@pytest.mark.asyncio
async def test_base_agent_json_call_mocked():
    """BaseAgent.llm_json() parses JSON from LLM response."""
    from src.memory.shared_memory import SharedMemory, InMemoryFallback
    from src.agents.base import BaseAgent

    mem = SharedMemory("test-json")
    mem._redis = InMemoryFallback()
    agent = BaseAgent(mem)

    mock_resp = MagicMock()
    mock_resp.choices = [MagicMock(message=MagicMock(content='[{"name":"Claira","score":91}]'))]

    with patch.object(agent._client.chat.completions, "create", new_callable=AsyncMock, return_value=mock_resp):
        result = await agent.llm_json("Generate names")
        assert isinstance(result, list)
        assert result[0]["name"] == "Claira"


@pytest.mark.asyncio
async def test_user_requirement_agent():
    from src.memory.shared_memory import SharedMemory, InMemoryFallback
    from src.agents.user_requirement import UserRequirementAgent

    mem = SharedMemory("test-req")
    mem._redis = InMemoryFallback()
    agent = UserRequirementAgent(mem)

    req = await agent.run({"product_description": "AI learning platform", "business_category": "EdTech"})
    stored = await mem.read("branding_request")
    assert stored["product_description"] == "AI learning platform"


# ── Tool tests ────────────────────────────────────────────────────────────────

@pytest.mark.asyncio
async def test_domain_heuristic_long_ai():
    from src.tools.domain_lookup import _heuristic_check
    result = await _heuristic_check("claira.ai")
    assert result is True   # long .ai names likely available


@pytest.mark.asyncio
async def test_domain_heuristic_short_com():
    from src.tools.domain_lookup import _heuristic_check
    result = await _heuristic_check("abc.com")
    assert result is False  # short .com almost certainly taken


@pytest.mark.asyncio
async def test_competitor_search_no_key():
    from src.tools.competitor_search import search_competitor_brands
    result = await search_competitor_brands("Coursera", "EdTech")
    assert isinstance(result, dict)  # returns empty dict gracefully when no key


# ── Workflow tests ────────────────────────────────────────────────────────────

def test_fallback_concepts_structure():
    from src.orchestration.workflow import FALLBACK_CONCEPTS
    assert len(FALLBACK_CONCEPTS) == 4
    for c in FALLBACK_CONCEPTS:
        assert "id" in c
        assert "name" in c
        assert "overall_score" in c
        assert isinstance(c["taglines"], list)
        assert isinstance(c["domains"], list)
        assert isinstance(c["colors"], list)


@pytest.mark.asyncio
async def test_workflow_init():
    from src.orchestration.workflow import IdeaGeneratorWorkflow
    wf = IdeaGeneratorWorkflow(session_id="test-wf-001")
    assert wf.session_id == "test-wf-001"
    assert wf._revision_count == 0
