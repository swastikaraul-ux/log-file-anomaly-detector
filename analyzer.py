"""Functions for detecting ERROR and CRITICAL flags in log text."""

from collections import Counter
from dataclasses import asdict, dataclass
import re
from typing import Dict, List

TAGS = ("ERROR", "CRITICAL")
TAG_PATTERN = re.compile(r"\b(?:ERROR|CRITICAL)\b", re.IGNORECASE)


@dataclass(frozen=True)
class Match:
    """One detected log flag and its one-based location."""

    tag: str
    line: int
    column: int
    context: str


@dataclass
class AnalysisResult:
    """Summary and detailed locations for detected log flags."""

    counts: Dict[str, int]
    total: int
    matches: List[Match]

    def to_dict(self) -> dict:
        """Return a JSON-serializable representation."""
        return {
            "counts": self.counts,
            "total": self.total,
            "matches": [asdict(match) for match in self.matches],
        }


def analyze_text(text: str) -> AnalysisResult:
    """Find standalone ERROR/CRITICAL tags and report their locations.

    Line and column numbers are one-based. Context is the full source line,
    stripped of leading/trailing whitespace.
    """
    counts = Counter({tag: 0 for tag in TAGS})
    matches: List[Match] = []
    line_starts = [0]
    line_starts.extend(index + 1 for index, char in enumerate(text) if char == "\n")

    for found in TAG_PATTERN.finditer(text):
        tag = found.group(0).upper()
        line_index = text.count("\n", 0, found.start())
        line_start = line_starts[line_index]
        column = found.start() - line_start + 1
        line_end = text.find("\n", found.start())
        if line_end == -1:
            line_end = len(text)
        context = text[line_start:line_end].strip()

        counts[tag] += 1
        matches.append(
            Match(tag=tag, line=line_index + 1, column=column, context=context)
        )

    return AnalysisResult(
        counts=dict(counts),
        total=sum(counts.values()),
        matches=matches,
    )


def format_text_report(result: AnalysisResult, source: str = "<text>") -> str:
    """Format an analysis result as a readable console report."""
    lines = [
        "LOG FILE ANOMALY REPORT",
        "File: {}".format(source),
        "-" * 68,
        "ERROR occurrences:    {}".format(result.counts["ERROR"]),
        "CRITICAL occurrences: {}".format(result.counts["CRITICAL"]),
        "Total flags:          {}".format(result.total),
        "",
        "MATCH LOCATIONS",
        "-" * 68,
    ]
    if not result.matches:
        lines.append("No ERROR or CRITICAL flags found.")
    else:
        lines.append("{:<8} {:<8} {:<10} {}".format("Line", "Column", "Tag", "Context"))
        for match in result.matches:
            lines.append(
                "{:<8} {:<8} {:<10} {}".format(
                    match.line, match.column, match.tag, match.context
                )
            )
    return "\n".join(lines)
