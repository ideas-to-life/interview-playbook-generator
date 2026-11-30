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

3. **Medium Priority Security, Hygiene, and Validator Hardening**:
   - [A] .github/workflows/architecture-diagrams.yml:3 — workflow grants `contents: write` on `pull_request` and interpolates `${{ github.head_ref }}` / `${{ github.ref_name }}` directly inside bash `run:`.
   - [A] .github/workflows/cas-skill-evals.yml:49 — interpolates `${{ github.event.inputs.skill }}` and `${{ github.event.inputs.provider }}` unquoted directly inside bash `run:`.
   - [A] config/aspire-dashboard.sh:28 — binds unauthenticated Aspire dashboard and OTLP ports (`18888`, `4317`, `4318`) on `0.0.0.0` instead of `127.0.0.1`.
   - [A] .envrc:5 — contains `DEBUG=1ca` typo, hardcoded `/Users/avfranco/cas-knowledge`, and `LANGSMITH_PROJECT="ideas-to-life-cas"`.
   - [A] src/scripts/canonical_validator.py:46 — `detect_conflicts_in_text` scoped to bounded local windows without cross-document `re.DOTALL`; `generate_conflict_audit_report` (line 192) validates `target_slug` and CLI supports `--strict` exit code handling.
   - [A] src/scripts/employment_validator.py:31 — `load_canonical_employment_records` guards `yaml.safe_load` returning `None`; `validate_employment_history` (line 131) cites `Oct 2021–Nov 2025`, anchors employer matching to `###` headings, and places imports at module top-level; unused duplicate removed from `src/skills/projection-validator/`.
   - [A] src/scripts/canonical_models.py:17 — `CareerEntry.location` defaults to `""` rather than hardcoded `"London, UK"`.
   - [A] src/scripts/generate_upwork_playbook.py:26 — Upwork fixture generators use `yaml.safe_dump` instead of unsafe `yaml.dump`.

4. **Low Priority Repository Hygiene & Minor Code Cleanup**:
   - [A] .gitignore:1 — does not ignore ephemeral `.cas/runtime/` state files or `.specify/extensions/.cache/`, while orphaned clutter files (`config/config copy.yaml`, `config/target-position/bupe-group-ea.md`, `config/target-position/upwork-business-systesm-technolology-architect.md`, `cas-automation-sop-assessment.pdf`, `.specify/extensions/.cache/catalog-ebf165086500aab1.json`) remain tracked.
   - [A] src/scripts/install-cas.sh:9 — `FORCE=false` flag is parsed from `--force` but never referenced during `uv tool install`.
   - [A] src/scripts/upwork_validator.py:41 — `check_attribution_shift` silently falls back to `0` on unrecognized contribution verbs; `validate_upwork_proposal` (line 87) has an unused `okf_evidence` parameter.
   - [A] tests/test_v03_success_criteria.py:74 — `test_oracle_full_test_suite` marked with `@pytest.mark.meta` so default/CI runs avoid nested full-suite subprocess execution.

## Scope & Constraints

- Strictly reuse ratified CAS patterns (`pattern-continuous-governance-loop`, `declarative-agent-command-registry`, `deterministic-mock-evaluation-harness`).
- Preserve `<!-- CAS-GOVERNANCE:BEGIN -->` ... `<!-- CAS-GOVERNANCE:END -->` managed blocks untouched in `AGENTS.md`, `GEMINI.md`, and `CLAUDE.md`.
- Never weaken or delete any existing test assertions; keep 100% of tests runnable locally.
