"""Offline release rehearsal for the sample application."""
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parent


def run(*args, expected=0):
    result = subprocess.run([sys.executable,*args],cwd=root)
    if result.returncode != expected:
        raise SystemExit(f"{args} returned {result.returncode}, expected {expected}")


if __name__ == "__main__":
    run("-m","unittest","discover","-s","tests","-v")
    run("-m","editais.drill")
    run("-m","editais.jobs")
    with tempfile.TemporaryDirectory() as folder:
        run("-m","editais.evaluate",folder,"--repeat","2")
        manifest = str(Path(folder)/"manifest.json")
        results = str(Path(folder)/"results.json")
        run("verify.py",manifest,results)
        import json
        partial = Path(folder)/"partial.json"
        partial.write_text(json.dumps(json.loads(Path(results).read_text())[:-1]))
        run("verify.py",manifest,str(partial),expected=1)
