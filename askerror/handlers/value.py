"""Handler for ValueError — int/float parse failures, unpacking errors."""

import re

from .base import BaseHandler
from easydotdict import dotdict


class ValueErrorHandler(BaseHandler):
    exc_types = (ValueError,)

    def enrich(self, info: dotdict):
        msg = info["message"]

        m = re.search(r"invalid literal for int\(\) with base (\d+): '(.*)'", msg)
        if m:
            val = m.group(2)
            info["suggestions"] = [
                f"Cannot convert '{val}' to integer",
                "The string must contain only digits",
                "Check the input value before converting",
            ]
            return

        m = re.search(r"could not convert string to float: '(.*)'", msg)
        if m:
            val = m.group(1)
            info["suggestions"] = [
                f"Cannot convert '{val}' to float",
                "Use a valid number format (e.g. '3.14')",
            ]
            return

        if "not enough values to unpack" in msg:
            info["suggestions"] = [
                "Not enough values to unpack",
                "The right side has fewer elements than the left side expects",
                "Check the lengths of both sides of the assignment",
            ]
            return

        if "too many values to unpack" in msg:
            info["suggestions"] = [
                "Too many values to unpack",
                "The right side has more elements than the left side expects",
            ]
            return

        info["suggestions"] = [
            "The value is not valid for this operation",
            "Check that all inputs match the expected format",
        ]
