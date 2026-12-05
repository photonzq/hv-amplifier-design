"""One-off edit: the bridges' RB1 at +-65 V with the clamp (2792 ohm, found by
../scripts/bridge_sim.py's bias search) and design A2's driver dissipation with the clamp
written into the scripts that hold them.  Each replacement is checked for its count and printed.

Usage: python set_bridge_rb1_clamp.py <scripts folder>
"""
import sys
from pathlib import Path

EDITS = {
    "bridge_step_probe.py": [('RB1 = "2759"', 'RB1 = "2792"', 1)],
    "export_netlists.py": [("2, 22.0, 2759),", "2, 22.0, 2792),", 1),
                           ("4, 47.0, 2759),", "4, 47.0, 2792),", 1),
                           ("* RD is 100 ohm here (0.77 W per driver at idle).",
                            "* RD is 100 ohm here; with the clamp the drivers' standing current is 18.5 mA, about\n"
                            "* 1.1 W per driver at idle and 2.1 W at full drive.", 1)],
    "make_schematics.py": [("values={2742, 2740, 2752, 2827, 2759, 2782, 2746}",
                            "values={2742, 2740, 2752, 2827, 2792, 2782, 2746}", 1)],
}


def main(folder):
    for name, reps in EDITS.items():
        p = folder / name
        t = p.read_text(encoding="utf-8")
        for old, new, n in reps:
            c = t.count(old)
            assert c == n, (name, old, c)
            t = t.replace(old, new)
            print(f"{name}: '{old[:50]}' -> '{new[:50]}' ({c})")
        p.write_text(t, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
