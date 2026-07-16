"""Fallback suggestion generation when no handler-specific suggestions exist."""

from easydotdict import dotdict


def generate_suggestions(info: dotdict) -> list:
    """Return suggestions from info, or a generic fallback if empty."""
    suggestions = info.get("suggestions")
    if suggestions and len(suggestions) > 0:
        return suggestions

    type_name = info.get("type_name", "Exception")
    return [
        f"An unhandled {type_name} occurred",
        "Check the traceback to trace where it started",
    ]
