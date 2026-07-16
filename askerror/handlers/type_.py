"""Handler for TypeError — unsupported operands, callable, argument counts."""

import re

from .base import BaseHandler
from easydotdict import dotdict


class TypeErrorHandler(BaseHandler):
    exc_types = (TypeError,)

    def enrich(self, info: dotdict):
        msg = info["message"]

        if "unsupported operand type" in msg:
            info["suggestions"] = [
                "Operand types are incompatible for this operation",
                "Check the types of both operands",
            ]
        elif "object is not callable" in msg:
            info["suggestions"] = [
                "You tried to call something that is not a function",
                "Check if you forgot to define the function, or used parentheses on a non-callable",
            ]
        elif "missing" in msg and "required positional argument" in msg:
            m = re.search(r"missing (\d+) required positional argument", msg)
            count = m.group(1) if m else "?"
            info["suggestions"] = [
                f"Function expects {count} more argument(s)",
                "Check the function signature and provide all required arguments",
            ]
        elif "takes" in msg and "positional argument" in msg:
            info["suggestions"] = [
                "Too many arguments passed to the function",
                "Check the function signature for the correct number of parameters",
            ]
        elif "cannot unpack" in msg:
            info["suggestions"] = [
                "Cannot unpack this value — it may not be iterable, or has wrong length",
                "Check that the right-hand side produces the expected number of values",
            ]
        elif "len()" in msg or "object of type" in msg:
            m = re.search(r"object of type '([^']+)' has no len\(\)", msg)
            actual = m.group(1) if m else "?"
            info["suggestions"] = [
                f"len() expects a sequence (list, tuple, dict, str), not {actual}",
            ]
        else:
            info["suggestions"] = [
                "Type mismatch — an operation received a value of an unexpected type",
                "Use type() to check the actual type of your variables",
            ]
