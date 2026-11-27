import os
import threading
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from kobra_gcode import remap_gcode_text, remap_gcode_tools
from planner import PrintPlanner

API_KEY = os.getenv("KOBRA_API_KEY", "moj-tajny-kluc-123")

app = FastAPI(title="Kobra 4 + ACE 2 Pro Backend")
planner = PrintPlanner()

threading.Thread(
    target=planner.run_loop, kwargs={"poll_seconds": 15}, daemon=True
).start()


def verify_key(x_api_key: str | None = Header(default=None)):
    if x_api_key != API_KEY:
        raise HTTPException(status_code=401, detail="Neplatný alebo chýbajúci API kľúč")


class TaskCreate(BaseModel):
    run_at: str
    action: str
    payload: dict


class GcodeRemapRequest(BaseModel):
    input_path: str
    output_path: str
    tool_map: dict[str, str]
    seconds_per_tool_change: int = 55


class GcodeTextRemapRequest(BaseModel):
    gcode_text: str
    tool_map: dict[str, str]
    seconds_per_tool_change: int = 55


@app.get("/health")
def health():
    return {"status": "ok", "pending_tasks": len(planner.list_pending_tasks())}


@app.get("/tasks")
def get_tasks(x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    return {"tasks": planner.tasks}


@app.post("/tasks")
def create_task(task: TaskCreate, x_api_key: str | None = Header(default=None)):
    verify_key(x_api_key)
    created = planner.add_task(task.run_at, task.action, task.payload)
    return {"created": created}


@app.post("/gcode/remap")
def remap_gcode(
    req: GcodeRemapRequest, x_api_key: str | None = Header(default=None)
):
    verify_key(x_api_key)
    return remap_gcode_tools(
        input_path=req.input_path,
        output_path=req.output_path,
        tool_map=req.tool_map,
        seconds_per_tool_change=req.seconds_per_tool_change,
    )


@app.post("/gcode/remap-text")
def remap_gcode_from_text(
    req: GcodeTextRemapRequest, x_api_key: str | None = Header(default=None)
):
    verify_key(x_api_key)
    return remap_gcode_text(
        gcode_text=req.gcode_text,
        tool_map=req.tool_map,
        seconds_per_tool_change=req.seconds_per_tool_change,
    )