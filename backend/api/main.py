"""
FastAPI wrapper around backend/orchestration/graph.py for the demo UI (frontend/).
Owner: Lakshit

Kept deliberately minimal/isolated in its own backend/api/ folder — this doesn't touch
CMO/CTO/CFO agent internals, it just invokes the existing compiled graph.
"""
import json
from typing import Any, Dict, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from backend.orchestration.graph import build_graph
from backend.utils.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(title="AutoStartup Simulator API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Built once and reused — build_graph() just wires nodes/edges, it's cheap, but no need
# to redo it per request.
_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


# Friendly labels for each graph.py node, shown in the frontend's live log panel.
NODE_LABELS: Dict[str, str] = {
    "parse_idea": "CEO-agent: idea parsed",
    "cmo": "CMO-agent: market sizing + competitor scan complete",
    "cto": "CTO-agent: MVP spec + landing page generated",
    "cfo": "CFO-agent: financial projection complete",
    "synthesize": "CEO-agent: pitch narrative synthesized",
    "select_questions": "Investor-agent: questions selected",
    "answer_questions": "CEO-agent: investor Q&A complete",
    "score_pitch": "Investor-agent: pitch scored",
}


class RunRequest(BaseModel):
    idea: str
    category: Optional[str] = None


def _sse(payload: Dict[str, Any]) -> str:
    return f"data: {json.dumps(payload, default=str)}\n\n"


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/run")
def run_pipeline(payload: RunRequest) -> dict:
    """Non-streaming variant — runs the full pipeline and returns the final state.
    Useful for programmatic/non-UI callers; the demo UI uses /run/stream instead."""
    idea = payload.idea.strip()
    if not idea:
        return {"error": "idea is required"}
    graph = get_graph()
    return graph.invoke({"idea": idea})


@app.get("/run/stream")
def run_pipeline_stream(idea: str, category: str = ""):
    """Server-Sent Events endpoint streaming real per-node progress as the LangGraph
    pipeline actually executes (graph.stream(..., stream_mode="updates")), not a
    simulated/fake timer. category is accepted for future per-agent wiring — the agents
    currently auto-classify via classify_idea(idea) internally (see backend/agents/*),
    so it isn't threaded into the graph yet."""
    idea = idea.strip()

    def event_stream():
        if not idea:
            yield _sse({"type": "error", "message": "idea is required"})
            return

        graph = get_graph()
        yield _sse({"type": "start", "message": "Pipeline started"})
        try:
            for update in graph.stream({"idea": idea}, stream_mode="updates"):
                for node_name, delta in update.items():
                    yield _sse(
                        {
                            "type": "node_complete",
                            "node": node_name,
                            "label": NODE_LABELS.get(node_name, node_name),
                            "data": dict(delta),
                        }
                    )
        except Exception as e:
            logger.error(f"Pipeline stream failed: {e}")
            yield _sse({"type": "error", "message": str(e)})
            return
        yield _sse({"type": "done"})

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
