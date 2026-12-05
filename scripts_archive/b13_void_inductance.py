"""Driver-base and C_B-to-base branch inductance on the 7628 board, with the planes cut out beneath the
node and with the cut-out extended beneath the drivers' base pins b13/b14 (closed form, inductance_breakdown.branch4).
Run from the scripts folder.  Folded into scripts/four_layer_loop_effects.py afterwards."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import inductance_breakdown as IB
from parasitics.packages import STACKUPS

bd = STACKUPS["JLC04161H-7628"]
g = IB.L.build(heat_sink_face=False, tab_planes=False, board=bd)
for half in ("NPN", "PNP"):
    for name in ("driver base", "CB to base"):
        a, b, _ = IB.branch_defs(half)[name]
        r0 = IB.branch4(g, bd, a, b, None, void=("bp", "bn"))["total"]
        r1 = IB.branch4(g, bd, a, b, None, void=("bp", "bn", "b13", "b14"))["total"]
        print(f"{half} {name}: node cut-out {r0:.2f} nH, extended beneath the base pins {r1:.2f} nH")
