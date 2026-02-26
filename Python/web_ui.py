"""FastAPI web dashboard for Unreal MCP.

Run with:  uv run python web_ui.py
Open:      http://localhost:8000
"""

import asyncio
import inspect
import logging
from pathlib import Path
from typing import Any, Dict, List

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from config import UNREAL_HOST, UNREAL_PORT, WEB_UI_PORT
from connection import UnrealConnection, get_connection

# ---------------------------------------------------------------------------
# Logging – capture log records for the WebSocket stream
# ---------------------------------------------------------------------------

logger = logging.getLogger("UnrealMCP")

# Ring buffer for recent log records
_log_buffer: List[Dict[str, str]] = []
_MAX_LOG_BUFFER = 500
_ws_clients: List[WebSocket] = []


class WebSocketLogHandler(logging.Handler):
    """Push log records to connected WebSocket clients."""

    def emit(self, record: logging.LogRecord) -> None:
        entry = {
            "timestamp": self.format(record).split(" - ")[0] if " - " in self.format(record) else "",
            "level": record.levelname,
            "message": record.getMessage(),
        }
        _log_buffer.append(entry)
        if len(_log_buffer) > _MAX_LOG_BUFFER:
            _log_buffer.pop(0)

        # Schedule broadcast to all connected WS clients
        for ws in list(_ws_clients):
            try:
                asyncio.get_event_loop().create_task(ws.send_json(entry))
            except Exception:
                pass


_ws_handler = WebSocketLogHandler()
_ws_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
logger.addHandler(_ws_handler)

# ---------------------------------------------------------------------------
# Tool registry – discover registered MCP tools
# ---------------------------------------------------------------------------


def _get_tool_registry() -> Dict[str, List[Dict[str, Any]]]:
    """Build the tool registry by importing the MCP tool modules.

    Returns a dict mapping category name → list of tool descriptors.
    """
    from tools.editor_tools import register_editor_tools
    from tools.blueprint_tools import register_blueprint_tools
    from tools.node_tools import register_blueprint_node_tools
    from tools.umg_tools import register_umg_tools
    from tools.project_tools import register_project_tools

    # Map of command_name → category
    _CATEGORIES = {
        "get_actors_in_level": "Editor",
        "find_actors_by_name": "Editor",
        "spawn_actor": "Editor",
        "delete_actor": "Editor",
        "set_actor_transform": "Editor",
        "get_actor_properties": "Editor",
        "set_actor_property": "Editor",
        "spawn_blueprint_actor": "Editor",
        "create_blueprint": "Blueprint",
        "add_component_to_blueprint": "Blueprint",
        "set_static_mesh_properties": "Blueprint",
        "set_component_property": "Blueprint",
        "set_physics_properties": "Blueprint",
        "compile_blueprint": "Blueprint",
        "set_blueprint_property": "Blueprint",
        "add_blueprint_event_node": "Node",
        "add_blueprint_input_action_node": "Node",
        "add_blueprint_function_node": "Node",
        "connect_blueprint_nodes": "Node",
        "add_blueprint_variable": "Node",
        "add_blueprint_get_self_component_reference": "Node",
        "add_blueprint_self_reference": "Node",
        "find_blueprint_nodes": "Node",
        "create_umg_widget_blueprint": "UMG",
        "add_text_block_to_widget": "UMG",
        "add_button_to_widget": "UMG",
        "bind_widget_event": "UMG",
        "add_widget_to_viewport": "UMG",
        "set_text_block_binding": "UMG",
        "create_input_mapping": "Project",
    }

    # Introspect the actual registered functions from the tool modules
    # We re-use the same approach: import each registration function and
    # collect the tools it would create.
    from mcp.server.fastmcp import FastMCP

    class _Collector:
        """Fake MCP that just records tool functions."""

        def __init__(self):
            self.tools: Dict[str, Any] = {}

        def tool(self):
            def decorator(fn):
                self.tools[fn.__name__] = fn
                return fn
            return decorator

    collector = _Collector()
    register_editor_tools(collector)
    register_blueprint_tools(collector)
    register_blueprint_node_tools(collector)
    register_umg_tools(collector)
    register_project_tools(collector)

    categories: Dict[str, List[Dict[str, Any]]] = {
        "Editor": [], "Blueprint": [], "Node": [], "UMG": [], "Project": [],
    }

    for name, fn in collector.tools.items():
        sig = inspect.signature(fn)
        params = []
        for pname, p in sig.parameters.items():
            if pname == "ctx":
                continue
            ptype = "string"
            annotation = p.annotation
            if annotation != inspect.Parameter.empty:
                ann_str = str(annotation)
                if "bool" in ann_str:
                    ptype = "boolean"
                elif "int" in ann_str:
                    ptype = "integer"
                elif "float" in ann_str:
                    ptype = "number"
                elif "List" in ann_str or "list" in ann_str:
                    ptype = "array"
                elif "Dict" in ann_str or "dict" in ann_str:
                    ptype = "object"

            default = None if p.default is inspect.Parameter.empty else p.default
            required = p.default is inspect.Parameter.empty

            params.append({
                "name": pname,
                "type": ptype,
                "required": required,
                "default": default,
            })

        category = _CATEGORIES.get(name, "Project")
        categories[category].append({
            "name": name,
            "description": (fn.__doc__ or "").strip().split("\n")[0],
            "parameters": params,
        })

    return categories


