"""One-off check that the drawing-against-netlist comparison of make_schematics.py also reports
errors on the design-C sheets: each case plants one error in the recorded geometry of a freshly
built set of sheets (not in the image), runs the full check and prints whether it was reported.

Usage: python check_designC_planted.py      (run from ../scripts, or with it on the path)
"""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import make_schematics as M  # noqa: E402


def swap_supply_pins(sh):
    p = sh["c1"].comps["XU1"]["pins"]
    p["v+"], p["v-"] = p["v-"], p["v+"]


def swap_inputs(sh):
    p = sh["c2"].comps["XU1"]["pins"]
    p["+"], p["-"] = p["-"], p["+"]


def qs1_collector_emitter(sh):
    p = sh["c1"].comps["QS1"]["pins"]
    p["c"], p["e"] = p["e"], p["c"]


def qm2_part(sh):
    sh["c1"].comps["QM2"]["part"] = "KSC3503"


def rfb_value(sh):
    sh["c1"].comps["RFB"]["value"] = 1000.0


def rp_value(sh):
    sh["c2"].comps["RP"]["value"] = 1000.0


def reference_label(sh):
    S = sh["c2"]
    S.ties = [(p, n, ("+12 V" if t == "+11.3 V" else t), k) for p, n, t, k in S.ties]


def missing_cc2(sh):
    del sh["c1"].comps["CC2"]


def opamp_part(sh):
    sh["c2"].comps["XU1"]["part"] = "OPBEH"


CASES = [
    ("C1: U1's supply pins swapped", swap_supply_pins, "XU1"),
    ("C2: U1's inputs swapped", swap_inputs, "XU1"),
    ("C1: QS1 collector and emitter swapped", qs1_collector_emitter, "QS1"),
    ("C1: QM2 drawn as KSC3503", qm2_part, "QM2"),
    ("C1: RFB drawn as 1 kOhm", rfb_value, "RFB"),
    ("C2: RP drawn as 1 kOhm", rp_value, "RP"),
    ("C2: +11.3 V reference labelled +12 V", reference_label, "+12 V"),
    ("C1: CC2 left out", missing_cc2, "cc2 is in the netlist but not drawn"),
    ("C2: U1 drawn as another op amp", opamp_part, "XU1"),
]


def main():
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ok = M.run_checks(M.build())
    print("clean drawings:", "passes" if ok else "FAILS")
    for title, plant, key in CASES:
        sheets = M.build()
        plant(sheets)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            ok = M.run_checks(sheets)
        lines = [ln.strip() for ln in buf.getvalue().splitlines() if "PROBLEM" in ln]
        hits = [ln for ln in lines if key.lower() in ln.lower()]
        print(f"{title}: {'reported' if (not ok and hits) else 'NOT REPORTED'} ({len(lines)} problem lines)")
        for ln in hits[:2]:
            print("      ", ln)


if __name__ == "__main__":
    main()
