"""Recompute the original data and HTML away from the working tree."""
import hashlib
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def digests(directory):
    found = {}
    for p in (directory / "results").iterdir():
        found[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    lab, = directory.glob("*.html")
    found[lab.name] = hashlib.sha256(lab.read_bytes()).hexdigest()
    return found


def main():
    if not __debug__:
        raise SystemExit("Run without -O")
    print("Python", platform.python_version(), platform.system(), flush=True)
    with tempfile.TemporaryDirectory() as work:
        base = Path(work)
        subprocess.run([sys.executable, str(ROOT / "scripts/restore.py"),
                        "--edition", "14", "--out", str(base / "original")], check=True)
        for n in ("14", "15"):
            source = (base / "original/14") if n == "14" else (ROOT / "studies/15")
            target = base / n
            target.mkdir()
            for pattern in ("*.cpp", "*.py", "seeds.txt", "lab.in", "check_lab.cjs"):
                for p in source.glob(pattern):
                    shutil.copyfile(p, target / p.name)
            assert not (target / "results").exists()
            subprocess.run([sys.executable, "run.py"], cwd=target, check=True)
            a, b = digests(source), digests(target)
            diff = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
            if diff:
                raise SystemExit(f"Study {n} differs in {diff}")
            print(f"Study {n} | {len(a)-1} data files and HTML match exactly", flush=True)


if __name__ == "__main__":
    main()