# Cache
_tool_registry: Dict[str, List[Dict[str, Any]]] | None = None


def _registry():
    global _tool_registry
    if _tool_registry is None:
        _tool_registry = _get_tool_registry()
    return _tool_registry


# ---------------------------------------------------------------------------
# Tool execution helpers
# ---------------------------------------------------------------------------

# Mapping tool_name → callable (populated lazily)
_tool_functions: Dict[str, Any] | None = None


def _get_tool_functions() -> Dict[str, Any]:
    global _tool_functions
    if _tool_functions is not None:
        return _tool_functions

    from tools.editor_tools import register_editor_tools
    from tools.blueprint_tools import register_blueprint_tools
    from tools.node_tools import register_blueprint_node_tools
    from tools.umg_tools import register_umg_tools
    from tools.project_tools import register_project_tools

    class _Collector:
        def __init__(self):
            self.tools: Dict[str, Any] = {}

        def tool(self):
            def decorator(fn):
                self.tools[fn.__name__] = fn
                return fn
            return decorator

    collector = _Collector()
    register_editor_tools(collector)
    register_blueprint_tools(collector)
    register_blueprint_node_tools(collector)
    register_umg_tools(collector)
    register_project_tools(collector)
    _tool_functions = collector.tools
    return _tool_functions


# ---------------------------------------------------------------------------
# Demo scenarios
# ---------------------------------------------------------------------------

DEMOS = [
    {
        "name": "spawn_cube",
        "title": "Spawn a Cube",
        "description": "Create a Cube blueprint with a static mesh component, compile it, and spawn it at the origin.",
        "steps": [
            {"tool": "create_blueprint", "params": {"name": "DemoCube", "parent_class": "Actor"}},
            {"tool": "add_component_to_blueprint", "params": {"blueprint_name": "DemoCube", "component_type": "StaticMeshComponent", "component_name": "CubeMesh"}},
            {"tool": "set_static_mesh_properties", "params": {"blueprint_name": "DemoCube", "component_name": "CubeMesh", "static_mesh": "/Engine/BasicShapes/Cube.Cube"}},
            {"tool": "compile_blueprint", "params": {"blueprint_name": "DemoCube"}},
            {"tool": "spawn_blueprint_actor", "params": {"blueprint_name": "DemoCube", "actor_name": "DemoCubeActor", "location": [0, 0, 100]}},
        ],
    },
    {
        "name": "list_actors",
        "title": "List Level Actors",
        "description": "Query all actors currently in the level.",
        "steps": [
            {"tool": "get_actors_in_level", "params": {}},
        ],
    },
    {
        "name": "ui_widget",
        "title": "Create UI Widget",
        "description": "Create a simple UMG Widget Blueprint with a text block and add it to the viewport.",
        "steps": [
            {"tool": "create_umg_widget_blueprint", "params": {"widget_name": "DemoWidget"}},
            {"tool": "add_text_block_to_widget", "params": {"widget_name": "DemoWidget", "text_block_name": "TitleText", "text": "Hello from MCP!", "font_size": 24}},
            {"tool": "add_widget_to_viewport", "params": {"widget_name": "DemoWidget"}},
        ],
    },
]

# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

app = FastAPI(title="Unreal MCP Dashboard")

# Serve static files
_static_dir = Path(__file__).parent / "static"
_static_dir.mkdir(exist_ok=True)
app.mount("/static", StaticFiles(directory=str(_static_dir)), name="static")


@app.get("/")
async def index():
    return FileResponse(str(_static_dir / "index.html"))


@app.get("/api/status")
async def status():
    """Check Unreal Engine connection status."""
    conn = get_connection()
    connected = False
    if conn:
        try:
            # Try a lightweight connect/disconnect to verify reachability
            import socket
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1)
            s.connect((conn.host, conn.port))
            s.close()
            connected = True
        except Exception:
            connected = False
    return {"connected": connected, "host": UNREAL_HOST, "port": UNREAL_PORT}


@app.get("/api/tools")
async def tools():
    """Return all registered tools grouped by category."""
    return {"categories": _registry()}


@app.post("/api/tools/{tool_name}")
async def execute_tool(tool_name: str, body: Dict[str, Any] = {}):
    """Execute a single MCP tool by name."""
    fns = _get_tool_functions()
    fn = fns.get(tool_name)
    if not fn:
        return {"success": False, "message": f"Unknown tool: {tool_name}"}

    try:
        # Build kwargs from body, skipping 'ctx' (pass None)
        sig = inspect.signature(fn)
        kwargs: Dict[str, Any] = {}
        for pname, p in sig.parameters.items():
            if pname == "ctx":
                kwargs["ctx"] = None
                continue
            if pname in body:
                kwargs[pname] = body[pname]
            elif p.default is not inspect.Parameter.empty:
                kwargs[pname] = p.default

        result = fn(**kwargs)
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Error executing tool {tool_name}: {e}")
        return {"success": False, "message": str(e)}


@app.get("/api/demos")
async def demos():
    """Return available demo scenarios."""
    return {"demos": [{k: v for k, v in d.items() if k != "steps"} | {"step_count": len(d["steps"])} for d in DEMOS]}


@app.post("/api/demos/{demo_name}")
async def run_demo(demo_name: str):
    """Execute a demo scenario step by step."""
    demo = next((d for d in DEMOS if d["name"] == demo_name), None)
    if not demo:
        return {"success": False, "message": f"Unknown demo: {demo_name}"}

    fns = _get_tool_functions()
    results = []
    for step in demo["steps"]:
        fn = fns.get(step["tool"])
        if not fn:
            results.append({"tool": step["tool"], "success": False, "message": "Unknown tool"})
            continue
        try:
            sig = inspect.signature(fn)
            kwargs: Dict[str, Any] = {}
            for pname, p in sig.parameters.items():
                if pname == "ctx":
                    kwargs["ctx"] = None
                    continue
                if pname in step["params"]:
                    kwargs[pname] = step["params"][pname]
                elif p.default is not inspect.Parameter.empty:
                    kwargs[pname] = p.default

            result = fn(**kwargs)
            results.append({"tool": step["tool"], "success": True, "result": result})
        except Exception as e:
            results.append({"tool": step["tool"], "success": False, "message": str(e)})

    return {"demo": demo_name, "results": results}


@app.websocket("/ws/logs")
async def websocket_logs(ws: WebSocket):
    """Stream log entries to the browser in real time."""
    await ws.accept()
    _ws_clients.append(ws)
    try:
        # Send buffered logs first
        for entry in _log_buffer[-100:]:
            await ws.send_json(entry)
        # Keep alive – the handler pushes new entries
        while True:
            await ws.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        if ws in _ws_clients:
            _ws_clients.remove(ws)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    print(f"Starting Unreal MCP Dashboard on http://localhost:{WEB_UI_PORT}")
    uvicorn.run(app, host="0.0.0.0", port=WEB_UI_PORT)
