# X-Ray System

A debugging library and dashboard for multi-step, non-deterministic algorithmic systems.

![X-Ray Dashboard](docs/screenshot.png)

## Overview

X-Ray provides transparency into complex decision-making pipelines by capturing the "why" behind each step—not just what happened, but the reasoning, context, and intermediate results that led to the final output.

**Traditional logging tells you:** "Selected product B0COMP01"

**X-Ray tells you:** "Selected HydroFlask 32oz (score: 0.92) because it had the highest review count (8,932) among 8 qualified candidates after filtering out 38 products for price/rating violations and removing 4 false positives (accessories)"

## Features

- **General-Purpose Library**: Drop the X-Ray SDK into any Python pipeline
- **Rich Context Capture**: Inputs, outputs, reasoning, metadata, and execution timing for each step
- **Visual Dashboard**: React-based UI for exploring execution traces
- **Simple Storage**: JSON file-based storage (no database required)
- **Demo Pipeline**: Competitor product selection example with mock data

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+

### Installation

1. **Backend Setup**

```bash
cd backend
pip install -r requirements.txt
```

2. **Frontend Setup**

```bash
cd frontend
npm install
```

### Running the System

1. **Start the FastAPI backend** (from `backend/` directory):

```bash
cd backend
python -m uvicorn api.main:app --reload
```

The API will be available at http://localhost:8000

2. **Start the React frontend** (from `frontend/` directory):

```bash
cd frontend
npm run dev
```

The dashboard will be available at http://localhost:3000

3. **Run the demo pipeline** (optional - you can also run it from the dashboard):

```bash
cd backend
python demo/competitor_selection.py
```

## Using the X-Ray Library

### Basic Usage

```python
from xray import XRayTracer

# Initialize tracer
tracer = XRayTracer("My Pipeline", storage_path="./traces")

# Capture a step
with tracer.step("step_1", input_data={"query": "example"}) as step:
    # ... do work ...
    result = process_data()

    # Record output and reasoning
    step.set_output({"result": result})
    step.set_reasoning("Processed query using algorithm X")
    step.add_metadata("algorithm", "X")

# Save the trace
trace_id = tracer.save()
```

### Full Example

```python
from xray import XRayTracer

def run_analysis():
    tracer = XRayTracer("Data Analysis Pipeline")

    # Step 1: Load data
    with tracer.step("load_data", input_data={"source": "database"}) as step:
        data = load_from_database()
        step.set_output({"records": len(data)})
        step.set_reasoning(f"Loaded {len(data)} records from database")

    # Step 2: Apply filters
    with tracer.step("filter", input_data={"total": len(data)}) as step:
        filtered = apply_filters(data)

        step.set_output({"passed": len(filtered), "rejected": len(data) - len(filtered)})
        step.set_reasoning("Applied quality filters: completeness and recency")
        step.add_metadata("filters", {
            "completeness": "all fields required",
            "recency": "last 30 days"
        })

    # Step 3: Generate insights
    with tracer.step("analyze", input_data={"count": len(filtered)}) as step:
        insights = analyze(filtered)
        step.set_output(insights)
        step.set_reasoning("Calculated aggregate statistics and trends")

    # Save
    return tracer.save()
```

## Architecture

```
xray-system/
├── backend/
│   ├── xray/               # X-Ray Library/SDK
│   │   ├── __init__.py
│   │   ├── models.py       # Pydantic data models
│   │   └── tracer.py       # Core tracer implementation
│   ├── api/
│   │   └── main.py         # FastAPI server
│   ├── demo/
│   │   └── competitor_selection.py  # Demo application
│   ├── traces/             # JSON trace storage
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── TraceList.jsx       # Sidebar trace list
    │   │   └── TraceViewer.jsx     # Main trace visualization
    │   └── App.jsx
    └── package.json
```

### How It Works

1. **X-Ray Library** (`backend/xray/`): Python SDK that wraps pipeline steps with context managers to capture execution data
2. **Storage** (`backend/traces/`): Each execution generates a JSON file with a unique trace ID
3. **API** (`backend/api/`): FastAPI server exposes REST endpoints for listing and retrieving traces
4. **Dashboard** (`frontend/`): React app fetches traces from the API and visualizes the decision flow

## API Endpoints

- `GET /` - Health check
- `GET /api/traces` - List all traces (summary view)
- `GET /api/traces/{trace_id}` - Get full trace details
- `DELETE /api/traces/{trace_id}` - Delete a trace
- `POST /api/demo/run` - Run the demo competitor selection pipeline

## Data Model

### XRayTrace

```python
{
  "trace_id": "uuid",
  "name": "Pipeline Name",
  "timestamp": "ISO 8601 timestamp",
  "status": "completed | running | failed",
  "error": "Error message if failed",
  "steps": [XRayStep, ...],
  "metadata": {}
}
```

### XRayStep

```python
{
  "step_name": "string",
  "timestamp": "ISO 8601 timestamp",
  "input_data": {},
  "output_data": {},
  "reasoning": "Why this decision was made",
  "metadata": {},
  "duration_ms": 123.45
}
```

## Dashboard Features

- **Trace List**: Browse all execution traces with status badges and timestamps
- **Step Timeline**: Visual representation of the multi-step pipeline
- **Expandable Steps**: Click to expand and see full details
- **Reasoning Highlights**: Prominent display of decision reasoning
- **Structured Data**: Clean rendering of inputs, outputs, and metadata
- **Run Demo**: One-click button to generate a new trace

## Design Decisions

### Why Context Managers?

Context managers (`with` blocks) provide a clean, Pythonic API and automatically handle timing and error capture. Alternative approaches (decorators, explicit calls) were considered but felt less ergonomic for multi-line step logic.

### Why JSON Storage?

For a prototype/MVP, JSON files are simple, debuggable, and require no external dependencies. For production, you'd likely want:
- PostgreSQL/MongoDB for querying and indexing
- Retention policies and archival
- Authentication and access control

### Why Separate Input/Output/Metadata?

This structure keeps the common case simple (input → output) while allowing rich context (filters applied, candidates evaluated) to be stored in metadata. The dashboard can then render each section appropriately.

### Scope Trade-offs (4-8 hour constraint)

**Included:**
- Core library with clean API
- Full demo pipeline with realistic multi-step flow
- Functional dashboard with good UX
- Expandable steps and structured data rendering

**Not Included (but would add with more time):**
- Search/filter traces in dashboard
- Diff view comparing two traces
- Export trace as JSON/markdown
- Real-time streaming (currently poll-based)
- Trace comparison and aggregation
- Performance metrics and analytics
- Authentication and multi-user support
- Database backend (using JSON files)

## Known Limitations

1. **No Search**: Dashboard doesn't support searching/filtering traces
2. **No Pagination**: Lists all traces (fine for demos, not for production)
3. **Limited Error Handling**: Basic error display, could be more detailed
4. **No Trace Comparison**: Can't compare two executions side-by-side
5. **File-based Storage**: JSON files don't scale to thousands of traces
6. **No Authentication**: API is wide open (fine for local development)

## Future Improvements

### Short-term
- Add search and filtering in dashboard
- Support trace comparison (diff two executions)
- Add export functionality (JSON, markdown, PDF)
- Improve error handling and display
- Add pagination for large trace lists

### Long-term
- PostgreSQL backend for better querying
- Real-time trace streaming (WebSocket)
- Trace analytics dashboard (success rates, timing patterns)
- Integration with existing observability tools (Datadog, New Relic)
- Support for distributed traces (multiple services)
- LangChain/LlamaIndex integration for LLM pipelines

## License

MIT

## Questions?

Open an issue or reach out!
