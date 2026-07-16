"""Persistent configuration backed by a JSON file at ~/.askerror/config.json."""

import json
import os
from pathlib import Path

from easydotdict import dotdict


_CONFIG_DIR = Path.home() / ".askerror"
_CONFIG_PATH = _CONFIG_DIR / "config.json"


_defaults = dotdict({
    "theme": "auto",
    "ai": {
        "enabled": False,
        "provider": None,
        "api_key": None,
        "model": None,
    },
    "output": {
        "color": True,
        "html_reports": True,
        "show_variables": True,
        "show_history": True,
        "show_suggestions": True,
    },
    "cli": {
        "python_path": "python",
    },
})


class Config:
    """dotdict-backed persistent configuration.

    Attributes are accessed as attributes or keys and delegate to
    an internal easydotdict.  Changes are written to
    ``~/.askerror/config.json`` via :meth:`save`.
    """

    def __init__(self):
        self._data = dotdict()
        self._data.merge(_defaults)
        self._load()

    def _load(self):
        if _CONFIG_PATH.exists():
            try:
                with open(_CONFIG_PATH, encoding="utf-8") as f:
                    raw = json.load(f)
                self._data.merge(raw)
            except (json.JSONDecodeError, OSError):
                pass

    def save(self):
        """Persist current configuration to ``~/.askerror/config.json``."""
        _CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        with open(_CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(self._data.to_dict(), f, indent=2)

    def __getattr__(self, key):
        return getattr(self._data, key)

    def __setattr__(self, key, value):
        if key.startswith("_"):
            object.__setattr__(self, key, value)
        else:
            self._data[key] = value

    def __getitem__(self, key):
        return self._data[key]

    def __setitem__(self, key, value):
        self._data[key] = value

    def to_dict(self):
        """Return configuration as a plain dict."""
        return self._data.to_dict()

    def reset(self):
        """Restore all values to defaults."""
        self._data = dotdict()
        self._data.merge(_defaults)


config = Config()
