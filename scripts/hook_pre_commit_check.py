"""Copilot post-tool hook: run mypy and pytest when Python files are staged.

Cross-platform — invoked from .github/hooks/pre-commit-check.json.
"""

from __future__ import annotations

import json
import subprocess
import sys


def main() -> None:
    result = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=d"],
        stdout=subprocess.PIPE,
        text=True,
        check=True,
    )
    staged = [f for f in result.stdout.splitlines() if f.endswith(".py")]
    if not staged:
        return

    failures = []
    for module, args in (
        ("mypy", ["--strict", *staged]),
        ("pytest", ["-x", "--tb=short", "-q"]),
    ):
        print(json.dumps({"type": "progress", "message": f"Running {module}..."}), flush=True)
        check = subprocess.run(
            [sys.executable, "-m", module, *args], stdout=sys.stderr, check=False
        )
        if check.returncode:
            failures.append(f"{module} (exit {check.returncode})")
    if failures:
        print(json.dumps({"additionalContext": "Staged Python checks failed: " + ", ".join(failures)}))


if __name__ == "__main__":
    main()
