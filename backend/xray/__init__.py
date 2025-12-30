"""
X-Ray Library for Multi-Step Decision Debugging

A lightweight SDK for capturing decision context in multi-step algorithmic systems.
"""

from .tracer import XRayTracer, xray_step
from .models import XRayTrace, XRayStep

__all__ = ["XRayTracer", "xray_step", "XRayTrace", "XRayStep"]
