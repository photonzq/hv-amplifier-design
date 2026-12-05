"""GMRES stalls (residual 0.47 after 1000 iterations) on the microstrip on FR-4 with the default
Jacobi preconditioner.  Same model (copper 0.1 mm) with FasterCap's automatic preconditioner (-ap)
and its two-level preconditioner (-ps<n>), and with the default GMRES tolerance.  Each run 120 s."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import fastcap as FC   # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"


def run(stem, opts):
    try:
        r = FC.run(out / f"{stem}.lst", options=opts, timeout=120)
        names, C = FC.read_matrix(r["text"])
        Cs, asym = FC.symmetric(C)
        c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
        fails = r["text"].count("not converging")
        its = [len(l.split()) - 2 for l in r["text"].splitlines() if l.startswith("GMRES Iteration")]
        print(f"{stem:10s} {' '.join(opts):22s}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, asymmetry {asym:.1e}, "
              f"GMRES failures {fails}, iterations {its}, {r['seconds']:.1f} s", flush=True)
        return True
    except subprocess.TimeoutExpired:
        print(f"{stem:10s} {' '.join(opts):22s}: not finished within 120 s", flush=True)
        return False


for opts in (("-m4", "-ap"), ("-m4", "-ps5"), ("-m4", "-ps20"), ("-m2", "-ap"), ("-m2", "-ps20"), ("-m1", "-ap")):
    run("fr4_t100", opts)
