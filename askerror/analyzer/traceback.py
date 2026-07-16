"""Parse a traceback object into structured frame data."""

import linecache

from easydotdict import dotdict

from .variables import extract_variables, safe_repr


def parse_traceback(exc_tb):
    """Walk a traceback and return structured frame information.

    Each frame includes filename, line number, function name,
    source line, local variables, and display-ready variable reprs.

    Returns a dotdict with a ``frames`` list, or ``None`` if
    *exc_tb* is ``None``.
    """
    if exc_tb is None:
        return None

    frames = []
    tb = exc_tb
    while tb:
        frame = tb.tb_frame
        lineno = tb.tb_lineno
        filename = frame.f_code.co_filename
        function = frame.f_code.co_name

        source_line = ""
        try:
            line = linecache.getline(filename, lineno, frame.f_globals)
            if line:
                source_line = line.rstrip("\n").rstrip("\r")
        except Exception:
            pass

        frame_vars = extract_variables(frame)

        vars_display = {}
        for name, val in frame_vars.items():
            vars_display[name] = safe_repr(val)

        frames.append(dotdict({
            "filename": filename,
            "lineno": lineno,
            "function": function,
            "source_line": source_line,
            "vars": frame_vars,
            "vars_display": vars_display,
        }))
        tb = tb.tb_next

    if not frames:
        return None

    return dotdict({
        "frames": frames,
    })
