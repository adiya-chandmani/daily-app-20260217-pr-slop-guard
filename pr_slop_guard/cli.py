from __future__ import annotations

import json

import typer
from rich.console import Console
from rich.table import Table

from .heuristics import analyze_text, read_text, risk_score
from .reply_template import build_reply

app = typer.Typer(
    add_completion=False,
    help="Detect likely AI-generated low-signal PRs and generate maintainer replies.",
)
console = Console()


@app.command()
def analyze(
    path: str = typer.Argument(..., help="Path to PR patch/text file, or '-' for stdin."),
    json_out: bool = typer.Option(False, "--json", help="Output JSON."),
) -> None:
    """Analyze a PR patch/text and print risk score + findings."""
    text = read_text(path)
    findings = analyze_text(text)
    score = risk_score(findings)

    if json_out:
        payload = {
            "score": score,
            "findings": [
                {"code": f.code, "title": f.title, "detail": f.detail, "weight": f.weight}
                for f in findings
            ],
        }
        console.print(json.dumps(payload, indent=2, ensure_ascii=False))
        raise typer.Exit(0)

    console.print(f"Risk score: [bold]{score}/100[/bold]")

    if not findings:
        console.print("No findings. (This does not guarantee quality.)")
        raise typer.Exit(0)

    table = Table(title="Findings")
    table.add_column("Code", style="cyan", no_wrap=True)
    table.add_column("Weight", justify="right")
    table.add_column("Title")
    table.add_column("Detail")
    for f in findings:
        table.add_row(f.code, str(f.weight), f.title, f.detail)
    console.print(table)


@app.command()
def reply(
    path: str = typer.Argument(..., help="Path to PR patch/text file, or '-' for stdin."),
    title: bool = typer.Option(True, "--title/--no-title", help="Include a title line."),
) -> None:
    """Generate a maintainer comment template based on analysis."""
    text = read_text(path)
    findings = analyze_text(text)
    r = build_reply(findings)

    if title:
        console.print(f"[bold]{r.title}[/bold]\n")
    console.print(r.body)


@app.command()
def explain() -> None:
    """Explain what the tool does and does not do."""
    console.print(
        "PR Slop Guard uses lightweight heuristics (regex + diff signals) to produce an "
        "informational risk score.\n"
        "It does not call any LLM API and it does not make merge decisions.\n"
        "Use it as a triage helper and to generate consistent maintainer follow-up questions."
    )


if __name__ == "__main__":
    app()
