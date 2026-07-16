"""Handler for IndexError — list length, valid ranges."""

import re

from .base import BaseHandler
from easydotdict import dotdict


class IndexErrorHandler(BaseHandler):
    exc_types = (IndexError,)

    def enrich(self, info: dotdict):
        msg = info["message"]
        list_len = None

        if "list index out of range" in msg:
            frames = info.get("traceback", {}).get("frames") if info.get("traceback") else []
            if frames:
                last = frames[-1]
                for name, val in (last.get("vars") or {}).items():
                    if isinstance(val, (list, tuple)):
                        list_len = len(val)

            info["suggestions"] = [
                f"List length: {list_len}" if list_len is not None else "List index out of range",
                f"Valid indexes: 0-{list_len - 1}" if list_len and list_len > 0 else "The list is empty",
                "Check that the list has enough elements before accessing",
            ]
        elif "string index out of range" in msg:
            info["suggestions"] = [
                "String index out of range",
                "Check the string length before accessing by index",
            ]
        elif "pop from empty list" in msg:
            info["suggestions"] = [
                "Tried to pop from an empty list",
                "Check if the list has elements before calling pop()",
            ]
        elif "pop index out of range" in msg:
            info["suggestions"] = [
                "Pop index is out of range",
                "Ensure the index exists before popping",
            ]
        else:
            info["suggestions"] = [
                "Sequence index out of range",
                "Check the length of the sequence before indexing",
            ]
