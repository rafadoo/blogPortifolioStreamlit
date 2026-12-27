"""Testes do workflow de publicação da vitrine estática."""

from __future__ import annotations

import yaml

from core.config import PROJECT_ROOT

WORKFLOW_PATH = PROJECT_ROOT / ".github" / "workflows" / "publish-static-site.yml"


def test_workflow_is_valid_and_uses_only_github_pages_actions():
    content = WORKFLOW_PATH.read_text(encoding="utf-8")
    data = yaml.safe_load(content)

    assert isinstance(data, dict)
    triggers = data.get("on", data.get(True))
    assert "push" in triggers
    assert "workflow_dispatch" in triggers
    assert "main" in triggers["push"]["branches"]

    assert data["permissions"]["pages"] == "write"
    assert data["permissions"]["id-token"] == "write"
    assert set(data["jobs"]) == {"build", "deploy"}
    assert data["jobs"]["deploy"]["needs"] == "build"

    all_steps = [
        step
        for job in data["jobs"].values()
        for step in job["steps"]
    ]
    uses = [str(step.get("uses", "")) for step in all_steps]
    for action in (
        "actions/checkout@v4",
        "actions/setup-python@v5",
        "actions/configure-pages@v5",
        "actions/upload-pages-artifact@v3",
        "actions/deploy-pages@v4",
    ):
        assert action in uses

    runs = " ".join(str(step.get("run", "")) for step in all_steps)
    assert "generate_static_site.py" in runs
    assert "./venv/bin/pip install -r requirements-dev.txt" in runs
    assert "streamlit" not in content.lower()
