"""Handler for JSONDecodeError — line/column and common causes."""

import json

from .base import BaseHandler
from easydotdict import dotdict


class JSONDecodeErrorHandler(BaseHandler):
    exc_types = (json.JSONDecodeError,)

    def enrich(self, info: dotdict):
        msg = info["message"]
        value = info["value"]

        lineno = getattr(value, "lineno", None)
        colno = getattr(value, "colno", None)

        info["lineno"] = lineno
        info["colno"] = colno

        suggestions = ["Invalid JSON"]

        if lineno:
            suggestions.append(f"Line {lineno}")
        if colno:
            suggestions.append(f"Column {colno}")

        if "Extra data" in msg:
            suggestions.append("The JSON has extra data after the main object")
        elif "Unterminated string" in msg:
            suggestions.append("A string is missing its closing quote")
        elif "Expecting" in msg and "delimiter" in msg:
            suggestions.append("Missing comma or closing bracket")
        elif "Unexpected" in msg:
            suggestions.append("Unexpected character — check for trailing commas")
        else:
            suggestions.append("Check the JSON syntax around the indicated location")

        info["suggestions"] = suggestions
