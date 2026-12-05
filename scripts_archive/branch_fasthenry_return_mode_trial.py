from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
reps = [
("def branch_geometry(g, bd, start, end, pitch, margin, void_margin=0.0):",
 "def branch_geometry(g, bd, start, end, pitch, margin, void_margin=0.0, ret=False, tag=\"\"):"),
("""    for name, z, cts, cut in (("L2", bd.z_l2, contacts2, cut2), ("L3", bd.z_l3, contacts3, cut3)):
        gb.plane(Plane(name, "z", z, (x0, x1), (y0, y1), bd.t_in, pitch, net="gnd", nhinc=3, rh=2.0,
                       holes=holes + cut, contacts=cts, in_capacitance_model=False))
    return gb, ch, n_st
""",
"""    port, closure = (start, end), None
    if ret:
        port, closure = close_through_planes(g, gb, bd, start, end, holes, cut2, cut3, contacts2, contacts3, tag)
    for name, z, cts, cut in (("L2", bd.z_l2, contacts2, cut2), ("L3", bd.z_l3, contacts3, cut3)):
        gb.plane(Plane(name, "z", z, (x0, x1), (y0, y1), bd.t_in, pitch, net="gnd", nhinc=3, rh=2.0,
                       holes=holes + cut, contacts=cts, in_capacitance_model=False))
    return gb, ch, n_st, port, closure


def _inside(x, y, holes, cuts):
    for h in holes:
        if (x - h[1][0]) ** 2 + (y - h[1][1]) ** 2 < (h[2] + 0.15) ** 2:
            return True
    for c in cuts:
        if c[1][0] - 0.15 < x < c[1][1] + 0.15 and c[2][0] - 0.15 < y < c[2][1] + 0.15:
            return True
    return False


def close_through_planes(g, gb, bd, start, end, holes, cut2, cut3, contacts2, contacts3, tag):
    \"\"\"The branch closed through the planes, as the closed form assumes: the port spans the gap from
    one end of the branch to the plane beneath (or above) it, and the other end is joined to the
    plane by a via (or, inside a package, by a vertical wire of the via's size).  An end that lies
    on copper takes the via; a plane node that would fall into a clearance hole or cut-out moves
    along +y until it lies 0.15 mm clear of it.  Returns the port and the closure, which the closed
    form adds to the layout.\"\"\"
    def on_copper(p):
        return any(abs(p[2] - z) < 1e-6 for z in (bd.z_top, bd.z_bot, bd.z_l2, bd.z_l3))

    pa, pb = g.nodes[start].p, g.nodes[end].p
    P, Q = (start, end) if (on_copper(pb) or not on_copper(pa)) else (end, start)

    def plane_node(name, p):
        z, cts, cuts = (bd.z_l2, contacts2, cut2) if p[2] > bd.z_l2 + 1e-9 else (bd.z_l3, contacts3, cut3)
        x, y = p[0], p[1]
        k = 0
        while _inside(x, y, holes, cuts) and k < 100:
            y += 0.1
            k += 1
        gb.node(name, (x, y, z))
        cts[name] = (x, y)
        return name, (x, y, z)

    qp = g.nodes[Q].p
    closure = None
    if abs(qp[2] - bd.z_l2) < 1e-6 or abs(qp[2] - bd.z_l3) < 1e-6:
        (contacts2 if abs(qp[2] - bd.z_l2) < 1e-6 else contacts3)[Q] = (qp[0], qp[1])
    else:
        rq, rpos = plane_node(f"RETQ{tag}", qp)
        sq, sig = FH_tube(bd)
        gb.seg(f"RETQ{tag}_v", Q, rq, sq, sq, "sig", sigma=sig, kind="via", part="closure")
        closure = dict(node=Q, ret=rq, pos=rpos, w=sq, sigma=sig)
    rp, _ = plane_node(f"RETP{tag}", g.nodes[P].p)
    return (P, rp), closure
"""),
("""    names = rest or ["NPN driver base", "NPN driver emitter", "NPN output emitter", "NPN collector"]
    out = {}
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
        out[name] = dict(fasthenry_nH=l_nh, closed_form_nH=closed, stitching_vias=n_st, pitch=pitch, margin=margin,
                         seconds=round(time.time() - t, 1))
        print(f"{board} {name:22s} FastHenry {l_nh:7.2f} nH   closed form {closed:7.2f} nH   "
              f"({100 * (closed / l_nh - 1):+.1f} %)   {n_st} stitching vias, pitch {pitch} mm, {time.time() - t:.0f} s")
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / "branch_checks.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    old.setdefault(board + (f", node cut-out {void_margin:g} mm" if void_margin else ""), {}).update(out)
    path.write_text(json.dumps(old, indent=1), encoding="utf-8", newline="\\n")
    print("written", path)
""",
"""    ret = "--return" in args[1:]
    names = rest or ["NPN driver base", "NPN driver emitter", "NPN output emitter", "NPN collector"]
    key = (board + (", return in the planes" if ret else "")
           + (f", node cut-out {void_margin:g} mm" if void_margin else ""))
    void = VOID_NETS if void_margin else ()
    RUNS.mkdir(parents=True, exist_ok=True)
    path = RUNS / "branch_checks.json"
    for k, name in enumerate(names):
        half, br = name.split(" ", 1)
        a, b, _ = IB.branch_defs(half)[br]
        gb, ch, n_st, port, closure = branch_geometry(g, bd, a, b, pitch, margin, void_margin, ret and four,
                                                      tag=str(k))
        if not four:
            closed = IB.branch(g, a, b)["total"]
        elif not ret:
            closed = IB.branch4(g, bd, a, b, void=void)["total"]
        elif closure is None:
            closed = IB.branch4(g, bd, port[0], b if port[0] == a else a, void=void)["total"]
        else:
            # the closed form of the same closed loop: the closure is added to the layout
            g.node(closure["ret"], closure["pos"])
            g.seg(f"{closure['ret']}_v", closure["node"], closure["ret"], closure["w"], closure["w"], "sig",
                  sigma=closure["sigma"], kind="via", part="closure")
            closed = IB.branch4(g, bd, port[0], closure["ret"], void=void)["total"]
        stem = (f"{board}_{name.replace(' ', '_')}" + ("_return" if ret else "")
                + (f"_void{void_margin:g}" if void_margin else ""))
        t = time.time()
        res = FH.solve(gb, RUNS, stem, F_HZ, ports=[(port[0], port[1], "branch")], exclude_kinds=(),
                       rule=FH.policy(F_HZ, 2))
        l_nh = float(res["L"][0, 0, 0]) * 1e9
        rec = dict(fasthenry_nH=l_nh, closed_form_nH=closed, stitching_vias=n_st, pitch=pitch, margin=margin,
                   port=list(port), closure=(closure["node"] if closure else None), seconds=round(time.time() - t, 1))
        print(f"{key}: {name:22s} FastHenry {l_nh:7.2f} nH   closed form {closed:7.2f} nH   "
              f"({100 * (closed / l_nh - 1):+.1f} %)   {n_st} stitching vias, port {port[0]} to {port[1]}, "
              f"closure at {closure['node'] if closure else '-'}, pitch {pitch} mm, {time.time() - t:.0f} s",
              flush=True)
        old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        old.setdefault(key, {})[name] = rec
        path.write_text(json.dumps(old, indent=1), encoding="utf-8", newline="\\n")
    print("written", path)
"""),
("With --void=M (four layers),",
 "With --return (four layers), the branch is closed through the planes as the closed form assumes:\\n"
 "the port spans the gap from one end to the plane beneath it, and the other end is joined to the\\n"
 "plane by a via (close_through_planes); the closed form is then taken over the same closed loop.\\n"
 "Without it, the planes carry only the currents that the branch induces in them.\\n\\nWith --void=M (four layers),"),
("[--pitch=P] [--margin=M] [--void=M]", "[--pitch=P] [--margin=M] [--void=M] [--return]"),
]
for a, b in reps:
    if a not in s:
        raise SystemExit("not found: " + a[:80])
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
