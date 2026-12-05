"""Run the checks of the field-solver tool chain (parasitics/checks.py), one at a time.

Each check prints, for every quantity, the computed value, the reference and its source, the
relative error and the tolerance, and writes its solver files to sim/parasitics/checks/<check>/ and
its record to sim/parasitics/checks/<check>.json.

  1  FastHenry: straight conductors with no return nearby, against Neumann's formula; Eq. (59)
  2  FastHenry: a trace over the board's plane, against Hammerstad and Jensen; Eq. (58)
  3  FastHenry: two parallel traces over the plane, mutual inductance against Eq. (68)
  4  FastHenry: resistance of a square bar against frequency, against Wheeler's rule
  5  FasterCap: sphere, coated sphere and cube, against exact values
  6  FasterCap with FastHenry: C' L' = 1/c^2 in air; effective permittivity on FR-4
  7  FastHenry: a lead pair in front of a vertical plane, against the image result
  8  FastHenry: the TO-220 model against Vishay's lead inductances (calibration, reported)

Usage: python parasitics_checks.py <check> [<check> ...]
       python parasitics_checks.py report    (writes sim/parasitics/checks/README.md from the records)
"""
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from parasitics import checks   # noqa: E402


def main(args):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if args == ["report"]:
        print(checks.write_readme())
        return 0
    if not args or any(a not in checks.CHECKS for a in args):
        print(__doc__)
        return 2
    for a in args:
        t = time.time()
        checks.CHECKS[a]()
        print(f"check {a} done in {time.time() - t:.1f} s\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
