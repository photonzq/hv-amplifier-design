"""Shows that the schematic check in make_schematics.py reports drawing errors: each case below
plants one error in a freshly built set of sheets (in the recorded geometry, not in the image),
runs the full check, and prints whether it was reported and the first matching lines.

Usage: python check_schematic_checker.py
"""
import contextlib
import io

import make_schematics as M

BX, BY = M.BX, M.BY


def plant_value(sh):
    sh["fa"].comps["RC1"]["value"] = 200.0


def plant_wrong_net(sh):
    # move Q9's base from the a1 wire to the a2 wire (between Q6's collector and RC2)
    S = sh["fa"]
    xc2 = 2 * 6.2 - 3.3
    S.comps["Q9"]["pins"]["b"] = S._snap((xc2, 8.3))


def plant_swapped_pins(sh):
    p = sh["out"].comps["Q15"]["pins"]
    p["c"], p["e"] = p["e"], p["c"]


def plant_missing_dot(sh):
    S = sh["out"]
    S.dots.remove(next(d for d in S.dots if abs(d[1]) < 1e-6 and d[0] > 12))


def plant_wrong_label(sh):
    S = sh["fa"]
    S.ties = [(p, n, ("+5 V" if t == "+6 V" else t), k) for p, n, t, k in S.ties]


def plant_missing_part(sh):
    del sh["out"].comps["RD"]


def plant_short(sh):
    S = sh["out"]
    YB = 2.9 + BY
    S.wires.append((S._snap((0.0, YB)), S._snap((0.0, -YB))))


def plant_transistor_type(sh):
    sh["out"].comps["QL2"]["kind"] = "npn"


def plant_wrong_part(sh):
    sh["fa"].comps["Q11"]["part"] = "FZT558"      # design A uses KSA1381 there


def plant_bridge_value(sh):
    sh["br"].comps["RSa1"]["value"] = 22.0         # the four-per-side bridge uses 47 ohm


CASES = [
    ("RC1 drawn as 200 ohm", plant_value, "RC1"),
    ("Q9's base on the wrong node", plant_wrong_net, "Q9"),
    ("Q15 collector and emitter swapped", plant_swapped_pins, "Q15"),
    ("junction dot missing on outi", plant_missing_dot, "missing junction dot"),
    ("+6 V reference labelled +5 V", plant_wrong_label, "+5 V"),
    ("RD left out", plant_missing_part, "rd is in the netlist but not drawn"),
    ("bp shorted to bn", plant_short, "several names"),
    ("QL2 drawn as NPN", plant_transistor_type, "QL2"),
    ("Q11 drawn as FZT558 in design A", plant_wrong_part, "Q11"),
    ("bridge RSa1 drawn as 22 ohm", plant_bridge_value, "RSa1"),
]


def main():
    print("clean drawings:", end=" ")
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ok = M.run_checks(M.build())
    print("passes" if ok else "FAILS")
    for title, plant, key in CASES:
        sheets = M.build()
        plant(sheets)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ok = M.run_checks(sheets)
        lines = [ln.strip() for ln in buf.getvalue().splitlines() if "PROBLEM" in ln]
        hits = [ln for ln in lines if key.lower() in ln.lower()]
        verdict = "reported" if (not ok and hits) else "NOT REPORTED"
        print(f"{title}: {verdict} ({len(lines)} problem lines)")
        for ln in hits[:2]:
            print("      ", ln)


if __name__ == "__main__":
    main()
