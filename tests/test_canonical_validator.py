"""Unit tests for Canonical Validator and Conflict Audit Reporting.

Tests that scripts/canonical_validator.py detects conflicting claims
and produces out/<target-slug>/runtime/canonical-conflict-report.yaml
conforming to specs/005-canonical-record-integration/contracts/canonical-conflict-report-contract.yaml.
"""

from pathlib import Path
import subprocess
import sys
import tempfile
import yaml
import pytest

from src.scripts.canonical_validator import detect_conflicts_in_text, generate_conflict_audit_report


def test_detect_conflicts_in_text_captures_discrepancies():
    sample_text = """
# Secondary CV
- Education: MSc, Federal University of Rio de Janeiro (2000)
- Role: Head of Enterprise Architecture & Digital Evolution at BBC Studios
- Period: WPP Media (2022 – Present)
- Achievement: Established and led the enterprise architecture governance function
"""
    conflicts = detect_conflicts_in_text(sample_text, source_file="secondary_cv.md")
    assert len(conflicts) >= 4

    field_types = [c["field_type"] for c in conflicts]
    assert "degree_level" in field_types
    assert "formal_title" in field_types
    assert "dates" in field_types
    assert "claim_strength" in field_types

    for c in conflicts:
        assert c["action_taken"] == "canonical_override"
        assert c["severity"] in ["high", "medium", "low"]
        assert c["canonical_fact"]


def test_generate_conflict_audit_report_writes_conforming_yaml(tmp_path):
    # Create mock source file
    src_file = tmp_path / "legacy_resume.md"
    src_file.write_text(
        "Alexandre Franco\nMSc, Federal University of Rio de Janeiro\nHead of Enterprise Architecture at BBC",
        encoding="utf-8"
    )

    out_report = tmp_path / "out" / "test-slug" / "runtime" / "canonical-conflict-report.yaml"
    report = generate_conflict_audit_report(
        target_slug="test-slug",
        source_paths=[str(src_file)],
        output_path=str(out_report)
    )

    assert out_report.exists()
    assert report["target_slug"] == "test-slug"
    assert report["total_conflicts"] >= 2
    assert "evaluated_at" in report
    assert isinstance(report["conflicts"], list)

    with open(out_report, "r", encoding="utf-8") as f:
        loaded = yaml.safe_load(f)
    assert loaded["total_conflicts"] == report["total_conflicts"]


def test_detect_conflicts_does_not_false_positive_across_unrelated_sections():
    sample_text = """
## Executive Summary
Advisor who delivered Agentic AI prototypes at WPP Media and Enterprise Architecture at BBC Studios after BAT.

## Earlier Projects
### Alpha Programme
*2022 – 2024*

### Beta Programme
*2020 – 2022*

### Gamma Programme
*2016 – 2020*
"""
    conflicts = detect_conflicts_in_text(sample_text, source_file="resume.md")
    date_conflicts = [c for c in conflicts if c["field_type"] == "dates"]
    assert date_conflicts == []


def test_detect_conflicts_still_catches_multiline_heading_dates():
    sample_text = """
### British American Tobacco — London, UK
**Enterprise Architect** | *2016 – 2020*

### WPP Media
**Director**
*2022 – Present*
"""
    conflicts = detect_conflicts_in_text(sample_text, source_file="resume.md")
    claims = [c["conflicting_claim"] for c in conflicts]
    assert any("BAT" in cl and "2016" in cl for cl in claims)
    assert any("WPP" in cl and "2022" in cl for cl in claims)


@pytest.mark.parametrize("bad_slug", ["../escape", "bad/slug", ".hidden", "space slug", ""])
def test_generate_conflict_audit_report_rejects_traversal_slug(bad_slug):
    with pytest.raises(ValueError):
        generate_conflict_audit_report(bad_slug)


def test_canonical_validator_cli_strict_exits_nonzero_on_conflicts(tmp_path):
    bad_file = tmp_path / "bad.md"
    bad_file.write_text("MSc, Federal University of Rio de Janeiro", encoding="utf-8")
    out_file = tmp_path / "canonical-conflict-report.yaml"

    non_strict = subprocess.run(
        [
            sys.executable,
            "src/scripts/canonical_validator.py",
            "--source",
            str(bad_file),
            "--output",
            str(out_file),
            "test-slug",
        ],
        capture_output=True,
        text=True,
    )
    assert non_strict.returncode == 0
    assert out_file.exists()

    strict = subprocess.run(
        [
            sys.executable,
            "src/scripts/canonical_validator.py",
            "--strict",
            "--source",
            str(bad_file),
            "--output",
            str(out_file),
            "test-slug",
        ],
        capture_output=True,
        text=True,
    )
    assert strict.returncode == 1
