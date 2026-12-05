"""Large render of schemdraw's NMos/PMos (body diode, envelope), unreversed, with the drain, source
and gate anchors marked, to check the channel (broken: enhancement mode), the body arrow (in for
N-channel, out for P-channel, tied to the source) and the body diode's direction before using
them in Figure 23.

Usage: python probe_fet_symbols_large.py [out.png]     (default: ./fet_symbols_large.png)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import schemdraw  # noqa: E402
import schemdraw.elements as elm  # noqa: E402
import schematic_style as ss  # noqa: E402

ss.configure()
d = schemdraw.Drawing(show=False)
for k, (label, make) in enumerate((("NMos(diode, circle)", lambda: elm.NMos(diode=True, circle=True)),
                                    ("PMos(diode, circle)", lambda: elm.PMos(diode=True, circle=True)))):
    x = 4.0 * k
    e = d.add(make().scale(1.6).anchor("gate").at((x, 0)))
    for name in ("drain", "source", "gate"):
        p = getattr(e, name)
        d.add(elm.Dot(radius=0.06).at(p))
        d.add(elm.Label().at((p[0] + 0.15, p[1])).label(name[0].upper(), fontsize=9, halign="left"))
    print(label, {n: tuple(round(float(v) - (x if i == 0 else 0), 3) for i, v in enumerate(getattr(e, n)))
                  for n in ("gate", "drain", "source")})
    d.add(elm.Label().at((x + 0.8, -2.2)).label(label, fontsize=8))
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd() / "fet_symbols_large.png"
d.save(str(out), dpi=300)
print(out)
