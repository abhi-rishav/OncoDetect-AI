"""Production paths and checked subprocess utilities."""
from pathlib import Path
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
OUTPUT = ROOT / "output"
CACHE = ROOT / ".cache"
PRODUCTION = json.loads((ROOT / "src/config/production.json").read_text())
SCENES = PRODUCTION["scenes"]
FPS = PRODUCTION["fps"]
DURATION = SCENES[-1]["to"]
SAMPLE_RATE = 48000


def use_virtualenv():
    executable = ROOT / ".venv/bin/python"
    if executable.is_file() and Path(sys.prefix) != executable.parent.parent:
        import os
        os.execv(executable, [str(executable), *sys.argv])


def run(*args, capture=False, input=None):
    return subprocess.run(
        [str(a) for a in args], cwd=ROOT, check=True,
        capture_output=capture, input=input,
    )
