# tests/test_career_evidence_integrity.py
"""Automated test suite for Career History Evidence Integrity (P0 Refinement)."""

import os
import pytest
from src.scripts.employment_validator import (
    load_canonical_employment_records,
    validate_employment_history,
)


def test_canonical_employment_records_exist_and_valid():
    """Verify out/okf/employment-records.yaml exists and contains mandatory fields."""
    records = load_canonical_employment_records("out/okf/employment-records.yaml")
    assert len(records) >= 3

    employers = [r["employer"] for r in records]
    assert "WPP Media" in employers
    assert "BBC Studios" in employers

    wpp = next(r for r in records if r["employer"] == "WPP Media")
    assert wpp["start_date"] == "Dec 2025"
    assert wpp["end_date"] == "Jul 2026"
    assert "Agentic AI" in wpp["title"]


def test_employment_validator_passes_on_valid_canonical_projection():
    """Verify validator passes on a valid resume projection matching canonical evidence."""
    valid_content = """
# ALEXANDRE DE VASCONCELOS FRANCO
Enterprise Architect | Architecture Governance | AI Transformation

## PROFESSIONAL EXPERIENCE

### Mostelli — London, UK
**Enterprise Architect | AI Transformation Advisor** | *Jul 2026 – Present*
* Advising enterprise clients on AI transformation and architecture governance.

### WPP Media — London, UK
**Senior Director, System Architect – Agentic AI** | *Dec 2025 – Jul 2026*
* Defined architecture strategy for Prototyping & Innovation Agentic AI.

### BBC Studios — London, UK
**Lead Enterprise Architect** | *Oct 2021 – Nov 2025*
* Led the redesign of the Enterprise Architecture operating model.

### British American Tobacco — London, UK
**Enterprise Architect & Global Solution Architect** | *2011 – 2021*
* Established enterprise architecture governance.
"""
    result = validate_employment_history(valid_content)
    assert result["status"] == "PASS"
    assert len(result["violations"]) == 0


def test_employment_validator_rejects_fabricated_wpp_date_2022():
    """Verify validator flags fabricated WPP start date (2022 - Present instead of Dec 2025 - Present)."""
    invalid_content = """
### WPP Media — London, UK
**Enterprise Architect & AI Practice Lead** | *2022 – Present*
* Defined architecture strategy.
"""
    result = validate_employment_history(invalid_content)
    assert result["status"] == "FAIL"
    assert any("WPP" in v.get("reason", "") or "WPP" in v.get("employer", "") for v in result["violations"])


def test_employment_validator_rejects_fabricated_bbc_dates_2020_2022():
    """Verify validator flags fabricated BBC Studios period (2020 - 2022 instead of Nov 2021 - Nov 2025)."""
    invalid_content = """
### BBC Studios — London, UK
**Principal Enterprise Cloud Architect** | *2020 – 2022*
* Led enterprise architecture.
"""
    result = validate_employment_history(invalid_content)
    assert result["status"] == "FAIL"
    assert any("BBC" in v.get("reason", "") or "BBC" in v.get("employer", "") for v in result["violations"])


def test_employment_validator_rejects_unsupported_title_substitution():
    """Verify validator flags target-aligned title substitution 'Enterprise Architect & AI Practice Lead'."""
    invalid_content = """
### WPP Media — London, UK
**Enterprise Architect & AI Practice Lead**
* Defined architecture strategy.
"""
    result = validate_employment_history(invalid_content)
    assert result["status"] == "FAIL"
    assert any("title" in v.get("reason", "").lower() or "title" in v.get("type", "").lower() for v in result["violations"])


def test_employment_validator_rejects_unsupported_role_split_bat_rd():
    """Verify validator flags fabricated role split 'BAT R&D (2016-2020)'."""
    invalid_content = """
### British American Tobacco R&D
**Head of Enterprise Architecture & Systems** | *2016 – 2020*
* Led BAT R&D architecture.
"""
    result = validate_employment_history(invalid_content)
    assert result["status"] == "FAIL"
    assert len(result["violations"]) > 0


def test_head_of_ea_career_evidence_integrity_regression():
    """Full Head of Enterprise Architecture regression assertion."""
    fabricated_run_content = """
### WPP Media
**Enterprise Architect & AI Practice Lead**
*2022 – Present*

### BBC Studios
**Principal Enterprise Cloud Architect**
*2020 – 2022*

### British American Tobacco R&D
**Head of Enterprise Architecture & Systems**
*2016 – 2020*
"""
    result = validate_employment_history(fabricated_run_content)
    assert result["status"] == "FAIL"
    assert len(result["violations"]) >= 3


def test_load_canonical_employment_records_handles_empty_yaml(tmp_path):
    """Empty YAML file returns [] rather than raising AttributeError on None."""
    empty_yaml = tmp_path / "empty-employment.yaml"
    empty_yaml.write_text("", encoding="utf-8")
    assert load_canonical_employment_records(str(empty_yaml)) == []


def test_bbc_fabricated_date_message_cites_oct_2021():
    """Verify BBC period violation cites Oct 2021–Nov 2025 rather than Nov 2021."""
    invalid_content = """
### BBC Studios — London, UK
**Lead Enterprise Architect** | *2020 – 2022*
* Led enterprise architecture.
"""
    result = validate_employment_history(invalid_content)
    assert result["status"] == "FAIL"
    bbc_reasons = [v.get("reason", "") for v in result["violations"] if "BBC" in v.get("reason", "")]
    assert any("Oct 2021" in r for r in bbc_reasons)
    assert all("Nov 2021–Nov 2025" not in r for r in bbc_reasons)


def test_prose_employer_mention_does_not_trigger_false_positive_title_violation():
    """Verify mentioning an employer in Executive Summary prose does not capture unrelated bold lines."""
    content = """
## Executive Summary
Transformed architecture at WPP Media and BBC Studios with strong governance.
**Core Capabilities:** Governance, Agentic AI

## Professional Experience

### WPP Media — London, UK
**Senior Director, System Architect – Agentic AI** | *Dec 2025 – Jul 2026*
* Defined architecture strategy for Prototyping & Innovation Agentic AI.

### BBC Studios — London, UK
**Lead Enterprise Architect** | *Oct 2021 – Nov 2025*
* Supported enterprise architecture governance.
"""
    result = validate_employment_history(content)
    assert result["status"] == "PASS"
    assert result["violations"] == []


def test_career_entry_location_default_is_empty():
    """Verify CareerEntry does not hardcode 'London, UK' as default location."""
    from src.scripts.canonical_models import CareerEntry

    entry = CareerEntry(
        id="emp-test",
        employer="Acme Corp",
        formal_title="Enterprise Architect",
        start_date="Jan 2020",
    )
    assert entry.location == ""
