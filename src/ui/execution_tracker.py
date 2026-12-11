"""Streamlit status panel for live and historical query stages."""

import streamlit as st


def _stage_lines(stages):
    lines = []
    for name, status, duration in stages:
        timing = f" · {duration * 1000:,.1f} ms" if duration is not None else ""
        lines.append(f"- **{name}** · {status}{timing}")
    return "\n".join(lines)


def _completed_status(success):
    return ("Execution complete", "complete") if success else ("Execution failed", "error")


class ExecutionTracker:
    """Receive stage events during one SQL request."""

    def __init__(self):
        self.stages = []
        self._status = st.status("Executing query…", expanded=True)
        self._details = self._status.empty()

    def update_stage(self, name, status, duration):
        entry = (name, status, duration)
        if duration is None:
            self.stages.append(entry)
        else:
            self.stages[-1] = entry
        self._details.markdown(_stage_lines(self.stages))

    def finish(self, success):
        label, state = _completed_status(success)
        self._status.update(label=label, state=state, expanded=False)


def render_saved_execution(stages, success):
    """Render the measured stages again when chat history is restored."""
    label, state = _completed_status(success)
    status = st.status(label, state=state, expanded=False)
    status.markdown(_stage_lines(stages))
