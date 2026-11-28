"""FastAPI + MCP-over-HTTP server for The Shri Ram Universal School, Hyderabad A2UI 1.0 Concierge."""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from datetime import datetime
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent import ENQUIRIES, get_active_llm_info, get_macro_metadata, handle_turn
from graph_data import get_knowledge_graph_payload
from tsus_data import (
    IMAGES_DIR,
    IS_VERCEL,
    IST,
    TINYFISH_FETCH_URL,
    TINYFISH_SEARCH_URL,
    is_tinyfish_configured,
    kb,
    next_5am_ist,
)

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("tsus.server")

CLIENT_DIST = Path(__file__).resolve().parent.parent / "client" / "dist"


async def _daily_5am_ist_sync_loop() -> None:
    while True:
        now_ist = datetime.now(IST)
        target = next_5am_ist(now_ist)
        wait_seconds = max(10.0, (target - now_ist).total_seconds())
        try:
            await asyncio.sleep(wait_seconds)
            await kb.ensure_fresh(force=True)
        except asyncio.CancelledError:
            break
        except Exception as exc:
            logger.warning("Scheduled sync error: %s", exc)
            await asyncio.sleep(60)


@asynccontextmanager
async def lifespan(_app: FastAPI):
    kb.load_snapshot_if_present()
    await kb.ensure_master_data_ready()
    if IS_VERCEL:
        yield
        return
    sync_task = asyncio.create_task(_daily_5am_ist_sync_loop())
    try:
        yield
    finally:
        sync_task.cancel()
        try:
            await sync_task
        except asyncio.CancelledError:
            pass


app = FastAPI(
    title="The Shri Ram Universal School, Hyderabad — A2UI 1.0 AI Concierge",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str | None = None
    action: dict[str, Any] | None = None


class McpRequest(BaseModel):
    jsonrpc: str = "2.0"
    id: int | str | None = 1
    method: str
    params: dict[str, Any] | None = None


MCP_TOOLS = [
    {
        "name": "search_tsus_faqs",
        "description": "Search official FAQs from tsushyderabad.com (Admissions, Academics, Timings, Uniforms, Safety, AC Transport).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "Optional topic: Admissions, Academics, Campus & Timings, Safety & Transport"},
            },
        },
    },
    {
        "name": "get_tsus_academics",
        "description": "Return A2UI v1.0 AcademicsStagesGrid or StageDetailCard for PK to Grade XII (CBSE + The Shri Way).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "stage": {"type": "string", "description": "Optional: elementary, primary, middle, secondary, senior_secondary"},
            },
        },
    },
    {
        "name": "get_shri_differentiators",
        "description": "Return Shri Differentiators (Wonder Time, R&R, Writer's Workshop, ECP, SAP) & Signature Programmes (Shri Sparsh, Paryavaran, Dayitv).",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_tsus_leadership",
        "description": "Return interactive TSUS Hyderabad Leadership Org Chart with verified portraits and bios.",
        "inputSchema": {"type": "object", "properties": {"focus": {"type": "string"}}},
    },
    {
        "name": "book_school_tour",
        "description": "Open interactive in-chat Book a School Tour / Admissions 2027-28 Enquiry form.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "grade": {"type": "string"},
                "message": {"type": "string"},
            },
        },
    },
    {
        "name": "get_tsus_contacts",
        "description": "Return TSUS Hyderabad phone (+91 9014039119), email, Financial District address, timings & documents checklist.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_knowledge_graph",
        "description": "Return interactive TSUS Hyderabad Knowledge Graph showing Department-wise & Org Structure links.",
        "inputSchema": {"type": "object", "properties": {"focus": {"type": "string"}}},
    },
]


@app.get("/api/health")
async def health():
    return {
        "ok": True,
        "protocol": "a2ui/1.0",
        "school": kb.contacts["school_name"],
        "llm": get_active_llm_info(),
        "tinyfish": {"enabled": is_tinyfish_configured(), "search_api": TINYFISH_SEARCH_URL, "fetch_api": TINYFISH_FETCH_URL},
        "sync": kb.stats(),
    }


@app.get("/api/status")
async def status():
    await kb.ensure_fresh()
    return {
        "ok": True,
        "protocol": "a2ui/1.0",
        "catalog_id": "https://a2ui.org/specification/v1_0/catalogs/basic/catalog.json",
        "school": kb.contacts["school_name"],
        "llm": get_active_llm_info(),
        "sync": kb.stats(),
        "contacts": kb.contacts,
        "macros": get_macro_metadata(),
        "mcp_tools": MCP_TOOLS,
        "enquiries_count": len(ENQUIRIES),
    }


