import contextvars
from typing import Optional, Dict, Any

request_info: contextvars.ContextVar[Dict[str, Any]] = contextvars.ContextVar(
    "request_info", default={}
)
