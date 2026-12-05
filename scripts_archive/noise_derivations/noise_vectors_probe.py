"""Which vectors does ngspice's noise analysis give per noise generator?  Design A's bench, one
sweep with pts_per_summary = 1, then a listing of the noise1 plot."""
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
sys.path.insert(0, str(ROOT / "scripts"))
import hvamp_sim as H   # noqa: E402
import models           # noqa: E402

A = dict(rt=66.5, rc=100, re=100, cc="3p", rb1="2.742k", ilim=1)
models.prepare()
ng = H.NgSpice()
body = H.bench("vfa", "mje15034", "VIN in 0 DC 0 AC 1\n", 47.0, 0.0, A) + H.op_nodeset(ng, "vfa", "mje15034", A, 47.0)
ctl = "noise v(out) VIN dec 5 10 100meg 1\nsetplot noise1\ndisplay\nsetplot noise2\ndisplay"
folder = Path(sys.argv[2])
deck = H.write(folder, H.deck("noise vectors probe", "mje15034", body, ctl), "probe.cir")
out = ng.run_deck(deck)
(folder / "probe.log").write_text(out, encoding="utf-8")
lines = [l for l in out.splitlines() if "onoise" in l or "inoise" in l]
print(len(lines), "lines mention onoise/inoise")
for l in lines[:60]:
    print(l)
