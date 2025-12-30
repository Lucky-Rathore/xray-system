"""
Core X-Ray tracer implementation
"""

import json
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Optional
from functools import wraps

from .models import XRayTrace, XRayStep


class XRayTracer:
    """
    Main tracer class for capturing multi-step execution traces.

    Usage:
        tracer = XRayTracer("My Pipeline", storage_path="./traces")

        with tracer.step("step_1", input_data={...}) as step:
            # ... do work ...
            step.set_output({...})
            step.set_reasoning("Why this happened")
            step.add_metadata("key", value)

        tracer.save()
    """

    def __init__(self, name: str, storage_path: str = "./traces", trace_id: Optional[str] = None):
        self.trace = XRayTrace(name=name)
        if trace_id:
            self.trace.trace_id = trace_id
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self._current_step: Optional[StepContext] = None

    @contextmanager
    def step(self, step_name: str, input_data: Optional[Dict[str, Any]] = None):
        """
        Context manager for capturing a single step in the pipeline.

        Args:
            step_name: Identifier for this step
            input_data: Input data for this step

        Yields:
            StepContext: Context object for adding output, reasoning, and metadata
        """
        step = XRayStep(
            step_name=step_name,
            input_data=input_data or {}
        )

        step_context = StepContext(step)
        self._current_step = step_context

        start_time = time.time()

        try:
            yield step_context
            self.trace.status = "completed"
        except Exception as e:
            self.trace.status = "failed"
            self.trace.error = str(e)
            step_context.add_metadata("error", str(e))
            raise
        finally:
            # Calculate duration
            step.duration_ms = (time.time() - start_time) * 1000
            self.trace.steps.append(step)
            self._current_step = None

    def add_metadata(self, key: str, value: Any):
        """Add trace-level metadata"""
        self.trace.metadata[key] = value

    def save(self) -> str:
        """
        Save the trace to storage.

        Returns:
            str: The trace_id
        """
        filepath = self.storage_path / f"{self.trace.trace_id}.json"
        with open(filepath, 'w') as f:
            json.dump(self.trace.model_dump(), f, indent=2)
        return self.trace.trace_id

    def get_trace(self) -> XRayTrace:
        """Get the current trace object"""
        return self.trace


class StepContext:
    """Context object for building a step's data"""

    def __init__(self, step: XRayStep):
        self._step = step

    def set_output(self, output_data: Dict[str, Any]):
        """Set the output data for this step"""
        self._step.output_data = output_data

    def set_reasoning(self, reasoning: str):
        """Set the reasoning/explanation for this step"""
        self._step.reasoning = reasoning

    def add_metadata(self, key: str, value: Any):
        """Add metadata to this step"""
        self._step.metadata[key] = value

    def get_step(self) -> XRayStep:
        """Get the underlying step object"""
        return self._step


def xray_step(step_name: str, tracer: XRayTracer):
    """
    Decorator for automatically wrapping a function as an X-Ray step.

    Usage:
        @xray_step("my_step", tracer)
        def my_function(x, y):
            return x + y
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            input_data = {
                "args": [str(arg) for arg in args],
                "kwargs": {k: str(v) for k, v in kwargs.items()}
            }

            with tracer.step(step_name, input_data=input_data) as step:
                result = func(*args, **kwargs)
                step.set_output({"result": str(result)})
                return result

        return wrapper
    return decorator
