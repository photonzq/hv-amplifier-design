"""Probe of how ngspice-46 reads onsemi's PSpice MOSFET models (BSIM3 written as LEVEL=7): each
model is loaded unchanged (as models.py does) and an operating point is run at a few gate
voltages; the script prints ngspice's warnings about the card and the drain current.

This is the probe behind Section 4's paragraph on the MOSFET models: with the file as downloaded,
ngspice's PSpice-compatibility mode turns LEVEL=7 into its BSIM3 (level 8) and runs VERSION=3.1 as
3.2.4; an earlier variant that edited the level to 8 showed ngspice reading LEVEL=8 as PSpice's
BSIM4 and ignoring TOX, NCH and five other parameters.  The first run printed the expression
v(g) - i(VD) instead of the two values; the archived copy prints them separately.

Usage: python fet_ngspice_probe.py [outdir]     (default: ./fet_probe)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # the note's folder
sys.path.insert(0, str(ROOT / "scripts"))
from ngspice_shared import NgSpice  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd() / "fet_probe"
OUT.mkdir(parents=True, exist_ok=True)
PARTS = {"FQP3P50": -1, "FQP5N50C": 1, "FDP5N50NZ": 1}


def lib_text(name, version=None):
    t = (ROOT / "sim" / "models" / "onsemi" / f"{name}_onsemi.lib").read_text(encoding="latin-1").replace("\r", "")
    if version:
        t = re.sub(r"(?i)VERSION\s*=\s*3\.1", f"VERSION={version}", t)
    return t


ng = NgSpice()
for version in (None,):
    for name, sgn in PARTS.items():
        deck = OUT / f"probe_{name}_{version or 'asis'}.cir"
        vgs_list = " ".join(f"{sgn * v:.2f}" for v in (3.5, 4.0, 4.5, 5.0, 5.5, 6.0))
        deck.write_text(f"""* probe {name}
{lib_text(name, version)}
VD d 0 DC {sgn * 25}
VG g 0 DC 0
X1 d g 0 {name}
.control
set wr_singlescale
set wr_vecnames
foreach vg {vgs_list}
  alter VG dc = $vg
  op
  print v(g) i(VD)
end
.endc
.end
""")
        out = ng.run_deck(deck)
        lines = [l for l in out.splitlines() if l.strip()]
        keep = [l for l in lines if re.search(r"(?i)warning|error|unknown|unrecogn|v\(g\)|i\(vd\)|version", l)]
        print(f"== {name} (version {version or 'as in file (3.1)'})")
        for l in keep[:40]:
            print("  ", l)
