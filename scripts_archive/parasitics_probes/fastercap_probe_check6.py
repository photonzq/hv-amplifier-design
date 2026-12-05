"""How many panels and how much time FasterCap's fixed refinements take on check 6's model (the
1 mm trace over the plate, 10 mm long, in air and on FR-4), each run limited to 90 s."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT))
from parasitics import checks as K, fastcap as FC   # noqa: E402

out = ROOT / "sim" / "parasitics" / "checks" / "check6_probe"
for sub in (False, True):
    g = K._strip_cap_geometry(10.0, 1.0, 0.25, 21.0, sub)
    stem = "fr4" if sub else "air"
    rec = FC.write_input(g, out, stem)
    print(stem, "input panels", rec["conductor_panels"], "+", rec["dielectric_panels"], flush=True)
    for opts in (("-m4", "-t0.0001"), ("-m2", "-t0.0001"), ("-m1", "-t0.0001"), ("-m0.7", "-t0.0001")):
        try:
            r = FC.run(out / f"{stem}.lst", options=opts, timeout=90)
            names, C = FC.read_matrix(r["text"])
            Cs, asym = FC.symmetric(C)
            c2 = FC.two_terminal(Cs, names.index("sig"), names.index("gnd")) * 1e12
            print(f"  {stem} {' '.join(opts)}: C = {c2:.5f} pF, {FC.panel_count(r['text'])} panels, "
                  f"asymmetry {asym:.1e}, {r['seconds']:.1f} s", flush=True)
        except subprocess.TimeoutExpired:
            print(f"  {stem} {' '.join(opts)}: not finished within 90 s", flush=True)
            break
