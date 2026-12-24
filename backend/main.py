"""Small command dispatcher for the DevDocs AI workflows."""

import argparse
import subprocess
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent

COMMANDS = {
    "ingest": "ingest.py",
    "query": "query.py",
    "evaluate": "evaluate_metrics.py",
}


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Run DevDocs AI workflows."
    )
    parser.add_argument(
        "command",
        choices=COMMANDS,
        help="Workflow to run: ingest documents, query the index, or evaluate retrieval.",
    )
    args = parser.parse_args()

    script = BACKEND_DIR / COMMANDS[args.command]
    completed = subprocess.run(
        [sys.executable, str(script)],
        cwd=BACKEND_DIR,
        check=False,
    )
    return completed.returncode


if __name__ == "__main__":
    raise SystemExit(main())
