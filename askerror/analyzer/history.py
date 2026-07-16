"""Optional frame-level variable change tracker."""

from easydotdict import dotdict


class VariableTracker:
    """Records variable snapshots across frames for change history."""

    def __init__(self):
        self._snapshots = []

    def snapshot(self, frame):
        """Capture a snapshot of local variables from *frame*."""
        vars_copy = {}
        for name, value in frame.f_locals.items():
            if name.startswith("__"):
                continue
            try:
                vars_copy[name] = repr(value)[:200]
            except Exception:
                vars_copy[name] = "<unprintable>"
        self._snapshots.append(dotdict({
            "filename": frame.f_code.co_filename,
            "lineno": frame.f_lineno,
            "function": frame.f_code.co_name,
            "vars": vars_copy,
        }))

    def get_history(self, var_name):
        """Return all snapshots where *var_name* was recorded."""
        history = []
        for snap in self._snapshots:
            if var_name in snap.vars:
                history.append(dotdict({
                    "filename": snap.filename,
                    "lineno": snap.lineno,
                    "value": snap.vars[var_name],
                }))
        return history

    def clear(self):
        """Remove all recorded snapshots."""
        self._snapshots.clear()


_tracker = VariableTracker()


def track_frame(frame):
    """Convenience: snapshot a frame using the global tracker."""
    _tracker.snapshot(frame)


def get_var_history(name):
    """Convenience: retrieve history for *name* from the global tracker."""
    return _tracker.get_history(name)
