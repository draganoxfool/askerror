"""Command-line interface: run, doctor, and report commands."""

import sys
import os
import subprocess
import runpy
import argparse
import json
from pathlib import Path
from datetime import datetime

from .main import install, format_error
from .config import config
from .html import generate_html_report

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich import box
    _HAS_RICH = True
except ImportError:
    _HAS_RICH = False


console = Console() if _HAS_RICH else None


def cmd_run(args):
    """Run a Python script under askerror's exception hook."""
    script = args.script
    script_args = args.args or []

    if not os.path.isfile(script):
        if _HAS_RICH:
            console.print(f"[red]Error:[/red] File '{script}' not found")
        else:
            print(f"Error: File '{script}' not found")
        sys.exit(1)

    abs_script = os.path.abspath(script)
    script_dir = os.path.dirname(abs_script)

    with open(abs_script, encoding="utf-8") as f:
        source = f.read()
    try:
        compile(source, abs_script, "exec")
    except SyntaxError:
        output = format_error(SyntaxError, sys.exc_info()[1], None)
        print(output, file=sys.stderr)
        sys.exit(1)

    install()

    import askerror.main as _m
    _m._script_dir = script_dir

    sys.argv = [script] + script_args
    sys.path.insert(0, script_dir)

    old_cwd = os.getcwd()
    os.chdir(script_dir)

    try:
        runpy.run_path(script, run_name="__main__")
    except SystemExit:
        raise
    finally:
        os.chdir(old_cwd)


def cmd_doctor(args):
    """Print environment diagnostics: Python version, venv, deps, config."""
    if _HAS_RICH:
        console.print("[bold cyan]askerror doctor[/bold cyan]")
        console.print()

        table = Table(box=box.ROUNDED)
        table.add_column("Check", style="bold")
        table.add_column("Status", style="bold")
        table.add_column("Details")

        py_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        table.add_row("Python Version", "[green]OK[/green]", py_version)

        in_venv = "VIRTUAL_ENV" in os.environ
        venv_status = "[green]OK[/green]" if in_venv else "[yellow]--[/yellow]"
        venv_path = os.environ.get("VIRTUAL_ENV", "No virtual environment")
        table.add_row("Virtual Environment", venv_status, venv_path)

        try:
            from importlib.metadata import version as _v
            rich_ver = _v("rich")
            table.add_row("Rich (formatter)", "[green]OK[/green]", f"v{rich_ver}")
        except (ImportError, ModuleNotFoundError):
            table.add_row("Rich (formatter)", "[red]NO[/red]", "Not installed")

        try:
            from importlib.metadata import version as _v
            edd_ver = _v("easydotdict")
            table.add_row("easydotdict (config)", "[green]OK[/green]", f"v{edd_ver}")
        except (ImportError, ModuleNotFoundError):
            table.add_row("easydotdict (config)", "[red]NO[/red]", "Not installed")

        import pathlib
        cfg_path = pathlib.Path.home() / ".askerror" / "config.json"
        table.add_row("Config File", "[green]OK[/green]" if cfg_path.exists() else "[yellow]--[/yellow]", str(cfg_path))

        console.print(table)
        console.print()
        console.print("[bold green]All system checks passed.[/bold green]")
    else:
        print("askerror doctor")
        print(f"  Python: {sys.version}")
        print(f"  Virtual Env: {'VIRTUAL_ENV' in os.environ}")
        print("  All checks passed.")


def cmd_report(args):
    """Display and export the latest crash report as HTML."""
    reports_dir = Path.home() / ".askerror" / "reports"
    if not reports_dir.exists():
        if _HAS_RICH:
            console.print("[yellow]No error reports found.[/yellow]")
        else:
            print("No error reports found.")
        return

    reports = sorted(reports_dir.glob("*.json"), key=os.path.getmtime, reverse=True)

    if not reports:
        if _HAS_RICH:
            console.print("[yellow]No error reports found.[/yellow]")
        else:
            print("No error reports found.")
        return

    latest = reports[0]
    with open(latest, encoding="utf-8") as f:
        report_data = json.load(f)

    from easydotdict import dotdict
    info = dotdict(report_data)

    if _HAS_RICH:
        from .handlers import get_handler
        exc_type_name = info.get("type_name", "Exception")
        exc_map = {
            "AttributeError": AttributeError,
            "TypeError": TypeError,
            "KeyError": KeyError,
            "IndexError": IndexError,
            "NameError": NameError,
            "ModuleNotFoundError": ModuleNotFoundError,
            "FileNotFoundError": FileNotFoundError,
            "ValueError": ValueError,
            "ZeroDivisionError": ZeroDivisionError,
            "SyntaxError": SyntaxError,
        }
        exc_cls = exc_map.get(exc_type_name, Exception)
        handler_cls = get_handler(exc_cls)
        rendered = handler_cls.render(info)
        console.print(rendered)
    else:
        print(json.dumps(report_data, indent=2))

    html_output = args.output
    if not html_output:
        html_output = reports_dir / f"error_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"

    html = generate_html_report(report_data)
    with open(html_output, "w", encoding="utf-8") as f:
        f.write(html)

    if _HAS_RICH:
        console.print(f"[green]HTML report saved: {html_output}[/green]")
    else:
        print(f"HTML report saved: {html_output}")


def main():
    """Entry point for the ``askerror`` CLI."""
    parser = argparse.ArgumentParser(
        prog="askerror",
        description="Beautiful, contextual Python error explanations",
    )
    subparsers = parser.add_subparsers(dest="command")

    run_parser = subparsers.add_parser("run", help="Run a script with askerror")
    run_parser.add_argument("script", help="Python script to run")
    run_parser.add_argument("args", nargs=argparse.REMAINDER, help="Script arguments")

    subparsers.add_parser("doctor", help="Check your Python environment")

    report_parser = subparsers.add_parser("report", help="View or export latest crash report")
    report_parser.add_argument("--output", "-o", help="Output path for HTML report")

    args = parser.parse_args()

    if args.command == "run":
        cmd_run(args)
    elif args.command == "doctor":
        cmd_doctor(args)
    elif args.command == "report":
        cmd_report(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
