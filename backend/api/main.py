"""
FastAPI backend for X-Ray Dashboard

Provides REST API endpoints for accessing execution traces.
"""

import json
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import sys

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from xray.models import XRayTrace

app = FastAPI(
    title="X-Ray API",
    description="API for accessing multi-step execution traces",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TRACES_DIR = Path(__file__).parent.parent / "traces"
TRACES_DIR.mkdir(parents=True, exist_ok=True)


@app.get("/")
def read_root():
    """API health check"""
    return {
        "status": "healthy",
        "service": "X-Ray API",
        "version": "1.0.0"
    }


@app.get("/api/traces", response_model=List[dict])
def list_traces():
    """
    List all available traces.

    Returns a list of trace summaries (id, name, timestamp, status).
    """
    traces = []

    for trace_file in TRACES_DIR.glob("*.json"):
        try:
            with open(trace_file, 'r') as f:
                data = json.load(f)
                traces.append({
                    "trace_id": data["trace_id"],
                    "name": data["name"],
                    "timestamp": data["timestamp"],
                    "status": data["status"],
                    "steps_count": len(data.get("steps", []))
                })
        except Exception as e:
            print(f"Error reading {trace_file}: {e}")
            continue

    # Sort by timestamp descending (newest first)
    traces.sort(key=lambda x: x["timestamp"], reverse=True)

    return traces


@app.get("/api/traces/{trace_id}", response_model=XRayTrace)
def get_trace(trace_id: str):
    """
    Get a specific trace by ID.

    Returns the complete trace with all steps and details.
    """
    trace_file = TRACES_DIR / f"{trace_id}.json"

    if not trace_file.exists():
        raise HTTPException(status_code=404, detail=f"Trace {trace_id} not found")

    try:
        with open(trace_file, 'r') as f:
            data = json.load(f)
            return XRayTrace(**data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading trace: {str(e)}")


@app.delete("/api/traces/{trace_id}")
def delete_trace(trace_id: str):
    """Delete a trace by ID"""
    trace_file = TRACES_DIR / f"{trace_id}.json"

    if not trace_file.exists():
        raise HTTPException(status_code=404, detail=f"Trace {trace_id} not found")

    try:
        trace_file.unlink()
        return {"status": "deleted", "trace_id": trace_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting trace: {str(e)}")


@app.post("/api/demo/run")
def run_demo():
    """
    Run the demo competitor selection pipeline.

    Returns the trace_id of the generated execution.
    """
    try:
        # Import and run the demo
        from demo.competitor_selection import run_competitor_selection
        trace_id = run_competitor_selection()

        return {
            "status": "success",
            "trace_id": trace_id,
            "message": "Demo pipeline executed successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error running demo: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
