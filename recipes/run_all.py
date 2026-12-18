"""Run every recipe, or one domain: python recipes/run_all.py 3"""
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).parent
domain = sys.argv[1] if len(sys.argv) > 1 else ""
failed = []
files = sorted(here.glob(f"r{domain}*_*.py" if domain else "r[0-9]_*.py"))
for path in files:
    done = subprocess.run([sys.executable, path.name], cwd=here, capture_output=True, text=True)
    print(f"{'ok    ' if done.returncode == 0 else 'FAILED'}  {path.name}")
    if done.returncode:
        failed.append(path.name)
        print(done.stdout + done.stderr)
print(f"\n{len(files) - len(failed)} of {len(files)} passed")
sys.exit(bool(failed) or not files)
