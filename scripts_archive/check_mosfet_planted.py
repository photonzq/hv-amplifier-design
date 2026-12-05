"""One-off check that the drawing-against-netlist comparison of make_schematics.py also reports
errors on the MOSFET output-stage sheet (Section 6.4): each case plants one error in the recorded
geometry of a freshly built set of sheets (not in the image), runs the full check and prints
whether it was reported.

Usage: python check_mosfet_planted.py      (run from ../scripts, or with it on the path)
"""
import contextlib
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import make_schematics as M  # noqa: E402


def q15_drain_source(sh):
    p = sh["om"].comps["Q15"]["pins"]
    p["d"], p["s"] = p["s"], p["d"]


def q16_kind(sh):
    sh["om"].comps["Q16"]["kind"] = "nmos"


def q16_part(sh):
    sh["om"].comps["Q16"]["part"] = "FQP2P40"


def missing_rg15(sh):
    del sh["om"].comps["RG15"]


def rd_value(sh):
    sh["om"].comps["RD"]["value"] = 68.0
    sh["om"].comps["RD"]["values"] = None


def rb1_value(sh):
    sh["om"].comps["RB1"]["values"] = {2720}


CASES = [
    ("Q15 drain and source swapped", q15_drain_source, "Q15"),
    ("Q16 drawn as N-channel", q16_kind, "Q16"),
    ("Q16 drawn as FQP2P40", q16_part, "Q16"),
    ("RG15 left out", missing_rg15, "rg15 is in the netlist but not drawn"),
    ("RD drawn as 68 ohm", rd_value, "RD"),
    ("RB1 drawn as the bipolar 2.72 kOhm", rb1_value, "RB1"),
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
