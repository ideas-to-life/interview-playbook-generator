"""Regression tests for skill/doc script path integrity and CI pytest workflow."""

import re
from pathlib import Path
import yaml


REPO_ROOT = Path(__file__).resolve().parent.parent
STALE_SCRIPT_RE = re.compile(r"(?<![A-Za-z0-9_./-])scripts/([A-Za-z0-9_]+\.py)\b")
SRC_SCRIPT_RE = re.compile(r"\bsrc/scripts/([A-Za-z0-9_]+\.py)\b")

ROOT_DOCS = [
    "AGENTS.md",
    "GEMINI.md",
    "CLAUDE.md",
    "RUNBOOK.md",
    "ARCHITECTURE.md",
]


def test_no_stale_root_scripts_paths_in_skills():
    """All SKILL.md files under src/skills/ must use src/scripts/*.py, never stale scripts/*.py."""
    stale_hits = []
    for skill_md in sorted((REPO_ROOT / "src" / "skills").glob("*/SKILL.md")):
        content = skill_md.read_text(encoding="utf-8")
        for match in STALE_SCRIPT_RE.finditer(content):
            stale_hits.append(f"{skill_md.relative_to(REPO_ROOT)}: {match.group(0)}")
    assert stale_hits == [], f"Found stale scripts/ references in skills: {stale_hits}"


def test_no_stale_root_scripts_paths_in_root_docs():
    """Root documentation files must reference src/scripts/*.py rather than stale scripts/*.py."""
    stale_hits = []
    for doc_name in ROOT_DOCS:
        doc_path = REPO_ROOT / doc_name
        assert doc_path.exists(), f"Missing root doc: {doc_name}"
        content = doc_path.read_text(encoding="utf-8")
        for match in STALE_SCRIPT_RE.finditer(content):
            stale_hits.append(f"{doc_name}: {match.group(0)}")
    assert stale_hits == [], f"Found stale scripts/ references in root docs: {stale_hits}"


def test_referenced_src_scripts_exist_on_disk():
    """Every src/scripts/<name>.py referenced in skills or root docs must exist on disk."""
    missing = []
    files_to_scan = list((REPO_ROOT / "src" / "skills").glob("*/SKILL.md")) + [
        REPO_ROOT / doc_name for doc_name in ROOT_DOCS
    ]
    for path in files_to_scan:
        content = path.read_text(encoding="utf-8")
        for match in SRC_SCRIPT_RE.finditer(content):
            script_rel = Path("src") / "scripts" / match.group(1)
            if not (REPO_ROOT / script_rel).is_file():
                missing.append(f"{path.relative_to(REPO_ROOT)} -> {script_rel}")
    assert missing == [], f"Referenced scripts do not exist on disk: {missing}"


def test_ci_pytest_workflow_exists_and_runs_pytest():
    """CI must include a workflow (.github/workflows/test.yml) that executes pytest on push and PR."""
    wf_path = REPO_ROOT / ".github" / "workflows" / "test.yml"
    assert wf_path.exists(), "Missing CI test workflow at .github/workflows/test.yml"

    data = yaml.safe_load(wf_path.read_text(encoding="utf-8"))
    assert isinstance(data, dict)
    on_cfg = data.get("on") or data.get(True) or {}
    assert "push" in on_cfg and "pull_request" in on_cfg

    jobs = data.get("jobs") or {}
    assert jobs, "Workflow must define at least one job"
    all_runs = "\n".join(
        str(step.get("run", ""))
        for job in jobs.values()
        for step in (job.get("steps") or [])
        if isinstance(step, dict)
    )
    assert "pytest" in all_runs, "CI workflow must execute pytest"
