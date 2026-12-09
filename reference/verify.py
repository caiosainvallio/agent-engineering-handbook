"""Locate the same release checker in a checkout or in the standalone ZIP."""
from pathlib import Path
import runpy

root = Path(__file__).resolve().parent
checker = root/"gate.py"
if not checker.exists():
    checker = root.parent/"skills/agent-evals/gate.py"
if __name__ == "__main__":
    runpy.run_path(str(checker), run_name="__main__")
