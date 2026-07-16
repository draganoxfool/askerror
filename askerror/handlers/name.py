"""Handler for NameError — difflib-based typo suggestions."""

import difflib
import re

from .base import BaseHandler
from easydotdict import dotdict


class NameErrorHandler(BaseHandler):
    exc_types = (NameError,)

    def enrich(self, info: dotdict):
        msg = info["message"]
        m = re.search(r"name '(\w+)' is not defined", msg)
        bad_name = m.group(1) if m else None
        info["bad_name"] = bad_name

        if bad_name:
            candidates = []
            frames = info.get("traceback", {}).get("frames") if info.get("traceback") else []
            if frames:
                for frame in frames:
                    frame_vars = frame.get("vars") or {}
                    candidates.extend(frame_vars.keys())

            if candidates:
                matches = difflib.get_close_matches(bad_name, candidates, n=3, cutoff=0.5)
                if matches:
                    info["suggestions"] = [
                        f"Did you mean '{m}'? Similarity: {difflib.SequenceMatcher(None, bad_name, m).ratio():.0%}"
                        for m in matches
                    ]
                else:
                    info["suggestions"] = [f"'{bad_name}' is not defined in this scope"]
            else:
                info["suggestions"] = [f"'{bad_name}' is not defined"]
