"""CAO is the execution entry point; verification stays a separate action."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import os
import shutil
import subprocess
import sys

from controlmesh import __version__


def _launch_cao(arguments: Sequence[str]) -> int:
    executable = os.environ.get("CONTROL_MESH_CAO_BIN") or shutil.which("cao")
    if not executable:
        print("CAO not found. Install it with integrations/cao/bootstrap.sh or set CONTROL_MESH_CAO_BIN.", file=sys.stderr)
        return 127
    try:
        return subprocess.run([executable, *arguments], check=False).returncode
    except OSError as error:
        print(f"Cannot execute CAO: {error}", file=sys.stderr)
        return 127


def main(argv: Sequence[str] | None = None) -> int:
    arguments = list(sys.argv[1:] if argv is None else argv)
    if not arguments:
        return _launch_cao(["--help"])
    if arguments[0] == "cao":
        return _launch_cao(arguments[1:] or ["--help"])
    parser = argparse.ArgumentParser(
        prog="cm",
        description="CAO workspace with optional, independent result verification.",
        epilog="No arguments: show CAO help. Use 'cm cao' to forward arguments to CAO.",
    )
    parser.add_argument("--version", action="version", version=f"ControlMesh {__version__}")
    commands = parser.add_subparsers(dest="command", metavar="COMMAND")
    commands.add_parser("cao", add_help=False, help="Forward arguments to the installed CAO CLI")
    commands.add_parser("verify", add_help=False, help="Check existing results and optional remote delivery")
    commands.add_parser("run", add_help=False, help="Compatibility: execute one external command and verify")
    commands.add_parser("workflow", add_help=False, help="Compatibility: explicit SpecMesh handoff")
    commands.add_parser("closeout", add_help=False, help="Compatibility: explicit Markdown reference sync")
    options, remaining = parser.parse_known_args(arguments)
    if options.command is None:
        if remaining:
            parser.error(f"unrecognized arguments: {' '.join(remaining)}")
        parser.print_help()
        return 0
    if options.command == "verify":
        from controlmesh.verify import main as run
    elif options.command == "run":
        from controlmesh.execution import main as run
    elif options.command == "workflow":
        from controlmesh.workflow import main as run
    else:
        from controlmesh.closeout import main as run
    return run(remaining)


if __name__ == "__main__":
    raise SystemExit(main())
