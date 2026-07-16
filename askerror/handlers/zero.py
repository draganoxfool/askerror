"""Handler for ZeroDivisionError — identifies the zero-valued variable."""

from .base import BaseHandler
from easydotdict import dotdict


class ZeroDivisionErrorHandler(BaseHandler):
    exc_types = (ZeroDivisionError,)

    def enrich(self, info: dotdict):
        msg = info["message"]

        info["suggestions"] = [
            "Division or modulo by zero",
        ]

        frames = info.get("traceback", {}).get("frames") if info.get("traceback") else []
        if frames:
            last = frames[-1]
            for name, val in (last.get("vars") or {}).items():
                if val == 0:
                    info["suggestions"].append(
                        f"A variable became zero here: {last['filename']}:{last['lineno']}"
                    )
                    info["suggestions"].append(
                        f"Check '{name}' — it is 0 at the point of error"
                    )
                    break
