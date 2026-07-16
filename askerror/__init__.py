"""askerror — Beautiful, contextual Python error explanations.

Offline, automatic, actionable error diagnostics with rich terminal output,
HTML reports, root cause analysis, and per-error-type smart suggestions.
"""

from .main import install, explain, askerror_excepthook
from .config import config

__version__ = "0.1.0"

__all__ = [
    "install",
    "explain",
    "askerror_excepthook",
    "config",
    "__version__",
]
