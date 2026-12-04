# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp==4.2.6"]
# ///
"""MCP App and operator tools for an existing local CAO server."""

import os
import re
from pathlib import Path
from typing import Literal

from fastmcp import FastMCP
from fastmcp.tools import ToolResult

from cao_api import Cao, CaoError

URI = "ui://controlmesh-cao-swarm/panel.html"
PANEL = Path(__file__).resolve().parent / "ui" / "dist" / "panel.html"
READ_ONLY = {"readOnlyHint": True, "openWorldHint": False}
APP_ONLY = {"ui": {"visibility": ["app"]}}
IDENTIFIER = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}")
ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)")
mcp = FastMCP("controlmesh-cao-swarm")


def operator():
    if os.environ.get("CAO_TERMINAL_ID"):
        raise CaoError("Use CAO's in-session tools from a CAO-managed terminal.")
    return Cao()


def identifier(value):
    if not IDENTIFIER.fullmatch(value):
        raise CaoError("Use letters, numbers, underscores or hyphens for CAO IDs and names.", 400)
    return value


def result(message, *, ok=True, **data):
    return ToolResult(content=message, structured_content={"ok": ok, "message": message, **data})


def status():
    url = None
    try:
        cao = operator()
        url = cao.url
        health = cao.health()
    except CaoError as exc:
        return result(str(exc), ok=False, running=False, url=url)

    warnings = []
    profiles = None
    sessions = None
    try:
        profiles = cao.request("GET", "/agents/profiles")
    except CaoError as exc:
        warnings.append(f"Profiles: {exc}")
    try:
        sessions = cao.request("GET", "/sessions")
        for session in sessions:
            session["terminals"] = None
            try:
                detail = cao.request("GET", f"/sessions/{identifier(session['id'])}")
                session["terminals"] = detail["terminals"]
            except CaoError as exc:
                warnings.append(f"{session['id']}: {exc}")
    except CaoError as exc:
        warnings.append(f"Sessions: {exc}")
    summary = f"CAO {health.get('version', '')} at {cao.url}"
    if profiles is not None:
        summary += "\nProfiles: " + (", ".join(profile["name"] for profile in profiles) or "(none)")
    if sessions is not None:
        summary += "\nSessions: " + (", ".join(session["id"] for session in sessions) or "(none)")
    if warnings:
        summary += "\n" + "\n".join(warnings)
    return result(summary, ok=not warnings, running=True, url=url, version=health.get("version"),
                  backend=health.get("terminal_backend"), profiles=profiles, sessions=sessions,
                  warnings=warnings)


@mcp.resource(URI, mime_type="text/html;profile=mcp-app")
def cao_swarm_panel() -> str:
    if PANEL.is_file():
        return PANEL.read_text(encoding="utf-8")
    return "<p>Run npm --prefix ui ci and npm --prefix ui run build to build the CAO panel.</p>"


@mcp.tool(
    annotations=READ_ONLY,
    meta={
        "ui": {"resourceUri": URI},
        "com.google.antigravity/ui": {
            "entrypoints": [
                {"type": "aux_pane", "title": "ControlMesh CAO"},
                {"type": "global", "title": "ControlMesh CAO"},
            ],
        },
    },
)
def open_controlmesh_cao() -> ToolResult:
    """Open the CAO team console and read local server, profile and session state."""
    return status()


@mcp.tool(annotations=READ_ONLY)
def cao_status() -> ToolResult:
    """List the local CAO server state, profiles and current sessions and terminals."""
    return status()


def send(cao, terminal_id, message):
    if not message.strip() or len(message.encode("utf-8")) > 4096:
        raise CaoError("Enter a message between 1 and 4096 UTF-8 bytes.", 400)
    return cao.request("POST", f"/terminals/{identifier(terminal_id)}/input",
                       {"message": message}, timeout=30)


def uncertain(error):
    return error.status is None or error.status == 408 or error.status >= 500


