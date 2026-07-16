"""Extract local variables from a frame with safe repr."""

from easydotdict import dotdict


_BUILTIN_NAMES = set(dir(__builtins__)) if hasattr(__builtins__, "__dict__") else set(dir(__builtins__))
_MODULE_NAMES = {"__name__", "__doc__", "__package__", "__loader__", "__spec__", "__file__", "__cached__", "__builtins__"}


_MAX_VAL_REPR = 300


def extract_variables(frame):
    """Return a dict of user-relevant local variables from *frame*.

    Filters out builtins, module names, and dunder attributes.
    """
    result = {}
    local_vars = frame.f_locals

    for name, value in local_vars.items():
        if name in _BUILTIN_NAMES or name in _MODULE_NAMES or name.startswith("__"):
            continue
        result[name] = value

    return result


def safe_repr(value):
    """Return repr(value) truncated to _MAX_VAL_REPR characters."""
    try:
        v = repr(value)
        if len(v) > _MAX_VAL_REPR:
            v = v[:_MAX_VAL_REPR] + "..."
        return v
    except Exception:
        return "<unprintable>"
