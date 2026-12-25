"""A small terminal entry point: python main.py [--live] [--execute]."""

import argparse
import json
from pathlib import Path
from core.examples import EXAMPLES
from core.schemas import DebugRequest
from graph.workflow import run_debug
from core.llm import ProviderError


def main():
    parser = argparse.ArgumentParser(description="DevPilot AI debugger")
    parser.add_argument("--file", type=Path)
    parser.add_argument("--problem", default="")
    parser.add_argument("--live", action="store_true", help="Send code to Groq.")
    parser.add_argument("--execute", action="store_true", help="Allow tests to run in Docker.")
    args = parser.parse_args()
    if args.file:
        code = args.file.read_text(encoding="utf-8")
        problem = args.problem
    else:
        example = EXAMPLES["Division by zero"]
        code, problem = example["code"], example["problem"]
    request = DebugRequest(code=code, problem=problem, mode="live" if args.live else "demo",
                           run_tests=args.execute, consent_cloud=args.live)
    try:
        for event in run_debug(request):
            if event["type"] == "progress":
                print(f"[{event['seconds']:>5.2f}s] {event['agent']} completed")
            else:
                print(json.dumps(event["report"], indent=2))
    except (ProviderError, ValueError) as exc:
        raise SystemExit(str(exc)) from None


if __name__ == "__main__":
    main()
