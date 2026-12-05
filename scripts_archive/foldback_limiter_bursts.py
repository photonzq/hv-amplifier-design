"""Where the current limiter rings in the stored fault runs of foldback_sim.py (run once; no simulation), as quoted in
Section 5.13 and Section 7's item 13: windows of 0.5 us in which the output transistor's current, less a straight line
fitted over the window, swings by more than 50 mA, grouped into bursts with their start, end and current range.

Run from the scripts folder after foldback_sim.py:  python foldback_limiter_bursts.py
"""
from pathlib import Path

import numpy as np

root = Path.cwd().parent / "sim" / "runs" / "foldback"


def bursts(path, t0, t_end=None, win=0.5e-6, thr=0.05):
    d = np.loadtxt(path, skiprows=1)
    t, i = d[:, 0], d[:, 1] - d[:, 2]
    t_end = t_end or t[-1]
    on = []
    for a in np.arange(t0 + 0.2e-6, t_end, win):
        w = (t >= a) & (t < a + win)
        if np.count_nonzero(w) < 6:
            continue
        fit = np.polyval(np.polyfit(t[w] - a, i[w], 1), t[w] - a)
        if np.ptp(i[w] - fit) > thr:
            on.append((a, float(i[w].min()), float(i[w].max())))
    if not on:
        return "none"
    groups, cur = [], [on[0]]
    for x in on[1:]:
        if x[0] - cur[-1][0] <= win * 1.01:
            cur.append(x)
        else:
            groups.append(cur)
            cur = [x]
    groups.append(cur)
    return "; ".join(f"{(g[0][0] - t0) * 1e6:.1f}-{(g[-1][0] + win - t0) * 1e6:.1f} us, "
                     f"{min(x[1] for x in g):.2f}..{max(x[2] for x in g):.2f} A" for g in groups)


for key in ("A", "A10", "A_foldz10", "A10_foldz10", "A_foldzd", "A10_foldzd", "A_cl", "A10_cl", "A_foldzdl", "A10_foldzdl"):
    for run, t0, t_end in (("short_50V", 1e-6, None), ("short_100V", 1e-6, None), ("bigstep_1uF", 10e-6, 400e-6)):
        f = root / key / run / ("step.txt" if "bigstep" in run else "short.txt")
        if f.exists():
            print(f"{key:12s} {run:12s}: {bursts(f, t0, t_end)}")
