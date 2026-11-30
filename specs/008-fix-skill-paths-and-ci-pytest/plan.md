# Implementation Plan: Fix Stale Skill/Doc Script Paths & Add Hermetic CI Pytest Workflow

**Branch**: `008-fix-skill-paths-and-ci-pytest` | **Date**: 2026-11-30 | **Spec**: [specs/008-fix-skill-paths-and-ci-pytest/spec.md](spec.md)

## Governance & Pattern Alignment (Path A — Governed Reuse)

This change follows **Path A (Governed Reuse)** using ratified patterns from `.cas/patterns/patterns-catalogue.yaml`:
- `pattern-continuous-governance-loop`: Enforce automated test execution (`pytest`) on every push and PR via `.github/workflows/test.yml`.
- `declarative-agent-command-registry`: Keep skill instructions under `src/skills/` aligned with actual `src/scripts/` entrypoints and re-deploy to `.agents/skills/`.
- `deterministic-mock-evaluation-harness`: Separate hermetic CI tests from local-only `mind-palace` / pre-generated `out/` fixtures via `@pytest.mark.local_data` without weakening any assertions.

## Files that change

- `specs/008-fix-skill-paths-and-ci-pytest/intent.md` — Accepted intent with verified `[A]` anchors.
- `specs/008-fix-skill-paths-and-ci-pytest/spec.md` — Functional requirements `FR-001` through `FR-008`.
- `specs/008-fix-skill-paths-and-ci-pytest/plan.md` — This implementation plan.
- `.gitignore` — Ignore ephemeral `.cas/runtime/` and `.specify/extensions/.cache/` directories.
- `config/config copy.yaml` — Delete orphaned config duplicate.
- `config/target-position/bupe-group-ea.md` — Delete 0-byte empty target-position file.
- `config/target-position/upwork-business-systesm-technolology-architect.md` — Delete typo duplicate of `upwork-business-systems-technology-architecture-consultant.md`.
- `cas-automation-sop-assessment.pdf` — Delete stray root PDF artifact.
- `.specify/extensions/.cache/catalog-ebf165086500aab1.json` — Delete tracked Spec Kit extension cache file.
- `.cas/runtime/` — Untrack ephemeral CAS runtime JSON files (preserved on disk).
- `.github/workflows/test.yml` — New CI workflow running hermetic `pytest` (`-m "not local_data and not meta"`) and Draw.io XML validation.
- `.github/workflows/architecture-diagrams.yml` — Remove PR `contents: write`, bind refs via `env:`, remove unused `pytest` install.
- `.github/workflows/cas-skill-evals.yml` — Bind `workflow_dispatch` inputs via `env:` and quoted bash array.
- `config/aspire-dashboard.sh` — Bind Docker ports explicitly to `127.0.0.1:`.
- `.envrc` — Fix `DEBUG=1ca` typo, remove `/Users/avfranco/` hardcoded path, align `LANGSMITH_PROJECT`.
- `config/config.example.yaml` — Replace personal contact details with neutral placeholders.
- `src/skills/projection-validator/SKILL.md` — Update stale `scripts/` paths to `src/scripts/`.
- `src/skills/projection-validator/employment_validator.py` — Remove unused obsolete duplicate.
- `src/skills/projection-validator/__init__.py` — Remove unused stub module.
- `src/skills/portfolio-ingestor/SKILL.md` — Update stale `scripts/` paths to `src/scripts/`.
- `src/skills/architecture-diagram-generator/SKILL.md` — Update stale `scripts/` and `skills/` paths to `src/scripts/` and `src/skills/`.
- `src/scripts/canonical_validator.py` — Scope chronology regexes without cross-document `DOTALL`, validate `target_slug`, support `--strict` CLI exit, drop unused imports.
- `src/scripts/employment_validator.py` — Null-safe YAML loading, fix `Oct 2021` message, anchor employer blocks to `###` headings, move import to top.
- `src/scripts/canonical_models.py` — Default `CareerEntry.location` to `""`.
- `src/scripts/generate_upwork_playbook.py` — Switch `yaml.dump` to `yaml.safe_dump`.
- `src/scripts/generate_upwork_biz_systems_playbook.py` — Switch `yaml.dump` to `yaml.safe_dump`.
- `src/scripts/generate_upwork_fractional_ai_playbook.py` — Switch `yaml.dump` to `yaml.safe_dump`.
- `src/scripts/generate_upwork_system_architect_adviser_playbook.py` — Switch `yaml.dump` to `yaml.safe_dump`.
- `src/scripts/generate_upwork_ea_ai_solution_consultants_playbook.py` — Switch `yaml.dump` to `yaml.safe_dump`.
- `AGENTS.md` — Update stale `scripts/` and `skills/` paths outside CAS-managed block.
- `GEMINI.md` — Update stale `scripts/` and `skills/` paths outside CAS-managed block.
- `CLAUDE.md` — Update stale `scripts/` and `skills/` paths outside CAS-managed block.
- `RUNBOOK.md` — Update stale `scripts/` paths to `src/scripts/`.
- `ARCHITECTURE.md` — Update stale `scripts/` and `skills/` paths to `src/scripts/` and `src/skills/`.
- `tests/conftest.py` — Register `local_data` and `meta` pytest markers.
- `tests/test_skill_script_paths.py` — Regression tests for skill/doc script path validity and CI `pytest` workflow presence.
- `tests/test_canonical_validator.py` — Add cross-section `DOTALL`, slug traversal, and `--strict` CLI tests.
- `tests/test_career_evidence_integrity.py` — Add empty YAML guard, `Oct 2021` message, prose mention isolation, and `CareerEntry.location` default tests.
- `tests/test_security_and_workflows.py` — Add workflow hardening, Aspire loopback, `.envrc`, PII scrubbing, `yaml.safe_dump`, deduplication, clutter/gitignore, `install-cas.sh`, and `meta` marker tests.
- `tests/test_upwork_validator_cli.py` — Add tests for unrecognized contribution level rejection and `validate_upwork_proposal` signature cleanup.
- `tests/test_v03_success_criteria.py` — Mark `test_oracle_full_test_suite` with `@pytest.mark.meta` and run `-m "not meta"` in nested subprocess.
- `src/scripts/install-cas.sh` — Honor `FORCE` flag during `uv tool install`.
- `src/scripts/upwork_validator.py` — Remove unused `okf_evidence` param and reject unknown contribution verbs in `check_attribution_shift`.
- `tests/test_ats_vocabulary_partition.py` — Mark `local_data` for external `mind-palace` dependency.
- `tests/test_canonical_loader.py` — Mark `local_data` on tests reading external `mind-palace`.
- `tests/test_canonical_record_regression.py` — Mark `local_data` on tests reading external `mind-palace`.
- `tests/test_canonical_selection_contract.py` — Mark `local_data` on tests reading external `mind-palace`.
- `tests/test_forensic_remediation_regression.py` — Mark `local_data` on tests reading external `mind-palace`.
- `tests/test_opportunity_isolation.py` — Mark `local_data` for external `mind-palace` dependency.
- `tests/test_projection_consistency.py` — Mark `local_data` for external `mind-palace` dependency.
- `tests/test_boundary_transferability.py` — Mark `local_data` on tests requiring local `out/enterprise-cloud-architect/`.
- `tests/test_ea_cloud_refinement_regression.py` — Mark `local_data` on tests requiring local `out/enterprise-cloud-architect/`.

