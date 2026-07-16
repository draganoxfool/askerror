"""Handler for KeyError — shows available dict keys."""

from .base import BaseHandler
from easydotdict import dotdict


class KeyErrorHandler(BaseHandler):
    exc_types = (KeyError,)

    def enrich(self, info: dotdict):
        msg = info["message"]
        missing_key = None

        if msg:
            missing_key = msg.strip("'\" ")

        info["missing_key"] = missing_key

        frames = info.get("traceback", {}).get("frames") if info.get("traceback") else []
        if frames:
            last = frames[-1]
            available = []
            frame_vars = last.get("vars") or {}
            for var_name, var_val in frame_vars.items():
                if isinstance(var_val, dict):
                    keys = list(var_val.keys())
                    if keys:
                        available.extend(keys)

            if available:
                info["available_keys"] = available
                info["suggestions"] = [
                    f"Available keys: {', '.join(str(k) for k in available[:10])}",
                    f"'{missing_key}' does not exist in the dictionary",
                ]
            else:
                info["suggestions"] = [
                    f"The key '{missing_key}' was not found",
                    "Use .get(key, default) for safe access",
                    "Check that the dictionary contains the expected keys",
                ]
