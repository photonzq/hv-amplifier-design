"""Check behind the appendix entry on options that outlive their deck: does '.options interp' from an earlier deck
persist in the shared ngspice instance and spoil a later short-circuit run?  Modes: 'fresh' (the run alone),
'after_interp' (a tiny deck with '.options interp' first) and 'after_interp_unset' (the same with 'unset interp' in
the later deck).  Result: fresh, design A's short peaks at 1.0 A with |v(o1)| below 52 V; after the interp deck it
peaks at 18 A and 1052 V on an interpolated grid, and 'unset interp' does not help.

Run from the scripts folder:  python interp_persistence_check.py <mode> <folder for the decks>
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path.cwd()))
import foldback_sim as F  # noqa: E402
import hvamp_sim as H  # noqa: E402
import models  # noqa: E402
from ngspice_shared import NgSpice  # noqa: E402

mode = sys.argv[1]
models.prepare()
ng = NgSpice()
scratch = Path(sys.argv[2])
scratch.mkdir(parents=True, exist_ok=True)


def show_vars(tag):
    ng.lines = []
    ng.command("set")
    txt = "".join(ng.lines)
    hits = [ln.strip() for ln in txt.replace("stdout", "\n").splitlines() if "interp" in ln or "method" in ln]
    print(f"[{tag}] front-end variables mentioning interp/method: {hits}")


show_vars("start")
if mode.startswith("after_interp"):
    deck = scratch / "tiny_interp.cir"
    deck.write_text("* tiny\nV1 a 0 PULSE(0 1 1n 1n 1n 5n 10n)\nR1 a b 1k\nC1 b 0 1p\n.options interp\n"
                    ".control\ntran 0.1n 50n\n.endc\n.end\n", encoding="utf-8")
    ng.run_deck(deck)
    show_vars("after the interp deck")

key, rs, vcmd = "A", 47.0, 100.0
over = dict(F.CASES[key]["over"])
folder = scratch / f"short_{mode}"
src = f"VIN in 0 DC 0 PULSE(0 {vcmd / 40:g} 1u 20n 20n 1 2)\n"
body = (H.bench("vfa", F.DEV, src, rs, 0, over) + "RSHORT out 0 1m\n" + F.GEAR + H.op_nodeset(ng, "vfa", F.DEV, over, rs))
pre = "unset interp\n" if mode == "after_interp_unset" else ""
errs = H.run(ng, H.write(folder, H.deck("short", F.DEV, body, pre + "tran 2n 300u 0 5n\nwrdata short.txt "
                                        + " ".join(F.vecs(over))), "short.cir"))
d = H.cols(folder / "short.txt")
t = d[:, 0]
i = (d[:, 1] - d[:, 2])
dt = np.diff(t)
print(f"[{mode}] rows {len(t)}, distinct dt values {len(np.unique(np.round(dt, 12)))}, max dt {dt.max():.3g}, "
      f"peak i {i.max():.3f} A, min i {i.min():.3f} A, max |v(o1)| {np.abs(d[:, 1]).max():.1f} V, "
      f"rows with |i| > 3 A: {int(np.sum(np.abs(i) > 3))}, settled {i[t > 280e-6].mean() * 1e3:.0f} mA, errors {errs}")
