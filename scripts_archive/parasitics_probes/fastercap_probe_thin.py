"""Check 6's trace over the plate in air (35 um copper): do the Galerkin scheme (-g) or a larger
direct-interaction coefficient (-d) steady FasterCap's results?  Each run is limited to 60 s."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import fastcap as FC   # noqa: E402

lst = ROOT / "sim" / "parasitics" / "checks" / "check6_probe" / "air.lst"
for opts in (("-m2", "-g", "-t0.0001"), ("-m1", "-g", "-t0.0001"), ("-m0.7", "-g", "-t0.0001"),
             ("-m2", "-d4", "-t0.0001"), ("-m1", "-d4", "-t0.0001"), ("-m0.7", "-d4", "-t0.0001")):
    try:
        r = FC.run(lst, options=opts, timeout=60)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
        print(f"{' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, asymmetry {asym:.1e}, "
              f"{r['seconds']:.1f} s", flush=True)
    except subprocess.TimeoutExpired:
        print(f"{' '.join(opts)}: not finished within 60 s", flush=True)
