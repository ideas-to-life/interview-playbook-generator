# Specification: Fix Stale Skill/Doc Script Paths & Add Hermetic CI Pytest Workflow

**Feature Branch**: `008-fix-skill-paths-and-ci-pytest`
**Created**: 2026-11-30
**Status**: Accepted

## Functional Requirements

### FR-001: Skill & Documentation Script Path Integrity
- Active skills under `src/skills/` (`projection-validator/SKILL.md`, `portfolio-ingestor/SKILL.md`, `architecture-diagram-generator/SKILL.md`) MUST reference `src/scripts/*.py` (and `src/skills/*/SKILL.md`) with zero stale root `scripts/*.py` references.
- Root documentation (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `RUNBOOK.md`, `ARCHITECTURE.md`) MUST reference `src/scripts/*.py` and `src/skills/` outside CAS-managed governance blocks.
- Every `src/scripts/*.py` path referenced in active skills or root documentation MUST exist on disk.

### FR-002: Hermetic CI Pytest Workflow & `local_data` Marker
- `.github/workflows/test.yml` MUST trigger on `push` and `pull_request` to `main` and `master`, use `permissions: contents: read`, generate offline Upwork fixture artifacts via `src/scripts/generate_upwork_playbook.py` and `src/scripts/generate_upwork_biz_systems_playbook.py`, run `pytest tests/ -v -m "not local_data and not meta"`, and verify `docs/architecture/4-layer-pipeline.drawio.xml` parses as valid XML.
- `tests/conftest.py` MUST register the `local_data` pytest marker, applied strictly to tests that require external private `mind-palace` data or local `out/enterprise-cloud-architect/` artifacts.
- Running `.venv/bin/pytest tests/ -q` locally without exclusions MUST continue to execute and pass all tests with zero weakened assertions.

### FR-003: Local Skill Redeployment
- After updating `src/skills/*/SKILL.md`, `.venv/bin/python3 src/scripts/deploy_skills.py --scope local` MUST refresh `.agents/skills/` copies cleanly.

### FR-004: GitHub Actions Workflow Hardening
- `.github/workflows/architecture-diagrams.yml` MUST pass untrusted branch refs via `env:` with quoted shell variables (zero `${{ ... }}` interpolation inside `run:`), keep `pull_request` jobs read-only (`contents: read`) while restricting diagram commit/push to `push` events, and remove unused `pytest` installation.
- `.github/workflows/cas-skill-evals.yml` MUST pass `github.event.inputs.skill` and `github.event.inputs.provider` via `env:` and build shell arguments cleanly via a quoted bash array.

### FR-005: Local Telemetry Loopback Binding & Config Portability
- `config/aspire-dashboard.sh` MUST bind Docker dashboard and OTLP ports (`18888`, `4317`, `4318`) exclusively to `127.0.0.1:`.
- `.envrc` MUST replace `DEBUG=1ca`, `/Users/avfranco/cas-knowledge`, and `ideas-to-life-cas` with portable shell defaults (`${DEBUG:-0}`, `$HOME/cas-knowledge`, `interview-playbook-generator`).
- `config/config.example.yaml` MUST replace personal phone/email/social contact details with neutral placeholder values.

### FR-006: Validator Hardening, Deduplication & Safe YAML Serialization
- `src/scripts/canonical_validator.py` MUST scope employer chronology regexes to local blocks without cross-document `re.DOTALL` false positives, reject invalid/traversal `target_slug` values (`^[A-Za-z0-9][A-Za-z0-9_-]*$`), support `--strict` non-zero CLI exit code on conflicts while preserving default non-blocking audit exit behavior, and remove unused imports.
- `src/scripts/employment_validator.py` MUST handle `None`/non-dict YAML cleanly in `load_canonical_employment_records`, fix the BBC fabricated date message to cite `Oct 2021–Nov 2025`, anchor employer block extraction to `###` headings so Executive Summary prose does not trigger false positives, and keep all imports at module top-level.
- `src/scripts/canonical_models.py` MUST default `CareerEntry.location` to `""`.
- Unused duplicate files `src/skills/projection-validator/employment_validator.py` and `src/skills/projection-validator/__init__.py` MUST be removed and local skills redeployed via `deploy_skills.py --scope local`.
- All `src/scripts/generate_upwork_*_playbook.py` fixture scripts MUST use `yaml.safe_dump` instead of `yaml.dump`.

### FR-007: Repository Hygiene & Ephemeral Runtime Exclusion
- Orphaned clutter files (`config/config copy.yaml`, `config/target-position/bupe-group-ea.md`, `config/target-position/upwork-business-systesm-technolology-architect.md`, `cas-automation-sop-assessment.pdf`, `.specify/extensions/.cache/catalog-ebf165086500aab1.json`) MUST be removed from git and disk.
- `.gitignore` MUST ignore `.cas/runtime/` and `.specify/extensions/.cache/`, and previously tracked files under `.cas/runtime/` and `.specify/extensions/.cache/` MUST be untracked while preserved on disk as needed.

### FR-008: Script & Test Suite Hygiene
- `src/scripts/install-cas.sh` MUST honor `FORCE` (`--force --reinstall --no-cache` only when `FORCE=true`, otherwise `--upgrade`).
- `src/scripts/upwork_validator.py` MUST remove the unused `okf_evidence` parameter from `validate_upwork_proposal` and return an `unknown_contribution_level` violation in `check_attribution_shift` whenever either contribution verb is not in `CONTRIBUTION_LEVELS`.
- `tests/conftest.py` MUST register `@pytest.mark.meta`, `test_oracle_full_test_suite` in `tests/test_v03_success_criteria.py` MUST carry `@pytest.mark.meta` (filtering `-m "not meta"` in its inner subprocess while preserving assertions), and `.github/workflows/test.yml` MUST use `-m "not local_data and not meta"`.
