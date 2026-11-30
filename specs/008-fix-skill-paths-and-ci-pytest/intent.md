# Intent: Fix Stale Skill/Doc Script Paths & Add Hermetic CI Pytest Workflow

Branch: 008-fix-skill-paths-and-ci-pytest
Status: accepted
Type: fix
Governance Path: Path A (Governed Reuse)

## Problem Statement

Post–PR #9 code review identified two remaining High Priority gaps:

1. **Stale `scripts/` references in active skill definitions and root documentation**:
   - [A] src/skills/projection-validator/SKILL.md:44 — references deleted `scripts/projection_validator.py`, `scripts/employment_validator.py`, and `scripts/canonical_validator.py` instead of `src/scripts/...`.
   - [A] src/skills/portfolio-ingestor/SKILL.md:36 — references deleted `scripts/ingest_portfolio.py` and `scripts/canonical_loader.py` instead of `src/scripts/...`.
   - [A] src/skills/architecture-diagram-generator/SKILL.md:21 — references deleted `scripts/generate_architecture_diagrams.py` and `skills/*/SKILL.md` instead of `src/scripts/...` and `src/skills/*/SKILL.md`.
   - [A] src/scripts/deploy_skills.py:113 — `.agents/skills/` must be re-deployed after updating `src/skills/`.
   - Root documentation (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `RUNBOOK.md`, `ARCHITECTURE.md`) still references `scripts/*.py` outside CAS-managed blocks.

2. **Missing CI `pytest` workflow**:
   - [A] .github/workflows/architecture-diagrams.yml:60 — installs `pytest` without running tests; no workflow executes the Python test suite on push or PR.
   - [A] tests/conftest.py:5 — needs a `local_data` pytest marker so CI runs all hermetic unit, contract, and regression tests without requiring private external `mind-palace` data or pre-existing local `out/` fixtures.

## Scope & Constraints

- Strictly reuse ratified CAS patterns (`pattern-continuous-governance-loop`, `declarative-agent-command-registry`, `deterministic-mock-evaluation-harness`).
- Preserve `<!-- CAS-GOVERNANCE:BEGIN -->` ... `<!-- CAS-GOVERNANCE:END -->` managed blocks untouched in `AGENTS.md`, `GEMINI.md`, and `CLAUDE.md`.
- Never weaken or delete any existing test assertions; keep 100% of tests runnable locally.
