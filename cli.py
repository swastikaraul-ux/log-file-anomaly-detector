"""Command-line interface for the Log File Anomaly Detector."""

import argparse
import json
from pathlib import Path
import sys

from .analyzer import analyze_text, format_text_report


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find and count ERROR and CRITICAL tags in a log file."
    )
    parser.add_argument("file", type=Path, help="Path to the UTF-8 log file")
    parser.add_argument(
        "--format", choices=("text", "json"), default="text",
        help="Report format (default: text)",
    )
    parser.add_argument(
        "--output", type=Path,
        help="Optional path to save the report; prints to the console if omitted",
    )
    return parser


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    try:
        content = args.file.read_text(encoding="utf-8")
    except FileNotFoundError:
        print("Error: file not found: {}".format(args.file), file=sys.stderr)
        return 2
    except UnicodeDecodeError:
        print("Error: file is not valid UTF-8: {}".format(args.file), file=sys.stderr)
        return 2
    except OSError as exc:
        print("Error reading file: {}".format(exc), file=sys.stderr)
        return 2

    result = analyze_text(content)
    if args.format == "json":
        report = json.dumps(
            {"file": str(args.file), **result.to_dict()},
            indent=2,
            ensure_ascii=False,
        )
    else:
        report = format_text_report(result, str(args.file))

    if args.output:
        try:
            args.output.write_text(report + "\n", encoding="utf-8")
        except OSError as exc:
            print("Error writing report: {}".format(exc), file=sys.stderr)
            return 2
        print("Report saved to {}".format(args.output))
    else:
        print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
