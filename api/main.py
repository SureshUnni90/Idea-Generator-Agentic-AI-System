"""
IdeaForge FastAPI Backend
Endpoints: GET /, GET /health, POST /generate, POST /approve,
           GET /status/{session_id}, WS /ws/{session_id}
"""
import asyncio
import logging
import uuid
from typing import Optional, List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from src.orchestration.workflow import IdeaGeneratorWorkflow

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="IdeaForge API",
    description="11-agent async branding AI system — powered by OpenAI gpt-4o-mini",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Session store (use Redis-backed dict in production at scale)
_sessions:    dict[str, IdeaGeneratorWorkflow] = {}
_ws_clients:  dict[str, WebSocket]             = {}


# ── Pydantic models ─────────────────────────────────────────────────────

class GenerateRequest(BaseModel):
    product_description:    str
    business_category:      str         = "EdTech / Online Learning"
    target_audience:        str         = "Working professionals"
    industry:               str         = "Technology"
    brand_tone:             List[str]   = ["intelligent", "warm"]
    key_features:           List[str]   = []
    competitor_names:       List[str]   = []
    desired_emotions:       List[str]   = ["confidence", "progress"]
    country_region:         str         = "India"
    preferred_naming_style: Optional[str] = None

class ApproveRequest(BaseModel):
    session_id:    str
    approved_ids:  List[str]
    revision_note: Optional[str] = None


# ── Routes ──────────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "service":     "IdeaForge API",
        "version":     "1.0.0",
        "model":       "gpt-4o-mini",
        "agents":      11,
        "status":      "running",
        "docs":        "/docs",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/generate")
async def generate(request: GenerateRequest):
    """
    Start the 11-agent pipeline.
    Returns session_id + ranked brand concepts awaiting human approval.
    """
    session_id = str(uuid.uuid4())

    async def on_update(event: dict):
        ws = _ws_clients.get(session_id)
        if ws:
            try:
                await ws.send_json(event)
            except Exception:
                pass

    workflow = IdeaGeneratorWorkflow(session_id=session_id, on_agent_update=on_update)
    _sessions[session_id] = workflow

    try:
        result = await workflow.run(request.model_dump())
        return result
    except Exception as e:
        logger.error(f"Pipeline error [{session_id}]: {e}")
        _sessions.pop(session_id, None)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/approve")
async def approve(request: ApproveRequest):
    """
    Submit human approval decision.
    - approved_ids: list of concept id strings to approve
    - revision_note: if provided, triggers a revision cycle (max 3)
    """
    workflow = _sessions.get(request.session_id)
    if not workflow:
        raise HTTPException(status_code=404, detail=f"Session '{request.session_id}' not found")

    try:
        result = await workflow.submit_approval(
            approved_ids=request.approved_ids,
            revision_note=request.revision_note,
        )
        if result.get("status") == "complete":
            _sessions.pop(request.session_id, None)
        return result
    except Exception as e:
        logger.error(f"Approval error [{request.session_id}]: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/status/{session_id}")
async def get_status(session_id: str):
    """Poll pipeline status for a session."""
    workflow = _sessions.get(session_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Session not found")

    mem      = workflow.memory
    concepts = await mem.read("ranked_concepts")
    pkg      = await mem.read("final_package")
    awaiting = await mem.read("awaiting_approval")

    return {
        "session_id":        session_id,
        "awaiting_approval": bool(awaiting),
        "concepts_ready":    bool(concepts),
        "package_ready":     bool(pkg),
        "revision_count":    workflow._revision_count,
    }


@app.websocket("/ws/{session_id}")
async def ws_endpoint(websocket: WebSocket, session_id: str):
    """
    WebSocket for real-time agent status updates.
    Connect BEFORE calling POST /generate to receive live events.
    """
    await websocket.accept()
    _ws_clients[session_id] = websocket
    logger.info(f"WebSocket connected: {session_id}")
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {session_id}")
        _ws_clients.pop(session_id, None)
