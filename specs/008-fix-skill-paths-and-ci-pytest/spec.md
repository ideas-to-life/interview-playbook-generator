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
- `.github/workflows/test.yml` MUST trigger on `push` and `pull_request` to `main` and `master`, use `permissions: contents: read`, generate offline Upwork fixture artifacts via `src/scripts/generate_upwork_playbook.py` and `src/scripts/generate_upwork_biz_systems_playbook.py`, run `pytest tests/ -v -m "not local_data" -k "not test_oracle_full_test_suite"`, and verify `docs/architecture/4-layer-pipeline.drawio.xml` parses as valid XML.
- `tests/conftest.py` MUST register the `local_data` pytest marker, applied strictly to tests that require external private `mind-palace` data or local `out/enterprise-cloud-architect/` artifacts.
- Running `.venv/bin/pytest tests/ -q` locally without exclusions MUST continue to execute and pass all tests with zero weakened assertions.

### FR-003: Local Skill Redeployment
- After updating `src/skills/*/SKILL.md`, `.venv/bin/python3 src/scripts/deploy_skills.py --scope local` MUST refresh `.agents/skills/` copies cleanly.
