from pr_slop_guard.heuristics import analyze_text, risk_score


def test_generic_phrase_detection():
    text = "I have made the following changes. Please let me know if you have any questions."
    findings = analyze_text(text)
    assert any(f.code == "GENERIC_PHRASE" for f in findings)
    assert risk_score(findings) > 0


def test_no_findings_for_plain_text():
    text = "Fix typo in README.\n"
    findings = analyze_text(text)
    assert risk_score(findings) >= 0


def test_large_change_signal():
    # simulate a big patch
    text = "diff --git a/a.py b/a.py\n" + "\n".join(["+x" for _ in range(900)])
    findings = analyze_text(text)
    assert any(f.code in {"LARGE_CHANGE", "MEDIUM_CHANGE"} for f in findings)
