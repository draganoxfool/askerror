"""Error-type handler registry.

Each handler subclass knows how to enrich and render a specific
exception type.  Register new handlers via :func:`register`.
"""

from .attribute import AttributeErrorHandler
from .type_ import TypeErrorHandler
from .key import KeyErrorHandler
from .index import IndexErrorHandler
from .name import NameErrorHandler
from .module import ModuleNotFoundErrorHandler
from .file import FileNotFoundErrorHandler
from .json_error import JSONDecodeErrorHandler
from .value import ValueErrorHandler
from .zero import ZeroDivisionErrorHandler
from .syntax import SyntaxErrorHandler
from .base import BaseHandler


_registry = {}


def register(handler_cls):
    """Register a handler class for its declared exc_types."""

def register(handler_cls):
    for exc_type in handler_cls.exc_types:
        _registry[exc_type] = handler_cls


def get_handler(exc_type):
    """Return a handler instance for *exc_type*, falling back to BaseHandler."""
    for registered_type, handler_cls in _registry.items():
        if issubclass(exc_type, registered_type):
            return handler_cls()
    return BaseHandler()


register(AttributeErrorHandler)
register(TypeErrorHandler)
register(KeyErrorHandler)
register(IndexErrorHandler)
register(NameErrorHandler)
register(ModuleNotFoundErrorHandler)
register(FileNotFoundErrorHandler)
register(JSONDecodeErrorHandler)
register(ValueErrorHandler)
register(ZeroDivisionErrorHandler)
register(SyntaxErrorHandler)

__all__ = ["get_handler", "register"]
