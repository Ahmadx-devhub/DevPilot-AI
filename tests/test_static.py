import pytest
from tools.syntax_checker import check_syntax
from tools.code_analyzer import analyze_code
from tools.code_diff import make_diff
from tools.test_runner import verify
from tools.sandbox import docker_command
from pathlib import Path


def test_valid_syntax():
    assert check_syntax("def f():\n    return 1")["valid"]


def test_syntax_error():
    result = check_syntax("def f(:\n    pass")
    assert not result["valid"]
    assert result["line"] == 1


@pytest.mark.parametrize("code,title", [
    ("def f(items=[]):\n    pass", "Mutable default argument"),
    ("x = 4 / 0", "Division by zero"),
    ("x = 4 / len([])", "Possible empty-input division"),
    ("try:\n    pass\nexcept:\n    pass", "Bare except"),
])
def test_static_checks(code, title):
    assert any(issue["title"] == title for issue in analyze_code(code))


def test_diff():
    assert "-x = 1" in make_diff("x = 1", "x = 2")
    assert "+x = 2" in make_diff("x = 1", "x = 2")


def test_execution_disabled(monkeypatch):
    def forbidden(*args):
        raise AssertionError("Sandbox must not run without consent")
    monkeypatch.setattr("tools.test_runner.run_tests", forbidden)
    r = verify("x=1", "assert True", False)
    assert r.status == "skipped" and not r.executed


def test_invalid_proposal():
    r = verify("def broken(", "assert True", True)
    assert r.status == "failed" and not r.executed


def test_invalid_generated_tests():
    assert verify("x=1", "assert (", True).status == "error"


def test_no_tests():
    assert verify("x=1", "", True).status == "skipped"


def test_sandbox_restrictions():
    command = docker_command(Path("/tmp/example"), "devpilot-test")
    for option in ("--network=none", "--read-only", "--cap-drop=ALL", "--security-opt=no-new-privileges",
                   "--pids-limit=32", "--memory=128m", "--user=65534:65534", "--pull=never"):
        assert option in command
    assert "type=bind,source=/tmp/example,target=/work,readonly" in command
    assert "--privileged" not in command
