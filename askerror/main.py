"""Core exception hook, formatter, and @explain decorator."""

import sys
from functools import wraps

from easydotdict import dotdict

from .handlers import get_handler
from .analyzer.traceback import parse_traceback
from .analyzer.suggestions import generate_suggestions
from .analyzer.root_cause import explain_root_cause


def format_error(exc_type, exc_value, exc_tb):
    """Format an exception into a rich diagnostic string.

    Parses the traceback, enriches with handler-specific context,
    generates suggestions and root cause analysis, then renders
    the output through the appropriate error handler.

    Args:
        exc_type: The exception class.
        exc_value: The exception instance.
        exc_tb: The traceback object.

    Returns:
        A formatted string (rich markup when available).
    """
    info = dotdict({
        "type": exc_type,
        "type_name": exc_type.__name__,
        "value": exc_value,
        "message": str(exc_value),
        "traceback": parse_traceback(exc_tb),
        "frames": [],
    })

    handler = get_handler(exc_type)
    handler.enrich(info)

    info["suggestions"] = generate_suggestions(info)
    info["root_cause"] = explain_root_cause(info)

    return handler.render(info)


def askerror_excepthook(exc_type, exc_value, exc_tb):
    """Custom sys.excepthook that prints formatted error output to stderr.

    Passes KeyboardInterrupt through to the original hook unchanged.
    Falls back to the default hook if formatting itself fails.
    """
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_tb)
        return

    try:
        output = format_error(exc_type, exc_value, exc_tb)
        print(output, file=sys.stderr)
    except Exception:
        sys.__excepthook__(exc_type, exc_value, exc_tb)


def install():
    """Install askerror as the global exception hook.

    After calling this, every unhandled exception will be
    formatted through askerror's diagnostic pipeline.
    """
    sys.excepthook = askerror_excepthook


def explain(func):
    """Decorator that wraps a function with askerror error handling.

    If the decorated function raises an exception, the formatted
    error is printed to stderr and the process exits with code 1.

    Usage::

        @explain
        def my_func():
            ...
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception:
            exc_type, exc_value, exc_tb = sys.exc_info()
            askerror_excepthook(exc_type, exc_value, exc_tb)
            sys.exit(1)
    return wrapper
