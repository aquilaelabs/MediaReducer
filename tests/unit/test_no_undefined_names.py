"""No shipped module may reference a name that does not exist.

An undefined name hides well. Put one in a `finally:` block and the
`except Exception: pass` above it never sees the NameError; put it behind a
short-circuit and it stays quiet on every run that takes the common path,
firing only in the branch that exists for the rare case — which is the branch
nobody is watching.

A test suite cannot reach every branch of 19k lines, and this class does not
need one to — an undefined name is decidable by reading the source. Scoped
deliberately to that single check rather than a style gate: undefined-name has
no false positives worth arguing about, so it can be a hard failure, while the
repo has hundreds of intentional style deviations that would drown it.

Skips (rather than fails) when pyflakes is absent, like the browser tier does
with playwright — a missing dev tool is not a broken codebase.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODULES = sorted(p.name for p in ROOT.glob("*.py"))

try:
    import pyflakes  # noqa: F401
except ImportError:
    print("SKIP no undefined names — pyflakes not installed (pip install pyflakes)")
    print("RESULT: PASS")
    sys.exit(0)

proc = subprocess.run(
    [sys.executable, "-m", "pyflakes", *MODULES],
    cwd=ROOT, capture_output=True, text=True,
)
# pyflakes reports one finding per line; only undefined names are fatal here,
# plus any syntax error or pyflakes crash (reported on stderr or non-0/1 exit).
# "undefined name" also covers the __all__ variant, which is equally a typo.
bad = [ln for ln in proc.stdout.splitlines() if "undefined name" in ln]
stderr_lines = [ln for ln in proc.stderr.splitlines() if ln.strip()]
tool_failed = proc.returncode not in (0, 1) or bool(stderr_lines)

ok = not bad and not tool_failed
print(("PASS " if ok else "FAIL ")
      + f"no shipped module references an undefined name ({len(MODULES)} files)")
for ln in bad:
    print("   " + ln)
for ln in stderr_lines:
    print("   stderr: " + ln)
if proc.returncode not in (0, 1):
    print(f"   (pyflakes exited with code {proc.returncode})")

print("RESULT:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
