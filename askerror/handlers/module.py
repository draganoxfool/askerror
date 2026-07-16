"""Handler for ModuleNotFoundError — install instructions + env info."""

import re
import sys
import os

from .base import BaseHandler
from easydotdict import dotdict


class ModuleNotFoundErrorHandler(BaseHandler):
    exc_types = (ModuleNotFoundError,)

    def enrich(self, info: dotdict):
        m = re.search(r"No module named '([^']+)'", info["message"])
        module_name = m.group(1) if m else info["message"].strip()
        info["module_name"] = module_name

        in_venv = "VIRTUAL_ENV" in os.environ
        py_version = f"{sys.version_info.major}.{sys.version_info.minor}"

        suggestions = [
            f"'{module_name}' is not installed.",
            f"Run: pip install {module_name}",
            f"Current Python: {py_version}",
            f"Virtual Environment: {'Yes' if in_venv else 'No'}",
        ]

        if in_venv:
            suggestions.append("Module may be installed globally but not in this venv")

        info["suggestions"] = suggestions