@app.api_route("/api/sync", methods=["GET", "POST"])
async def sync_website():
    return {"ok": True, "sync": await kb.ensure_fresh(force=True)}


@app.get("/api/knowledge-repo")
async def knowledge_repo_summary():
    return {
        "ok": True,
        "school": kb.contacts["school_name"],
        "website": kb.contacts["website"],
        "stats": kb.stats(),
        "stages": [s["name"] for s in kb.stages],
        "streams": [s["name"] for s in kb.streams],
        "leadership_count": len(kb.leadership),
        "faqs_count": len(kb.faqs),
    }


@app.get("/api/knowledge-graph")
async def knowledge_graph_api(focus: str = "all"):
    """Expose Department & Org Structure Knowledge Graph JSON."""
    return {"ok": True, **get_knowledge_graph_payload(focus_group=focus)}


@app.get("/api/enquiries")
async def list_enquiries():
    return {"enquiries": ENQUIRIES}


@app.post("/api/chat")
async def chat(
    req: ChatRequest,
    x_gemini_api_key: str | None = Header(default=None),
    x_tinyfish_api_key: str | None = Header(default=None),
    x_groq_api_key: str | None = Header(default=None),
):
    action_payload = req.action
    if action_payload and "action" in action_payload and isinstance(action_payload["action"], dict):
        action_payload = action_payload["action"]

    return await handle_turn(
        user_text=req.message,
        action=action_payload,
        gemini_api_key=x_gemini_api_key,
        tinyfish_api_key=x_tinyfish_api_key,
        groq_api_key=x_groq_api_key,
    )


@app.get("/mcp/tools")
async def list_mcp_tools():
    return {"protocol": "mcp+a2ui/1.0", "tools": MCP_TOOLS}


@app.post("/mcp")
async def mcp_jsonrpc(req: McpRequest):
    await kb.ensure_fresh()
    if req.method == "tools/list":
        return {"jsonrpc": "2.0", "id": req.id, "result": {"tools": MCP_TOOLS}}

    if req.method == "tools/call":
        params = req.params or {}
        tool_name = params.get("name", "")
        args = params.get("arguments") or {}

        if tool_name == "search_tsus_faqs":
            res = await handle_turn(action={"name": "show_faqs", "context": {"topic": args.get("topic", "")}})
        elif tool_name == "get_tsus_academics":
            if args.get("stage"):
                res = await handle_turn(action={"name": "select_stage", "context": {"stage": args["stage"]}})
            else:
                res = await handle_turn(action={"name": "show_academics", "context": {}})
        elif tool_name == "get_shri_differentiators":
            res = await handle_turn(action={"name": "show_differentiators", "context": {}})
        elif tool_name == "get_tsus_leadership":
            res = await handle_turn(action={"name": "show_leadership", "context": {"focus": args.get("focus", "all")}})
        elif tool_name == "book_school_tour":
            res = await handle_turn(action={"name": "start_enquiry", "context": {"grade": args.get("grade", ""), "message": args.get("message", "")}})
        elif tool_name == "get_tsus_contacts":
            res = await handle_turn(action={"name": "show_contacts", "context": {}})
        elif tool_name == "get_knowledge_graph":
            res = await handle_turn(action={"name": "show_graph", "context": {"focus": args.get("focus", "all")}})
        else:
            return {"jsonrpc": "2.0", "id": req.id, "error": {"code": -32601, "message": f"Unknown tool: {tool_name}"}}

        return {
            "jsonrpc": "2.0",
            "id": req.id,
            "result": {
                "content": [
                    {"type": "text", "text": res["reply_text"]},
                    {
                        "type": "resource",
                        "resource": {
                            "uri": f"a2ui://surface/{res['surface_id']}",
                            "mimeType": "application/json+a2ui",
                            "text": res["a2ui_messages"],
                        },
                    },
                ],
                "_meta": {"a2uiVersion": "1.0", "expressSource": res["express_source"]},
            },
        }

    return {"jsonrpc": "2.0", "id": req.id, "error": {"code": -32601, "message": f"Unsupported method: {req.method}"}}


# Mount verified local Knowledge Repo images at /images
if IMAGES_DIR.exists():
    app.mount("/images", StaticFiles(directory=IMAGES_DIR), name="tsus-images")

if CLIENT_DIST.exists():
    if (CLIENT_DIST / "assets").exists():
        app.mount("/assets", StaticFiles(directory=CLIENT_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        target = CLIENT_DIST / full_path
        if full_path and target.exists() and target.is_file():
            return FileResponse(target)
        return FileResponse(CLIENT_DIST / "index.html")
