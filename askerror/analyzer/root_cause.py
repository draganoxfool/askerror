"""Root cause analysis — traces None assignment backwards through frames."""

import re
import os
import linecache


def _relpath(filename):
    try:
        return os.path.relpath(filename)
    except ValueError:
        return filename


def _safe_repr(value):
    try:
        v = repr(value)
        if len(v) > 80:
            v = v[:80] + "..."
        return v
    except Exception:
        return "<unprintable>"


def _extract_subject(source_line, error_type, error_attr=None):
    if error_type == "AttributeError":
        clean = source_line.strip()
        attr_pat = re.escape(error_attr) if error_attr else r'\w+'
        m = re.search(r'([A-Za-z_][A-Za-z0-9_]*)\s*\.\s*' + attr_pat, clean)
        if m:
            return m.group(1)
    return None


def _find_assignment(filename, lineno, var_name):
    for ln in range(lineno - 1, max(0, lineno - 30), -1):
        line = linecache.getline(filename, ln)
        if not line:
            break
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if "=" in stripped:
            lhs = stripped.split("=", 1)[0].strip()
            lhs_clean = lhs.split()[-1] if " " in lhs else lhs
            lhs_clean = lhs_clean.rstrip(":")
            if lhs_clean == var_name:
                return ln, stripped
    return None, None


def _arg_from_call(caller_line, param_name):
    m = re.search(r'\(\s*([^)]+)\s*\)', caller_line)
    if not m:
        return None
    args = [a.strip() for a in m.group(1).split(",")]
    for a in args:
        a_clean = a.split("=")[-1].strip()
        if a_clean == param_name:
            return a_clean
    return None


def explain_root_cause(info):
    """Trace why an AttributeError on NoneType occurred.

    Scans frames backward from the error site to find where the
    subject variable was assigned ``None``.  Returns a dict with
    ``subject`` and ``events``, or ``None`` if the error is not
    an AttributeError on NoneType.
    """
    type_name = info.get("type_name")
    obj_type = info.get("obj_type")

    if type_name != "AttributeError":
        return None
    if obj_type != "NoneType":
        return None

    frames = info.get("traceback", {}).get("frames") if info.get("traceback") else []
    if not frames:
        return None

    error_frame = frames[-1]
    source_line = error_frame.get("source_line", "")
    attr_name = info.get("attr_name", "")
    subject = _extract_subject(source_line, type_name, attr_name)
    if not subject:
        return None

    events = []

    # Check if subject is None in the error frame's vars
    has_none = subject in error_frame["vars"] and error_frame["vars"][subject] is None

    if has_none:
        events.append({
            "location": f"{_relpath(error_frame['filename'])}:{error_frame['lineno']}",
            "source_line": error_frame.get("source_line", ""),
            "var": subject,
            "status": "error_site",
        })
        # Scan backward for assignment
        filename = error_frame["filename"]
        lineno = error_frame["lineno"]
        prev_ln, prev_line = _find_assignment(filename, lineno, subject)
        if prev_ln:
            events.append({
                "location": f"{_relpath(filename)}:{prev_ln}",
                "source_line": prev_line,
                "var": subject,
                "status": "became_none",
            })
    else:
        events.append({
            "location": f"{_relpath(error_frame['filename'])}:{error_frame['lineno']}",
            "source_line": error_frame.get("source_line", ""),
            "var": subject,
            "status": "error_site",
        })
        filename = error_frame["filename"]
        lineno = error_frame["lineno"]
        prev_ln, prev_line = _find_assignment(filename, lineno, subject)
        if prev_ln:
            events.append({
                "location": f"{_relpath(filename)}:{prev_ln}",
                "source_line": prev_line,
                "var": subject,
                "status": "became_none",
            })

    if events:
        result = {"subject": subject, "events": events}
        if attr_name:
            result["attribute"] = attr_name
        return result

    return None
