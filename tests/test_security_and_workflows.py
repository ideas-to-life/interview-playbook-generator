"""Regression tests for CI workflow hardening, config hygiene, YAML safety, and deduplication."""

import re
import struct
import subprocess
from pathlib import Path
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent


def _iter_run_blocks(workflow: dict):
    for job_name, job in (workflow.get("jobs") or {}).items():
        for step in job.get("steps") or []:
            if "run" in step:
                yield job_name, step.get("name", ""), step["run"]


def test_architecture_diagrams_workflow_no_shell_injection_or_pr_write():
    wf_path = REPO_ROOT / ".github/workflows/architecture-diagrams.yml"
    data = yaml.safe_load(wf_path.read_text(encoding="utf-8"))

    # Top-level permissions must be read-only so PRs cannot receive contents: write
    top_perms = data.get("permissions") or {}
    assert top_perms.get("contents", "read") == "read"

    # No github.* context expressions directly inside bash run blocks
    for job_name, step_name, run_script in _iter_run_blocks(data):
        assert "${{ github." not in run_script, (
            f"Unquoted GitHub context expression in {job_name}/{step_name} run script"
        )
        assert "pip install" not in run_script or "pytest" not in run_script, (
            "Unused pytest installation should be removed from architecture-diagrams.yml"
        )

    # Any job with contents: write must only run on push (never pull_request)
    for job_name, job in (data.get("jobs") or {}).items():
        perms = job.get("permissions") or {}
        if perms.get("contents") == "write":
            cond = str(job.get("if", ""))
            assert "github.event_name == 'push'" in cond, (
                f"Job {job_name} grants contents: write without restricting to push events"
            )


def test_cas_skill_evals_workflow_no_shell_injection():
    wf_path = REPO_ROOT / ".github/workflows/cas-skill-evals.yml"
    data = yaml.safe_load(wf_path.read_text(encoding="utf-8"))

    for job_name, step_name, run_script in _iter_run_blocks(data):
        assert "${{ github.event.inputs." not in run_script, (
            f"Unquoted workflow_dispatch input expression in {job_name}/{step_name} run script"
        )


def test_aspire_dashboard_binds_loopback_only():
    script = (REPO_ROOT / "config/aspire-dashboard.sh").read_text(encoding="utf-8")
    port_flags = re.findall(r"-p\s+([^\s\\]+)", script)
    assert len(port_flags) == 3
    for binding in port_flags:
        assert binding.startswith("127.0.0.1:"), (
            f"Aspire Dashboard port {binding} must bind to 127.0.0.1"
        )


def test_envrc_is_portable_and_typo_free():
    envrc = (REPO_ROOT / ".envrc").read_text(encoding="utf-8")
    assert "/Users/" not in envrc
    assert "DEBUG=1ca" not in envrc
    assert "ideas-to-life-cas" not in envrc


def test_config_example_has_no_personal_contact_pii():
    cfg_path = REPO_ROOT / "config/config.example.yaml"
    raw = cfg_path.read_text(encoding="utf-8")
    assert "07304" not in raw
    assert "avfranco@hotmail.com" not in raw
    parsed = yaml.safe_load(raw)
    assert "pipeline_version" in parsed


def test_no_unsafe_yaml_dump_in_scripts():
    for py_file in sorted((REPO_ROOT / "src/scripts").glob("*.py")):
        content = py_file.read_text(encoding="utf-8")
        assert "yaml.dump(" not in content, (
            f"{py_file.name} uses unsafe yaml.dump() instead of yaml.safe_dump()"
        )


def test_no_duplicate_employment_validator_under_skills():
    assert not (REPO_ROOT / "src/skills/projection-validator/employment_validator.py").exists()


def test_orphaned_clutter_files_removed():
    clutter = [
        "config/config copy.yaml",
        "config/target-position/bupe-group-ea.md",
        "config/target-position/upwork-business-systesm-technolology-architect.md",
        "cas-automation-sop-assessment.pdf",
        ".specify/extensions/.cache/catalog-ebf165086500aab1.json",
    ]
    for rel in clutter:
        assert not (REPO_ROOT / rel).exists(), f"Orphaned clutter file still exists: {rel}"


def _read_git_index_paths(git_index: Path) -> list[str]:
    """Parse paths from Git index v2/v3 without spawning xcrun-wrapped /usr/bin/git."""
    data = git_index.read_bytes()
    assert data[:4] == b"DIRC"
    version, count = struct.unpack(">II", data[4:12])
    assert version in (2, 3), f"Unsupported git index version: {version}"
    offset = 12
    paths = []
    for _ in range(count):
        entry_start = offset
        flags = struct.unpack(">H", data[offset + 60 : offset + 62])[0]
        offset += 62
        if version >= 3 and (flags & 0x4000):
            offset += 2
        nul = data.index(b"\x00", offset)
        paths.append(data[offset:nul].decode("utf-8", errors="replace"))
        # Entries are NUL-padded to an 8-byte boundary from entry_start
        entry_len = (nul - entry_start) + 1
        pad = (8 - (entry_len % 8)) % 8
        offset = nul + 1 + pad
    return paths


def test_ephemeral_runtime_and_cache_gitignored():
    gitignore = (REPO_ROOT / ".gitignore").read_text(encoding="utf-8")
    assert ".cas/runtime/" in gitignore
    assert ".specify/extensions/.cache/" in gitignore

    tracked_paths = _read_git_index_paths(REPO_ROOT / ".git" / "index")
    runtime_tracked = [p for p in tracked_paths if p.startswith(".cas/runtime/")]
    cache_tracked = [p for p in tracked_paths if p.startswith(".specify/extensions/.cache/")]
    assert runtime_tracked == [], f"Ephemeral .cas/runtime files still tracked: {runtime_tracked}"
    assert cache_tracked == [], f"Ephemeral .specify/extensions/.cache files still tracked: {cache_tracked}"


def test_install_cas_script_uses_force_flag_and_valid_syntax():
    script_path = REPO_ROOT / "src/scripts/install-cas.sh"
    content = script_path.read_text(encoding="utf-8")
    assert '"$FORCE"' in content
    syntax = subprocess.run(["bash", "-n", str(script_path)], capture_output=True, text=True)
    assert syntax.returncode == 0, syntax.stderr


def test_oracle_meta_test_marked_and_ci_excludes_meta():
    oracle_src = (REPO_ROOT / "tests/test_v03_success_criteria.py").read_text(encoding="utf-8")
    assert "@pytest.mark.meta" in oracle_src

    wf = (REPO_ROOT / ".github/workflows/test.yml").read_text(encoding="utf-8")
    assert "not local_data and not meta" in wf
