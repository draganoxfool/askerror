"""Handler for FileNotFoundError — nearby files listing."""

from pathlib import Path

from .base import BaseHandler
from easydotdict import dotdict


class FileNotFoundErrorHandler(BaseHandler):
    exc_types = (FileNotFoundError,)

    def enrich(self, info: dotdict):
        msg = info["message"]
        filename = None
        for part in msg.split():
            if part.endswith("'") and part.startswith("'"):
                filename = part.strip("'")
                break
            if "/" in part or "\\" in part:
                fn = part.strip("'\".")
                if fn:
                    filename = fn

        info["filename"] = filename
        cwd = Path.cwd()
        suggestions = [f"Could not find: {filename or 'unknown'}"]

        if filename:
            p = Path(filename)
            if not p.is_absolute():
                p = cwd / p
            suggestions.append(f"Looked in: {p.parent}")

            nearby = []
            try:
                for f in p.parent.iterdir():
                    if f.suffix in (".csv", ".json", ".txt", ".py", ".yaml", ".yml", ".toml", ".ini", ".cfg"):
                        nearby.append(f.name)
            except OSError:
                pass
            if nearby:
                suggestions.append(f"Nearby files: {', '.join(nearby[:8])}")

        suggestions.append(f"Current Directory: {cwd}")
        info["suggestions"] = suggestions
