"""One-off edit: the RB1 values found by ../scripts/clamp_bias.py (50 mA of output idle
current with the clamp across the drivers' link) written into the scripts that hold them.
Each replacement is checked for its expected count and printed.

Usage: python set_clamp_rb1.py <scripts folder>
"""
import sys
from pathlib import Path

EDITS = {
    "hvamp_sim.py": [('rb1="2758", ilim=1', 'rb1="2782", ilim=1', 1),
                     ('rb1="2722", ilim=1', 'rb1="2746", ilim=1', 1)],
    "parallel_sim.py": [('vcp="KSA1381", rb1="2718")', 'vcp="KSA1381", rb1="2740")', 1),
                        ('rd=100, rb1="2687")', 'rd=100, rb1="2752")', 1)],
    "node_impedance.py": [('rb1="2.72k"', 'rb1="2.742k"', 1), ('rb1="2.8k"', 'rb1="2.827k"', 1)],
    "pole_budget.py": [('rb1="2.72k"', 'rb1="2.742k"', 1), ('rb1="2.8k"', 'rb1="2.827k"', 1)],
    "pole_plan.py": [('rb1="2.72k"', 'rb1="2.742k"', 1)],
    "servo_check.py": [('rb1="2.72k"', 'rb1="2.742k"', 1)],
    "value_rationale_numbers.py": [('rb1="2.72k"', 'rb1="2.742k"', 1), ('rb1="2.8k"', 'rb1="2.827k"', 1)],
    "make_figures.py": [("_rb12.72k_", "_rb12.742k_", 1), ("_rb12.8k_", "_rb12.827k_", 1)],
    "distortion_trace.py": [("_rb12.72k_", "_rb12.742k_", 1)],
}


def main(folder):
    for name, reps in EDITS.items():
        p = folder / name
        t = p.read_text(encoding="utf-8")
        for old, new, n in reps:
            c = t.count(old)
            assert c == n, (name, old, c)
            t = t.replace(old, new)
            print(f"{name}: '{old}' -> '{new}' ({c})")
        p.write_text(t, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
