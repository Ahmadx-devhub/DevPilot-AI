"""Only Docker executes user code. Never fall back to host execution."""

import os
import selectors
import shutil
import subprocess
import tempfile
import time
import uuid
from pathlib import Path

from core.config import SANDBOX_IMAGE
from core.schemas import TestResult

OUTPUT_LIMIT = 16_384
TIME_LIMIT = 12


def available():
    return shutil.which("docker") is not None


def docker_command(directory, name):
    return [
        "docker", "run", "--rm", "--name", name, "--pull=never",
        "--network=none", "--read-only", "--cap-drop=ALL",
        "--security-opt=no-new-privileges", "--pids-limit=32",
        "--memory=128m", "--memory-swap=128m", "--cpus=0.5",
        "--user=65534:65534", "--log-driver=none",
        "--tmpfs", "/tmp:rw,noexec,nosuid,nodev,size=16m",
        "--mount", f"type=bind,source={directory},target=/work,readonly",
        "--workdir", "/tmp", SANDBOX_IMAGE,
        "python", "-I", "-B", "/work/runner.py",
    ]


def _bounded_output(command):
    """Read output in small chunks; stop on excessive output or elapsed time."""
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    buffer = bytearray()
    deadline = time.monotonic() + TIME_LIMIT
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(proc.stdout, selectors.EVENT_READ)
            while True:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return "timeout", "Execution exceeded the time limit."
                if not selector.select(min(0.2, remaining)):
                    if proc.poll() is not None:
                        break
                    continue
                chunk = os.read(proc.stdout.fileno(), 4096)
                if not chunk:
                    break
                buffer.extend(chunk)
                if len(buffer) > OUTPUT_LIMIT:
                    return "error", "Execution stopped: output limit exceeded."
        code = proc.wait(timeout=max(0.1, deadline - time.monotonic()))
        text = buffer.decode("utf-8", errors="replace")
        if code in (125, 126, 127):
            return "unavailable", "Docker could not start the restricted container. Check the daemon and local image."
        return ("passed" if code == 0 else "failed"), text or "(No output)"
    except subprocess.TimeoutExpired:
        return "timeout", "Execution exceeded the time limit."
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        proc.stdout.close()


def run_tests(code, tests):
    if not tests.strip():
        return TestResult(status="skipped", output="No assertion tests were proposed.")
    if not available():
        return TestResult(status="unavailable", output="Docker is not installed. Tests were not executed. Static analysis remains available.")
    name = "devpilot-" + uuid.uuid4().hex[:12]
    with tempfile.TemporaryDirectory(prefix="devpilot-") as tmp:
        directory = Path(tmp)
        directory.chmod(0o755)
        (directory / "solution.py").write_text(code, encoding="utf-8")
        (directory / "checks.py").write_text(tests, encoding="utf-8")
        (directory / "runner.py").write_text(
            "import sys, runpy\nsys.path.insert(0, '/work')\nrunpy.run_path('/work/checks.py', run_name='__main__')\n",
            encoding="utf-8",
        )
        for file in directory.iterdir():
            file.chmod(0o644)
        try:
            status, output = _bounded_output(docker_command(directory, name))
            return TestResult(status=status, output=output, executed=status in {"passed", "failed", "timeout"})
        except (OSError, ValueError, subprocess.SubprocessError):
            return TestResult(status="unavailable", output="Could not run the Docker sandbox. No host execution attempted.")
        finally:
            try:
                subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL,
                               stderr=subprocess.DEVNULL, timeout=5, check=False)
            except (OSError, subprocess.SubprocessError):
                pass
