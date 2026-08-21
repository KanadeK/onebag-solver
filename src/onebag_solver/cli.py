from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from onebag_solver import __version__
from onebag_solver.render import render_json, render_markdown
from onebag_solver.schema import InputError, load_trip
from onebag_solver.solver import NoSolutionError, solve_trip

EXIT_INPUT_ERROR = 2
EXIT_NO_SOLUTION = 3


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="onebag-solver",
        description=(
            "Find the lightest feasible travel wardrobe under weight, volume, "
            "daily-role, tag, wear, and laundry constraints."
        ),
        allow_abbrev=False,
    )
    parser.add_argument(
        "--version", action="version", version=f"%(prog)s {__version__}"
    )
    commands = parser.add_subparsers(dest="command", required=True)

    check_parser = commands.add_parser(
        "check", help="validate an input file without solving it"
    )
    check_parser.add_argument("input", help="path to a v1 trip JSON file")

    solve_parser = commands.add_parser(
        "solve", help="solve a trip and emit a complete packing plan"
    )
    solve_parser.add_argument("input", help="path to a v1 trip JSON file")
    solve_parser.add_argument(
        "--format",
        choices=("markdown", "json"),
        default="markdown",
        help="output format (default: markdown)",
    )
    solve_parser.add_argument(
        "--output", help="write the plan to this path instead of standard output"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        trip = load_trip(args.input)
        if args.command == "check":
            print(
                f"OK: {trip.name} "
                f"({len(trip.days)} {_plural(len(trip.days), 'day')}, "
                f"{len(trip.wardrobe)} "
                f"{_plural(len(trip.wardrobe), 'wardrobe candidate')}, "
                f"{len(trip.fixed_items)} "
                f"{_plural(len(trip.fixed_items), 'fixed item')})"
            )
            return 0

        plan = solve_trip(trip)
        output = render_json(plan) if args.format == "json" else render_markdown(plan)
        if args.output:
            try:
                Path(args.output).write_text(output, encoding="utf-8", newline="\n")
            except OSError as error:
                print(
                    f"invalid output: cannot write {args.output}: {error}",
                    file=sys.stderr,
                )
                return EXIT_INPUT_ERROR
        else:
            sys.stdout.write(output)
        return 0
    except InputError as error:
        print(f"invalid input: {error}", file=sys.stderr)
        return EXIT_INPUT_ERROR
    except NoSolutionError as error:
        print(f"no feasible plan: {error}", file=sys.stderr)
        return EXIT_NO_SOLUTION


def _plural(count: int, singular: str) -> str:
    return singular if count == 1 else f"{singular}s"
