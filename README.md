# PR Slop Guard

Trend (Feb 2026): maintainers reporting a wave of low-quality, AI-generated pull requests (“AI slop”), and platforms adding mitigations.

PR Slop Guard is a tiny CLI that:
- scores PR text/patches with **lightweight heuristics** (no model/API required)
- explains *why* it flagged something
- generates a **maintainer reply template** (polite, specific, and action-oriented)

## Quickstart

### Install (dev)

```bash
python -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e .
```

### Analyze a PR patch or text

```bash
prslopguard analyze path/to/pr.patch
# or
cat pr.patch | prslopguard analyze -
```

### Generate a reply template

```bash
prslopguard reply path/to/pr.patch
```

## Commands

- `prslopguard analyze <PATH|->` — outputs a score (0–100) + reasons
- `prslopguard reply <PATH|->` — outputs a maintainer comment template based on findings

## Heuristics (high level)

Signals include:
- generic / overly-polished phrases common in AI-written PR descriptions
- “large change, no tests” indicators
- suspicious code patterns (e.g., unused imports, placeholder TODOs)
- excessive churn in docs without corresponding code/tests

## Test

```bash
pip install -U pytest ruff
ruff check .
pytest
```

## Scope cuts

This project deliberately does **not**:
- call LLM APIs
- auto-label PRs on GitHub / run as an Action (could be added later)
- make acceptance decisions; it only provides a *risk score + guidance*
