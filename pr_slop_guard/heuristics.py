from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Finding:
    code: str
    title: str
    detail: str
    weight: int  # points added to risk score


GENERIC_PHRASES: list[tuple[str, int]] = [
    (r"\b(as an ai|i am an ai)\b", 40),
    (r"\b(thank you for (the )?opportunity)\b", 10),
    (r"\b(i (have )?made the following changes)\b", 6),
    (r"\b(this (pull request|pr) (aims to|intends to))\b", 6),
    (r"\b(hope this helps)\b", 6),
    (r"\b(please let me know if you( have)? any questions)\b", 6),
    (r"\b(i apologize for any inconvenience)\b", 8),
]


def read_text(path_or_dash: str) -> str:
    if path_or_dash == "-":
        import sys

        return sys.stdin.read()
    return Path(path_or_dash).read_text(encoding="utf-8", errors="replace")


def iter_lines(text: str) -> Iterable[str]:
    yield from text.splitlines()


def analyze_text(text: str) -> list[Finding]:
    findings: list[Finding] = []

    lowered = text.lower()

    for pattern, w in GENERIC_PHRASES:
        if re.search(pattern, lowered, flags=re.IGNORECASE):
            findings.append(
                Finding(
                    code="GENERIC_PHRASE",
                    title="Generic/boilerplate phrasing",
                    detail=f"Matched pattern: {pattern}",
                    weight=w,
                )
            )

    # Patch-oriented signals
    added = sum(1 for line in iter_lines(text) if line.startswith("+"))
    removed = sum(1 for line in iter_lines(text) if line.startswith("-"))
    if added + removed >= 800:
        findings.append(
            Finding(
                code="LARGE_CHANGE",
                title="Very large change",
                detail=f"~{added} added / {removed} removed lines detected.",
                weight=18,
            )
        )
    elif added + removed >= 300:
        findings.append(
            Finding(
                code="MEDIUM_CHANGE",
                title="Large change",
                detail=f"~{added} added / {removed} removed lines detected.",
                weight=10,
            )
        )

    # Tests present?
    looks_like_patch = any(line.startswith("diff --git") for line in iter_lines(text))
    if looks_like_patch:
        mentions_tests = bool(re.search(r"\b(test|tests|pytest|unittest|spec)\b", lowered))
        touches_test_files = bool(
            re.search(r"\b(test_|tests?/|__tests__|\.spec\.)", lowered)
        )
        if not mentions_tests and not touches_test_files and (added + removed) >= 120:
            findings.append(
                Finding(
                    code="NO_TESTS_SIGNAL",
                    title="Large change but no test signals",
                    detail="Patch looks sizable but doesn’t mention tests or touch test files.",
                    weight=14,
                )
            )

    # Placeholder / TODO
    todo_hits = len(re.findall(r"\b(todo|fixme|placeholder)\b", lowered))
    if todo_hits >= 3:
        findings.append(
            Finding(
                code="MANY_TODOS",
                title="Many TODO/FIXME placeholders",
                detail=f"Found {todo_hits} TODO/FIXME/placeholder markers.",
                weight=8,
            )
        )

    # Suspicious doc-only churn
    doc_lines = sum(
        1
        for line in iter_lines(text)
        if re.search(r"\b(readme\.md|docs/|\.md)\b", line, flags=re.IGNORECASE)
    )
    code_lines = sum(
        1
        for line in iter_lines(text)
        if re.search(r"\b(py|ts|tsx|js|go|rs|java|kt|cpp|c|cs)\b", line)
    )
    if looks_like_patch and doc_lines > 0 and code_lines == 0 and (added + removed) >= 120:
        findings.append(
            Finding(
                code="DOC_ONLY_CHURN",
                title="Doc-only PR with sizable churn",
                detail="Sizable diff but appears to be documentation-only; verify intent.",
                weight=6,
            )
        )

    return findings


def risk_score(findings: list[Finding]) -> int:
    score = sum(f.weight for f in findings)
    return max(0, min(100, score))
