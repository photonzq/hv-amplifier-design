"""One-off edit after add_rayleigh_explanation.py: bring scripts/positioning_noise.py and its saved results in
line with the note's bracket of the small-signal stroke per volt.  The constant D_REV, which the report uses to
scale the displacements, changes from the decreasing branch's slope at 150 V (30-37 nm/V) to the bracket of the
reversible coefficient at the +50 V bias, about 33 nm/V (reversal at 150 V) to about 60 nm/V (reversal at 0 V);
the docstring says why.  The results file records D_REV as 'd_rev', which nothing else in it depends on, so that
one field is updated in place; the file is checked to round-trip unchanged through json first.

Usage: python update_slope_bracket.py <project folder>
"""
import json
import sys
from pathlib import Path

DOC_OLD = ("x = d V_Cm, the voltage across C_m (equal to the terminal voltage at DC).\n")
DOC_NEW = ("x = d V_Cm, the voltage across C_m (equal to the terminal voltage at DC).  For the picometre excursions of\n"
           "noise, d is the reversible coefficient of the Rayleigh law (the note's Eq. (82)), which the data sheet does\n"
           "not give; the reversals of its 0-150 V curve (p. 2) leave 150 V at about 33 nm/V and 0 V at about 60 nm/V.\n"
           "The results use the full-stroke average D_AVG = 60.7 nm/V, an upper estimate, and the report also scales\n"
           "them to that bracket, D_REV.\n")
CONST_OLD = "D_REV = (30e-9, 37e-9)                       # slope where the decreasing branch leaves 150 V, read off p. 2\n"
CONST_NEW = "D_REV = (33e-9, 60e-9)                       # reversal slopes of the curve on p. 2: at 150 V and at 0 V\n"


def main(folder):
    root = Path(folder)
    sp = root / "scripts" / "positioning_noise.py"
    s = sp.read_text(encoding="utf-8")
    assert "\r\n" not in s
    for old, new in ((DOC_OLD, DOC_NEW), (CONST_OLD, CONST_NEW)):
        assert s.count(old) == 1, old[:60]
        s = s.replace(old, new)
    sp.write_text(s, encoding="utf-8", newline="\n")

    jp = root / "sim" / "results" / "positioning_noise.json"
    text = jp.read_text(encoding="utf-8")
    res = json.loads(text)
    assert json.dumps(res) == text, "results file does not round-trip"
    print("d_rev before:", res["d_rev"])
    res["d_rev"] = [33e-9, 60e-9]
    jp.write_text(json.dumps(res), encoding="utf-8", newline="\n")
    print("d_rev after:", json.loads(jp.read_text(encoding="utf-8"))["d_rev"])


if __name__ == "__main__":
    main(sys.argv[1])
