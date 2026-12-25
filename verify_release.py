"""Run the Relatio13 release checks from any working directory."""
from pathlib import Path
import subprocess
import sys


if __name__ == "__main__":
    script = Path(__file__).resolve().parent / "src" / "verify_release.py"
    raise SystemExit(subprocess.call([sys.executable, str(script), *sys.argv[1:]]))
