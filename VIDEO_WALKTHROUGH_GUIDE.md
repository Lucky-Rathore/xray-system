# Video Walkthrough Guide

This guide will help you structure your 5-10 minute video walkthrough for the X-Ray system submission.

## Suggested Structure (5-10 minutes)

### 1. Introduction (30 seconds)
- Brief overview: "I built an X-Ray system for debugging multi-step decision pipelines"
- What problem it solves: "Traditional logging tells you what happened, X-Ray tells you why"

### 2. Live Demo (2-3 minutes)
- Show the dashboard running
- Click "Run Demo Pipeline" button
- Walk through a trace:
  - Show the trace list sidebar
  - Click on a trace to view details
  - Expand steps one by one
  - Highlight the key features:
    - Input/Output for each step
    - **Reasoning** sections (this is the "why")
    - Metadata with detailed evaluations (e.g., which products passed/failed filters)
- Point out specific insights: "Here you can see exactly why the Generic Water Bottle was rejected - it failed all three filters: price too low, rating below 3.8, and insufficient reviews"

### 3. Library/SDK Design (2-3 minutes)
- Show the X-Ray library code (`backend/xray/tracer.py`)
- Explain the API design:
  - Context manager approach (`with tracer.step(...)`)
  - Why this is clean and Pythonic
  - Auto-captures timing and errors
- Show how it's used in the demo (`backend/demo/competitor_selection.py`)
- Walk through one step implementation:
  ```python
  with tracer.step("apply_filters", input_data={...}) as step:
      # ... do work ...
      step.set_output({...})
      step.set_reasoning("Why we did this")
      step.add_metadata("details", {...})
  ```

### 4. Architecture & Design Decisions (2-3 minutes)
- High-level architecture diagram (can draw on screen or paper)
  - X-Ray Library → JSON Storage → FastAPI → React Dashboard
- Key design decisions:
  - **Why context managers?** Clean API, auto-timing, error handling
  - **Why separate input/output/metadata?** Keeps common case simple, allows rich context
  - **Why JSON storage?** Simple for MVP, no dependencies, easy to debug
- What makes it general-purpose:
  - Not tied to competitor selection
  - Can wrap any multi-step pipeline
  - Flexible metadata structure

### 5. Trade-offs & Future Improvements (1-2 minutes)
- Scope decisions (what you included vs. excluded for the 4-8 hour constraint):
  - ✓ Included: Core library, dashboard, good UX, realistic demo
  - ✗ Excluded: Search/filter, trace comparison, database, auth
- What you'd improve with more time:
  - Database backend (PostgreSQL) for better querying
  - Search and filtering in dashboard
  - Trace comparison (diff two executions)
  - Real-time streaming with WebSocket
  - LangChain integration for LLM pipelines

### 6. Wrap-up (30 seconds)
- Summary: "X-Ray provides visibility into the 'why' of multi-step decisions"
- General-purpose library that can be dropped into any pipeline
- Thank them for considering your submission

## Tips

### Do's
- ✓ Keep it conversational and informal
- ✓ Show code and UI side-by-side when possible
- ✓ Explain your thinking process
- ✓ Be honest about trade-offs
- ✓ Highlight the reasoning capture (this is the key differentiator)
- ✓ Use specific examples from the demo

### Don'ts
- ✗ Don't read a script - be natural
- ✗ Don't apologize for what's missing - focus on what you built
- ✗ Don't spend too much time on boilerplate/setup
- ✗ Don't worry about production polish - it's a take-home

## Key Points to Emphasize

1. **The "Why" not just "What"**: X-Ray captures reasoning, not just logs
2. **General-purpose**: Library works for any multi-step pipeline, not just competitor selection
3. **Rich context**: Filters, evaluations, intermediate results - everything needed to debug
4. **Clean API**: Context managers make integration simple and Pythonic
5. **Actionable insights**: Dashboard makes it easy to see where things went wrong

## Recording Tools

- **Loom**: https://loom.com (recommended - easy, free, good quality)
- **QuickTime** (Mac): Built-in screen recording
- **OBS Studio**: Free, open-source, powerful
- **Zoom**: Record a meeting with just yourself

## Final Checklist

Before recording:
- [ ] Backend is running (no errors in terminal)
- [ ] Frontend is running and loads correctly
- [ ] Run demo once to ensure it works
- [ ] Close unnecessary browser tabs/apps
- [ ] Have your key points written down (but don't read verbatim)
- [ ] Test your microphone
- [ ] Set browser zoom to 100% for clarity

Good luck! 🎥