## Order of work

1. Verify SDD intent and plan routing (`cas governance verify-intent`, `cas governance route-plan`).
2. **TDD Red**: Add `tests/test_skill_script_paths.py` and confirm tests fail before updates.
3. **TDD Green**:
   - Fix stale `scripts/` / `skills/` references in `src/skills/*/SKILL.md` and root docs (`AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `RUNBOOK.md`, `ARCHITECTURE.md`).
   - Re-deploy local skills with `.venv/bin/python3 src/scripts/deploy_skills.py --scope local`.
   - Register `local_data` in `tests/conftest.py`, apply `@pytest.mark.local_data` to external-data tests, and create `.github/workflows/test.yml`.
4. **Verify**: Run full local `pytest`, CI-scoped `pytest -m "not local_data"`, and all 6 CAS governance gates.

## Risks

- **Accidental edit inside CAS-managed governance block**: Avoid touching `<!-- CAS-GOVERNANCE:BEGIN -->` ... `<!-- CAS-GOVERNANCE:END -->` in `AGENTS.md`, `GEMINI.md`, and `CLAUDE.md`.
- **CI runner dependency gaps**: Verify `generate_upwork_playbook.py` and `generate_upwork_biz_systems_playbook.py` run cleanly without `mind-palace` before CI execution.

## Proof

```bash
.venv/bin/pytest tests/ -q
.venv/bin/pytest tests/ -q -m "not local_data and not meta"
cas governance verify-intent --target-dir .
cas governance route-plan --target-dir .
cas governance lint --target-dir .
cas governance verify-diff --target-dir .
cas governance review-pr --target-dir .
cas governance watch --once
```
