"""Render schemdraw's MOSFET symbol variants side by side (labelled) and print their anchors, to
choose the conventional discrete enhancement-mode power-MOSFET symbol for Figure 23.  The first
MOSFET drawing used the generic three-terminal NFet/PFet, which shows neither enhancement mode nor
which lead is the source; this probe led to NMos/PMos with the body diode and envelope, unreversed
(reversing them puts the gate on the right).

Usage: python probe_fet_symbols.py [out.png]     (default: ./fet_symbols.png)
"""
import inspect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import schemdraw  # noqa: E402
import schemdraw.elements as elm  # noqa: E402
import schematic_style as ss  # noqa: E402

ss.configure()
names = [n for n in dir(elm) if any(k in n for k in ("Fet", "Mos", "FET", "MOS"))]
print("schemdraw", schemdraw.__version__, "classes:", names)
for n in ("NMos", "PMos", "AnalogNFet", "AnalogPFet", "NFet"):
    if hasattr(elm, n):
        print(n, inspect.signature(getattr(elm, n).__init__))

variants = []
if hasattr(elm, "NMos"):
    variants += [("NMos diode", lambda: elm.NMos(diode=True)), ("PMos diode", lambda: elm.PMos(diode=True)),
                 ("NMos circle diode", lambda: elm.NMos(diode=True, circle=True)),
                 ("PMos circle diode", lambda: elm.PMos(diode=True, circle=True))]
variants += [("NFet bulk", lambda: elm.NFet(bulk=True)), ("PFet bulk", lambda: elm.PFet(bulk=True))]
if hasattr(elm, "AnalogNFet"):
    variants += [("AnalogNFet bulk", lambda: elm.AnalogNFet(bulk=True)),
                 ("AnalogPFet bulk", lambda: elm.AnalogPFet(bulk=True))]
d = schemdraw.Drawing(show=False)
for k, (label, make) in enumerate(variants):
    x = 3.0 * k
    try:
        e = d.add(make().reverse().scale(ss.BJT_SCALE).anchor("gate").at((x, 0)))
        anchors = {a: tuple(round(float(v), 3) for v in getattr(e, a)) for a in ("gate", "drain", "source")}
        print(f"{label:20s}", {a: (round(v[0] - x, 3), v[1]) for a, v in anchors.items()})
        d.add(elm.Label().at((x + 0.5, -1.6)).label(label, fontsize=7))
        d.add(elm.Label().at((x + 1.4, 0.9)).label("D?", fontsize=6))
    except Exception as exc:  # noqa: BLE001
        print(label, "failed:", exc)
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd() / "fet_symbols.png"
d.save(str(out), dpi=300)
print(out)
