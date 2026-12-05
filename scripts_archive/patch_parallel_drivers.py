"""One-off edit of hvamp_sim.py: optional parallel drivers (n_drv = 2), each with its own
emitter ballast resistor (rdb), and the matching entries in the dissipation check."""
from pathlib import Path

p = Path(__file__).resolve().parent / "hvamp_sim.py"
s = p.read_text(encoding="utf-8")

old = ("XQ13 vp bp d1 {p.get('drvn', p['hvn'])}\nXQ14 vn bn d2 {p.get('drvp', p['hvp'])}\n\"\"\"\n")
new = ("\"\"\"\n"
       "    if int(p.get('n_drv', 1)) == 1:\n"
       "        s += f\"XQ13 vp bp d1 {p.get('drvn', p['hvn'])}\\nXQ14 vn bn d2 {p.get('drvp', p['hvp'])}\\n\"\n"
       "    else:\n"
       "        # two drivers in parallel per half, each with an emitter ballast resistor, so that\n"
       "        # each SOT-223 part carries half of the dissipation\n"
       "        for k in ('A', 'B'):\n"
       "            s += (f\"XQ13{k if k == 'B' else ''} vp bp d1{k.lower()} {p.get('drvn', p['hvn'])}\\n\"\n"
       "                  f\"R13{k} d1{k.lower()} d1 {p.get('rdb', 4.7)}\\n\"\n"
       "                  f\"XQ14{k if k == 'B' else ''} vn bn d2{k.lower()} {p.get('drvp', p['hvp'])}\\n\"\n"
       "                  f\"R14{k} d2{k.lower()} d2 {p.get('rdb', 4.7)}\\n\")\n")
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)

old2 = '''    devs = SS_DEVICES[design]
    names = list(devs)'''
new2 = '''    devs = dict(SS_DEVICES[design])
    if over and int(over.get("n_drv", 1)) > 1:
        devs["XQ13 driver"] = ("vp", "d1a")
        devs["XQ13B driver"] = ("vp", "d1b")
        devs["XQ14 driver"] = ("vn", "d2a")
        devs["XQ14B driver"] = ("vn", "d2b")
    names = list(devs)'''
assert s.count(old2) == 1
s = s.replace(old2, new2)
with open(p, "w", encoding="utf-8", newline="\n") as fh:
    fh.write(s)
print("patched")
