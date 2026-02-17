from __future__ import annotations

from dataclasses import dataclass

from .heuristics import Finding, risk_score


@dataclass(frozen=True)
class Reply:
    title: str
    body: str


def build_reply(findings: list[Finding]) -> Reply:
    score = risk_score(findings)

    if score >= 45:
        title = "Requesting clarification + tests before review"
        opener = (
            "Thanks for the PR. Before we can review/merge, we need a bit more signal. "
            "Right now this looks like it may be a low-signal / auto-generated change."
        )
    elif score >= 20:
        title = "Small clarifications requested"
        opener = "Thanks for the PR — a couple quick questions before we proceed."
    else:
        title = "Looks good; minor follow-ups"
        opener = "Thanks for the PR! Overall it looks reasonable — a couple small follow-ups."

    bullets: list[str] = []

    # Convert findings into actionable asks
    codes = {f.code for f in findings}
    if "NO_TESTS_SIGNAL" in codes:
        bullets.append(
            "Can you add/describe tests that cover the change? (commands + what you verified)"
        )
    if "LARGE_CHANGE" in codes or "MEDIUM_CHANGE" in codes:
        bullets.append(
            "Can you break this into smaller commits/PRs with a clear rationale per step?"
        )
    if "MANY_TODOS" in codes:
        bullets.append(
            "Please resolve TODO/FIXME placeholders or open tracked issues for them."
        )
    if "DOC_ONLY_CHURN" in codes:
        bullets.append(
            "What is the motivation for the doc-only changes, and what behavior change is intended?"
        )
    if "GENERIC_PHRASE" in codes:
        bullets.append(
            "Please include a concise, concrete explanation of what changed and why "
            "(not boilerplate)."
        )

    if not bullets:
        bullets.append(
            "Can you confirm how you tested this locally (exact commands + output)?"
        )

    body = (
        f"{opener}\n\n"
        f"Heuristic risk score: **{score}/100** (informational).\n\n"
        "Requested follow-ups:\n"
        + "\n".join([f"- {b}" for b in bullets])
        + "\n\n"
        "Once those are addressed, we’ll take another look. Thanks!"
    )

    return Reply(title=title, body=body)
