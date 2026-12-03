"""Command-line interface for IronSleuth."""

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from ironsleuth.ingestion.archive import ArchiveInspectionError
from ironsleuth.ingestion.service import inspect_apk
from ironsleuth.ingestion.validator import InputValidationError


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="ironsleuth",
        description="Learn about an Android application package (APK).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    info_parser = subparsers.add_parser(
        "info",
        help="validate an APK and display basic archive information",
    )
    info_parser.add_argument("apk", type=Path, help="path to the APK file")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the CLI and return a process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "info":
        try:
            result = inspect_apk(args.apk)
        except (InputValidationError, ArchiveInspectionError, OSError) as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2

        print(json.dumps(result.to_dict(), indent=2))
        return 0

    parser.error("unsupported command")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
