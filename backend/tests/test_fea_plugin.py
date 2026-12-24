"""The skills-only plugin: generated files are current, small enough to list, and its script drives the tools."""
import json
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "plugins" / "novasolver-fea"
SCRIPT = PLUGIN / "skills" / "vibration" / "scripts" / "studio.py"


def call(tmp_path, *args, ok=True):
    env = {**__import__("os").environ, "PYTHONPATH": str(ROOT / "backend"), "NOVASTUDIO_WORKSPACE": str(tmp_path / "ws"), "PYTHONUTF8": "1"}
    r = subprocess.run([sys.executable, str(SCRIPT), *args], cwd=tmp_path, env=env, capture_output=True, text=True, encoding="utf-8", timeout=600)
    assert (r.returncode == 0) is ok, r.stdout + r.stderr
    return r.stdout + r.stderr


def test_generated_files_are_current():
    subprocess.run([sys.executable, str(ROOT / "plugins" / "make_fea_plugin.py"), "--check"], check=True)


def test_plugin_has_no_server_and_only_small_text_files():
    manifest = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert "mcpServers" not in manifest and not (PLUGIN / ".mcp.json").exists()
    for f in PLUGIN.rglob("*"):
        if f.is_file():
            assert f.suffix in {".md", ".py", ".json", ".png", ""} and f.stat().st_size < 256 * 1024, f


def test_every_skill_names_its_own_situation_within_the_length_limit():
    skills = sorted(p.parent.name for p in PLUGIN.glob("skills/*/SKILL.md"))
    assert skills == ["fatigue", "heat", "strength", "vibration"]
    for name in skills:
        head = (PLUGIN / "skills" / name / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        d = re.search(r"^description: (.+)$", head, re.M).group(1)
        assert f"name: {name}" in head and "Use when" in d and len(d) <= 1024 and ": " not in d, (name, len(d))


def test_script_solves_and_reports_without_mcp(tmp_path):
    assert "run_simulation" in call(tmp_path, "list")
    out = call(tmp_path, "create_case", "template=cantilever-modal")
    case = re.search(r"c_\d{8}_\d{6}_[0-9a-f]{4}", out).group(0)
    (tmp_path / "changes.json").write_text(json.dumps({"case_id": case, "expected_revision": 1, "changes": {"mesh.size": "coarse"}}))
    assert "coarse" in call(tmp_path, "update_case", "@changes.json")
    out = call(tmp_path, "run_simulation", f"case_id={case}", "mode=preview", "--wait", "500")
    assert "Hz" in out and "all values" in out
    assert "picture:" in call(tmp_path, "render_view", f"case_id={case}", "quantity=mode", "mode=1")
    assert list((tmp_path / "studio-out").glob("*.png"))


@pytest.mark.parametrize("args, says", [
    (("no_such_tool",), "No tool called"),
    (("describe_case", "case=x"), "has no argument case"),
    (("describe_case", "{bad"), "not valid JSON"),
    (("describe_case", "case_id=nope"), "not found")])
def test_script_says_what_to_fix(tmp_path, args, says):
    assert says in call(tmp_path, *args, ok=False)
