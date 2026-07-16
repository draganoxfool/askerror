"""Base handler with shared rendering logic and section builders."""

import os

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich import box

from easydotdict import dotdict


class BaseHandler:
    """Fallback handler for any exception without a dedicated handler.

    Subclasses override :meth:`enrich` to add type-specific context
    and can customise sections by overriding ``_*_section`` methods.
    """

    exc_types = (Exception,)

    def enrich(self, info: dotdict):
        """Add handler-specific context to *info* (mutates in place)."""
        pass

    def _relpath(self, filename: str) -> str:
        try:
            return os.path.relpath(filename)
        except ValueError:
            return filename

    def _suggestion_section(self, info: dotdict) -> list:
        items = []
        suggestions = info.get("suggestions") or []
        if suggestions:
            items.append(Text("\nSuggestion", style="bold yellow"))
            for s in suggestions:
                items.append(Text(f"  * {s}", style="green"))
        return items

    def _location_section(self, info: dotdict) -> list:
        items = []
        filename = info.get("_error_filename")
        lineno = info.get("_error_lineno")
        source_line = info.get("_error_source_line")
        function = info.get("_error_function")
        if not filename:
            frames = info.get("traceback", {}).get("frames") if info.get("traceback") else []
            if frames:
                last = frames[-1]
                filename = last["filename"]
                lineno = last["lineno"]
                source_line = last.get("source_line")
                function = last.get("function") if last.get("function") != "<module>" else None
        if filename and lineno is not None:
            rel = self._relpath(filename)
            items.append(Text("\nLocation", style="bold blue"))
            items.append(Text(f"  File: {rel}, line {lineno}", style="cyan"))
            if function:
                items.append(Text(f"  In: {function}", style="cyan"))
            if source_line:
                items.append(Text(f"  Code: {source_line}", style="white"))
        return items

    def _chain_section(self, info: dotdict) -> list:
        items = []
        if info.get("_error_filename"):
            return items
        import askerror.main as _m
        script_dir = getattr(_m, "_script_dir", None)
        frames = info.get("traceback", {}).get("frames") if info.get("traceback") else []
        askerror_pkg = os.path.dirname(os.path.abspath(_m.__file__))
        user_frames = []
        for f in frames:
            fn = f["filename"]
            if fn.startswith("<frozen ") or fn.startswith("<string>"):
                continue
            if askerror_pkg and fn.startswith(askerror_pkg):
                continue
            if script_dir:
                try:
                    if os.path.commonpath([fn, script_dir]) == script_dir:
                        user_frames.append(f)
                except (ValueError, OSError):
                    pass
            else:
                user_frames.append(f)
        if len(user_frames) > 1:
            items.append(Text("\nCall Chain", style="bold magenta"))
            for i, frame in enumerate(reversed(user_frames[-5:])):
                indent = "  " * i
                label = frame["function"] if frame["function"] != "<module>" else os.path.basename(frame["filename"])
                rel = self._relpath(frame["filename"])
                items.append(Text(f"{indent}-> {label}"))
                items.append(Text(f"{indent}   {rel}:{frame['lineno']}", style="dim"))
        return items

    def _root_cause_section(self, info: dotdict) -> list:
        items = []
        rc = info.get("root_cause")
        if not rc or not rc.get("events"):
            return items
        items.append(Text("\nRoot Cause", style="bold red"))
        subject = rc["subject"]
        attr = rc.get("attribute", "")
        evs = rc["events"]
        for idx, ev in enumerate(evs):
            var = ev.get("var", subject)
            loc = ev.get("location", "")
            src = ev.get("source_line", "")
            status = ev.get("status", "")
            if status == "error_site":
                items.append(Text(f"  Called .{attr} on {var} at {loc}", style="red"))
                if src:
                    items.append(Text(f"    └ {src}", style="dim"))
            elif status == "became_none":
                items.append(Text(f"  {var} became None at {loc}", style="yellow"))
                if src:
                    items.append(Text(f"    └ {src}", style="dim"))
            elif status == "has_value":
                val = ev.get("value", "?")
                items.append(Text(f"  {var} = {val} at {loc}", style="green"))
                if src:
                    items.append(Text(f"    └ {src}", style="dim"))
        if evs and evs[-1]["status"] == "became_none":
            items.append(Text(f"  → This None caused the error", style="red dim"))
        return items

    def render(self, info: dotdict) -> str:
        """Render the full diagnostic panel as a rich-formatted string."""
        console = Console(width=88, force_terminal=True)
        buf = []

        type_name = info["type_name"]
        message = info["message"]

        header = Text(f"X {type_name}", style="bold red")
        buf.append(header)
        buf.append(Text(f"\n{message}", style="white"))

        buf.extend(self._location_section(info))
        buf.extend(self._root_cause_section(info))
        buf.extend(self._chain_section(info))
        buf.extend(self._suggestion_section(info))

        doc_url = f"https://docs.python.org/3/library/exceptions.html#{type_name.lower()}"
        buf.append(Text("\nDocumentation", style="bold cyan"))
        buf.append(Text(f"  {doc_url}", style="dim"))

        panel = Panel(
            Text("\n").join(buf),
            box=box.ROUNDED,
            border_style="red",
            width=80,
        )

        with console.capture() as capture:
            console.print(panel)
        return capture.get()
