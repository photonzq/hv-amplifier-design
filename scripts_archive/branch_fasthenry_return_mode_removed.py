from pathlib import Path
import re
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")


def cut(s, a, b, new):
    i, j = s.index(a), s.index(b)
    return s[:i] + new + s[j:]


s = s.replace("""With --return (four layers), the branch is closed through the planes as the closed form assumes:
the port spans the gap from one end to the plane beneath it, and the other end is joined to the
plane by a via (close_through_planes); the closed form is then taken over the same closed loop.
Without it, the planes carry only the currents that the branch induces in them.

""", "")
s = s.replace(" [--void=M] [--return]", " [--void=M]")
s = s.replace("def branch_geometry(g, bd, start, end, pitch, margin, void_margin=0.0, ret=False, tag=\"\"):",
              "def branch_geometry(g, bd, start, end, pitch, margin, void_margin=0.0):")
s = cut(s, "    port, closure = (start, end), None\n", "def FH_tube(bd):",
        """    for name, z, cts, cut in (("L2", bd.z_l2, contacts2, cut2), ("L3", bd.z_l3, contacts3, cut3)):
        gb.plane(Plane(name, "z", z, (x0, x1), (y0, y1), bd.t_in, pitch, net="gnd", nhinc=3, rh=2.0,
                       holes=holes + cut, contacts=cts, in_capacitance_model=False))
    return gb, ch, n_st


""")
s = cut(s, "    ret = \"--return\" in args[1:]\n", "if __name__ == \"__main__\":",
        """    names = rest or ["NPN driver base", "NPN driver emitter", "NPN output emitter", "NPN collector"]
    key = board + (f", node cut-out {void_margin:g} mm" if void_margin else "")
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / "branch_checks.json"
    for name in names:
        half, br = name.split(" ", 1)
        a, b, _ = IB.branch_defs(half)[br]
        gb, ch, n_st = branch_geometry(g, bd, a, b, pitch, margin, void_margin)
        closed = (IB.branch(g, a, b)["total"] if not four else
                  IB.branch4(g, bd, a, b, void=(VOID_NETS if void_margin else ()))["total"])
        stem = f"{board}_{name.replace(' ', '_')}" + (f"_void{void_margin:g}" if void_margin else "")
        t = time.time()
        res = FH.solve(gb, RUNS, stem, F_HZ, ports=[(a, b, "branch")], exclude_kinds=(),
                       rule=FH.policy(F_HZ, 2))
        l_nh = float(res["L"][0, 0, 0]) * 1e9
        rec = dict(fasthenry_nH=l_nh, closed_form_nH=closed, stitching_vias=n_st, pitch=pitch, margin=margin,
                   seconds=round(time.time() - t, 1))
        print(f"{key}: {name:22s} FastHenry {l_nh:7.2f} nH   closed form {closed:7.2f} nH   "
              f"({100 * (closed / l_nh - 1):+.1f} %)   {n_st} stitching vias, pitch {pitch} mm, {time.time() - t:.0f} s",
              flush=True)
        # saved after every branch, so that an interrupted run keeps what it has
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        old.setdefault(key, {})[name] = rec
        path.write_text(json.dumps(old, indent=1), encoding="utf-8", newline="\\n")
    print("written", path)


""")
assert "close_through_planes" not in s and "--return" not in s and "ret and four" not in s
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
