"""Validate proposed code and tests before optionally running the sandbox."""

from core.schemas import TestResult
from tools.syntax_checker import check_syntax
from tools.sandbox import run_tests


def verify(code, test_code, allow_execution):
    syntax = check_syntax(code)
    if not syntax["valid"]:
        return TestResult(status="failed", output="Proposed code has invalid syntax: " + syntax["message"])
    if not test_code.strip():
        return TestResult(status="skipped", output="No independent tests were generated.")
    if not check_syntax(test_code)["valid"]:
        return TestResult(status="error", output="Generated test code has invalid syntax; review or regenerate it.")
    if not allow_execution:
        return TestResult(status="skipped", output="Docker execution was not enabled. Only static syntax checks were performed.")
    return run_tests(code, test_code)
