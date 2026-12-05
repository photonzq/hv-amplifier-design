"""Companion check to interp_persistence_check.py: are the runs that follow an interpolated deck in the normal
order affected?  'sine300_alone' runs design A's 2 MHz sine into 300 pF in a fresh instance (it normally follows
the 0 pF sine), and 'step_fold_alone' runs the fold's step into 300 pF in a fresh instance (it normally follows
other cases' sine decks).  Both gave the numbers of the normal order exactly (98.3 V, 0.482 %; 4.2 % overshoot).

Run from the scripts folder:  python interp_order_check.py sine300_alone | step_fold_alone
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
import foldback_sim as F  # noqa: E402
import hvamp_sim as H  # noqa: E402
import models  # noqa: E402
from ngspice_shared import NgSpice  # noqa: E402

mode = sys.argv[1]
models.prepare()
ng = NgSpice()
if mode == "sine300_alone":
    over = dict(F.CASES["A"]["over"])
    r = H.check_sine(ng, "vfa", F.DEV, over=over, tag="_interptest_A", rs=47.0, cls=(300e-12,), f0=2e6)
    print("[sine300_alone]", {k: {q: v[q] for q in ("amp_V", "thd_pct", "p_out_npn_W", "p_out_pnp_W")
                                  if q in v} for k, v in r.items()})
elif mode == "step_fold_alone":
    over = dict(F.CASES["A_fold"]["over"], rb1="3016")
    r = H.check_step(ng, "vfa", F.DEV, over=over, tag="_interptest_Afold", rs=47.0, cls=(300e-12,))
    print("[step_fold_alone]", r)