@mcp.tool()
def cao_launch_team(
    session_name: str,
    working_directory: str,
    profiles: list[str],
    use_worktree: bool = True,
    initial_task: str = "",
) -> ToolResult:
    """Start one CAO session from explicitly chosen profiles in order. Only send
    the optional initial task to the first terminal after all members start."""
    terminals = []
    name = None
    task_state = "not_sent" if initial_task.strip() else "omitted"
    try:
        if not 1 <= len(profiles) <= 8:
            raise CaoError("Choose one to eight CAO profiles.")
        directory = Path(working_directory).expanduser()
        if not directory.is_absolute() or not directory.is_dir():
            raise CaoError("Use an existing absolute working directory on the CAO host.")
        if len(initial_task.strip().encode("utf-8")) > 4096:
            raise CaoError("Keep the initial task within 4096 UTF-8 bytes.")
        name = identifier("cao-" + session_name.strip().removeprefix("cao-"))
        if name == "cao-":
            raise CaoError("Enter a session name.")
        cao = operator()
        health = cao.health()
        available = {profile["name"] for profile in cao.request("GET", "/agents/profiles")}
        unknown = sorted(set(profiles) - available)
        if unknown:
            raise CaoError(f"Profiles unavailable: {', '.join(unknown)}")
        if any(session["id"] == name for session in cao.request("GET", "/sessions")):
            raise CaoError(f"{name} already exists. Inspect that session or choose a new name.")
    except (OSError, RuntimeError) as exc:
        return result(str(exc), ok=False, state="rejected", session_name=name,
                      terminals=terminals, requested=len(profiles), task_state=task_state)

    timeout = min(300, max(60, 4 * int(health.get("provider_init_timeout", 60)) + 40))
    params = {"working_directory": str(directory), "use_worktree": str(use_worktree).lower()}
    for i, profile in enumerate(profiles):
        path = "/sessions" if i == 0 else f"/sessions/{name}/terminals:operator"
        create = {"session_name": name} if i == 0 else {}
        try:
            terminal = cao.request("POST", path, {**params, **create, "agent_profile": profile},
                                   timeout=timeout)
            terminals.append(terminal)
        except CaoError as exc:
            state = "unknown" if uncertain(exc) else ("partial" if terminals else "failed")
            return result(f"{name}: {profile}: {exc}. Inspect CAO before another launch.",
                          ok=False, state=state, session_name=name, terminals=terminals,
                          requested=len(profiles), task_state=task_state)

    if initial_task.strip():
        try:
            send(cao, terminals[0]["id"], initial_task.strip())
            task_state = "sent"
        except CaoError as exc:
            task_state = "unknown" if uncertain(exc) else "not_sent"
            return result(f"{name} is ready. Initial task delivery: {exc}",
                          ok=False, state="ready", session_name=name, terminals=terminals,
                          requested=len(profiles), task_state=task_state)
    return result(f"{name}: {len(terminals)} members ready", state="ready", session_name=name,
                  terminals=terminals, requested=len(profiles), task_state=task_state)


@mcp.tool(annotations=READ_ONLY)
def cao_terminal_output(terminal_id: str) -> ToolResult:
    """Read the latest 100 lines from a CAO terminal."""
    try:
        cao = operator()
        cao.health()
        data = cao.request("GET", f"/terminals/{identifier(terminal_id)}/output",
                           {"mode": "full"}, timeout=15)
    except CaoError as exc:
        return result(str(exc), ok=False)
    output = "\n".join(ANSI.sub("", data["output"]).rstrip().splitlines()[-100:])
    return result(output or "(empty)", output=output)


@mcp.tool()
def cao_send_input(terminal_id: str, message: str) -> ToolResult:
    """Send one explicit instruction to an existing CAO terminal."""
    try:
        cao = operator()
        cao.health()
    except CaoError as exc:
        return result(str(exc), ok=False, delivery="not_sent")
    try:
        sent = send(cao, terminal_id, message)
    except CaoError as exc:
        return result(str(exc), ok=False, delivery="unknown" if uncertain(exc) else "not_sent")
    return result("Sent to CAO terminal.", delivery="sent", dispatch=sent)


@mcp.tool(meta=APP_ONLY, annotations={"destructiveHint": True, "openWorldHint": False})
def cao_close_target(kind: Literal["session", "terminal"], target_id: str) -> ToolResult:
    """Close the specified CAO session or terminal after confirmation in the panel."""
    try:
        cao = operator()
        cao.health()
        path = f"/{kind}s/{identifier(target_id)}"
        # CAO deletes the target's own tmux windows and handles worktree cleanup.
        cao.request("DELETE", path, timeout=60)
    except CaoError as exc:
        return result(str(exc), ok=False)
    return result(f"Closed {target_id}.")


if __name__ == "__main__":
    mcp.run(show_banner=False)
