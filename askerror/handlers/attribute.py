"""Handler for AttributeError — detects NoneType and missing attributes."""

import re

from .base import BaseHandler
from easydotdict import dotdict


class AttributeErrorHandler(BaseHandler):
    exc_types = (AttributeError,)

    def enrich(self, info: dotdict):
        msg = info["message"]

        m = re.search(r"'([^']+)' object has no attribute '([^']+)'", msg)
        obj_type = m.group(1) if m else None
        attr_name = m.group(2) if m else None

        info["obj_type"] = obj_type
        info["attr_name"] = attr_name

        if obj_type == "NoneType":
            info["suggestions"] = [
                f"The value became None before calling .{attr_name}",
                "Check if the previous operation returned None",
                f"Add a guard: if value is not None: value.{attr_name}(...)",
            ]
        elif obj_type:
            info["suggestions"] = [
                f"'{obj_type}' object has no attribute '{attr_name}'",
                "Check for typos or missing import",
            ]
