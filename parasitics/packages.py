"""Packages and parts, each built from its drawing into segments (current paths) and solids.

Sources of the dimensions
-------------------------
* TO-220: onsemi case 221A, issue AL, document 98ASB42148B (5 Feb 2025), the package drawing on
  p. 5 of the MJE15034/MJE15035 data sheet (Rev. 7), nominal values in mm:
  - side view: A (overall thickness) 4.45, A1 (tab thickness) 1.28, A2 2.42 from the lead's back
    face (the face towards the tab) to the tab's back, so the lead's centre lies A2 + c/2 = 2.665
    from the tab's back; c (lead thickness) 0.49;
  - front view: D (width of tab and moulding) 10.10, E (tab and moulding height) 15.12, H1 (tab
    above the moulding) 6.22, the mounting hole of diameter P 3.85 with its centre Q 2.79 below the
    tab's top edge, b (shoulder width) 1.34, b1 (lead width) 0.80, L1 (shoulder length) 3.45,
    e (pitch) 2.54;
  - rear view: the tab's back is bare metal over the full width above the moulding, and within the
    moulding over D1 8.63 wide down to E1 12.78 below the tab's top edge; the moulding covers the
    tab's edges beside that and the lowest E - E1 = 2.34 of the back.
  Style 1: pin 1 base, pin 2 collector, pin 3 emitter, tab collector (MJE15034/MJE15035 data sheet,
  p. 1).
* TO-126: onsemi case 340AS, issue O, document 98AON13817G (30 Sep 2016), the package drawing on
  p. 5 of the KSC3503 data sheet (Rev. 3): body 7.70-8.30 x 10.80-11.20 x 3.05-3.45, lead width
  0.65-0.85 and thickness 0.45-0.60 for all three leads ("3X"), pitch 2.29; the lead's back face
  lies 1.55-1.95 from the mounting face and its front face (1.00) from the front face; the mounting
  hole has a diameter of 3.20 and its centre lies 3.80-4.00 below the top (the middle of each range
  is used).  Only the middle lead (pin 2, the collector) widens to 1.50-1.70 below the body (top
  view: this width alone lacks "3X").  Its wide part ends 3.20 below the body: the terminal-length
  table's E (body to lead tip) minus D (end of the taper to the tip) is 3.20 at the midpoints for
  every lead-length option, and the "14.20 MAX" from the body's top to the end of the taper allows
  at most 3.0-3.4 below an 11.0 body.  The drawn taper at 45 degrees takes (1.60 - 0.75)/2 = 0.43 of
  it, so the lead is 1.60 wide for about 2.78 below the body; the model uses one step of 3.0, which
  keeps the mean width over the 3.20.  The mounting face is taken to be the one without the
  ejector-pin marks, since the marking face (p. 1) carries them; the drawing's hidden line 0.30
  inside the mounting face is taken as the back of the die paddle (the drawing does not show the
  paddle, so this remains an assumption).  Pin 1 emitter, pin 2 collector, pin 3 base (KSC3503
  data sheet, p. 1).
* TO-92: onsemi case 29-11, issue AM, document 98ASB42022B (09 Mar 2007), the straight-lead bulk
  package on p. 7 of the 2N3903/2N3904 data sheet (2N3903/D, Rev. 9): A (width) 4.45-5.20,
  B (height above the seating plane) 4.32-5.33, C (depth, flat face to back) 3.18-4.19, N (from the
  leads' centre line to the round back, which is a half-cylinder of that radius about the middle
  lead) 2.04-2.66, D (lead width along the row) 0.407-0.533, J (lead thickness) 0.39-0.50, G
  (pitch) 1.15-1.39 with 1.27 nominal; the middle of each range is used, so the flat face lies
  C - N = 1.335 in front of the leads' centre line.  The round back is modelled as a box.  Style 1:
  pin 1 emitter, pin 2 base, pin 3 collector.  Fairchild-heritage parts (case 135AN) differ by less
  than 0.1 in every dimension except N (2.19 to the leads' centre line).
* SOT-23: onsemi case 318, issue AU, document 98ASB42226B (14 Aug 2024), p. 7 of the MMBT3904L and
  MMBT3906L data sheets (MMBT3904LT1/D Rev. 14, MMBT3906LT1/D Rev. 14): D 2.90, E 1.30, A 1.00,
  A1 (stand-off) 0.06, e 1.90, b (lead width) 0.44, c (lead thickness) 0.14; the recommended
  mounting footprint's pads are 0.56 wide and 0.95 long, 2.90 across their outer ends, so their
  centres lie 0.975 either side of the body's centre line.  Style 6: pin 1 base, pin 2 emitter,
  pin 3 collector.
* Holes are modelled as squares of the same area, side d sqrt(pi)/2 for a hole of diameter d,
  since every solid is an axis-aligned box.
* Chip resistors: Vishay D/CRCW e3 data sheet (document 20035, revision 14-Apr-2026, p. 11), the
  nominal length L, width W, height H, bottom wrap T1 and top wrap T2 of each size, and for the
  2512 also the data sheet's reflow solder pads (G 4.75, Y 1.45, X 3.50 mm).  Pads of 0603-1210:
  Vishay document 28950 (revision 12-Jul-2022, p. 1), the land patterns based on IPC-7351 for
  reflow soldering (G gap, Y pad length along the part, X pad width across it).
* The 1210 multilayer capacitor's body (3.2 x 2.5 x 2.5 mm, terminations 0.5 mm) is an assumption
  until a part is chosen; its pads are 28950's 1210 land pattern.

Assumptions (not published by the makers)
-----------------------------------------
* The inside of the TO-220 and TO-126: the leads run on into the moulding as posts, the collector
  post joins the tab (TO-220) or the die paddle (TO-126), and bond wires run from the base and
  emitter posts to the die.  Post lengths, die positions and wire diameters are stated in the
  parameters below; the TO-220 path is checked against the 7.5 nH (outer lead) and 4.5 nH (tab and
  middle lead) that Vishay's IRF830 data sheet (document 91063 Rev. D, p. 2) gives from 6 mm out on
  the lead to the die (checks.py).
* A chip part's current path is its two terminations and its body, taken as one block between
  them; a 1210 capacitor's internal electrodes are taken as that block.

The tabs and paddles in the inductance model
--------------------------------------------
The collector current flows from the collector post into the tab (TO-220) or the die paddle
(TO-126) and through it to the die, and the loops of the base and emitter in front of the tab
induce currents in it.  For FastHenry the tab and the paddle are therefore planes (geometry.Plane,
kind 'tab' or 'paddle') with the outline of their solids, the mounting hole as a round hole, and
two contacts: where the collector strap meets the tab, and the middle of the die.  The planes stand
normal to y at the middle of the metal's thickness.  The filaments through the thickness
(``tab_nhinc``, ratio ``tab_rh``, parameters of TO220 and TO126) put the outermost one at about the
skin depth of the lead frame at 100-300 MHz, so that the induced currents can flow at the surfaces;
``tab_pitch`` is the node spacing.  These three set the discretisation, not the package, and
checks.check8 varies them.  The capacitance model keeps the solids, so the planes are marked as not
part of it.  With ``tab_plane=False`` a tab is the single strip from the strap to the die (segment
kind 'plate') that the first version of the model used.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .geometry import (SIGMA_AL, SIGMA_AU, SIGMA_CU, SIGMA_LEADFRAME, Geometry, Plane, square_for_tube,
                       square_for_wire)



@dataclass(frozen=True)
class Board:
    h_d: float = 1.53       # dielectric thickness of a 1.6 mm board with 35 um foils
    t_cu: float = 0.035
    eps_r: float = 4.2      # Isola 370HR at 0.1-1 GHz (panels.EPS_R)

    @property
    def z_top(self) -> float:
        """Mid-height of the top copper."""
        return self.t_cu / 2

    @property
    def z_bot(self) -> float:
        """Mid-height of the bottom copper."""
        return -self.h_d - self.t_cu / 2


@dataclass(frozen=True)
class Board4:
    """A four-layer board, L1 (top) - prepreg - L2 - core - L3 - prepreg - L4 (bottom), with ground
    planes on L2 and L3.  z = 0 is the top surface of the dielectric under L1, as for Board.  The
    stack-ups are JLCPCB's standard 1.6 mm builds (STACKUPS; JLCPCB, "Controlled Impedance PCB Layer
    Stackup", jlcpcb.com/impedance, read on 8 November 2026): 35 um outer copper, 15.2 um inner copper,
    one ply of prepreg between each outer layer and its plane, and core of dielectric constant 4.6."""
    name: str = "JLC04161H-7628"
    h_pp: float = 0.2104        # prepreg between L1 and L2 (and between L3 and L4)
    eps_pp: float = 4.4
    h_core: float = 1.065
    eps_core: float = 4.6
    t_cu: float = 0.035         # outer copper
    t_in: float = 0.0152        # inner copper

    @property
    def h_d(self) -> float:
        """Dielectric and inner copper between the outer copper layers."""
        return 2 * self.h_pp + 2 * self.t_in + self.h_core

    @property
    def eps_r(self) -> float:
        return self.eps_pp

    @property
    def z_top(self) -> float:
        return self.t_cu / 2

    @property
    def z_bot(self) -> float:
        return -self.h_d - self.t_cu / 2

    @property
    def z_l2(self) -> float:
        """Mid-height of L2."""
        return -self.h_pp - self.t_in / 2

    @property
    def z_l3(self) -> float:
        """Mid-height of L3."""
        return -self.h_pp - self.t_in - self.h_core - self.t_in / 2

    @property
    def z_l2_face(self) -> float:
        """L2's surface towards L1, where the image plane of the top side lies."""
        return -self.h_pp

    @property
    def z_l3_face(self) -> float:
        """L3's surface towards L4, where the image plane of the bottom side lies."""
        return -self.h_pp - 2 * self.t_in - self.h_core


# JLCPCB's standard 1.6 mm four-layer stack-ups with one ply of prepreg (Board4's docstring)
STACKUPS = {
    "JLC04161H-7628": Board4("JLC04161H-7628", 0.2104, 4.4, 1.065),
    "JLC04161H-2116": Board4("JLC04161H-2116", 0.1164, 4.16, 1.265),
    "JLC04161H-3313": Board4("JLC04161H-3313", 0.0994, 4.1, 1.265),
    "JLC04161H-1080": Board4("JLC04161H-1080", 0.0764, 3.91, 1.265),
}


@dataclass(frozen=True)
class TO220:
    A: float = 4.45
    A1: float = 1.28
    A2: float = 2.42            # from the lead's back face to the tab's back
    b: float = 1.34
    b1: float = 0.80
    c: float = 0.49
    D: float = 10.10
    D1: float = 8.63            # width of the tab's bare back within the moulding
    E: float = 15.12
    E1: float = 12.78           # the bare back reaches this far below the tab's top edge
    H1: float = 6.22
    L1: float = 3.45
    P: float = 3.85             # diameter of the mounting hole
    Q: float = 2.79             # from the tab's top edge to the hole's centre
    e: float = 2.54
    # assumptions (inside)
    post: float = 2.5           # base and emitter posts run 2.5 mm into the moulding
    c_post: float = 2.6         # the collector post joins the tab 2.6 mm above the moulding's bottom,
    #                             just above the lower edge of the tab's bare back (E - E1 = 2.34)
    die_z: float = 4.2          # die pads 4.2 mm above the moulding's bottom
    die: float = 3.0            # die edge length
    die_t: float = 0.25
    pad_dx: float = 0.6         # base and emitter pads 0.6 mm either side of the die's centre line
    d_wire_e: float = 0.38      # emitter bond wire, aluminium
    d_wire_b: float = 0.25      # base bond wire, aluminium
    tab_path_w: float = 6.0     # width of the tab's current path from the collector post to the die
    hole: float = 1.3           # finished board hole: the lead's largest section 0.96 x 0.61 (diagonal 1.14)
    #                             plus 0.15
    # discretisation of the tab's plane (module docstring): 7 filaments through the 1.28 mm with the
    # ratio 5 make the outermost 1.28 / (2 (1 + 5 + 25) + 125) = 6.8 um, against a skin depth of the
    # lead frame (37.7 MS/m) of 8.2 um at 100 MHz and 4.7 um at 300 MHz
    tab_pitch: float = 0.5
    tab_nhinc: int = 7
    tab_rh: float = 5.0


@dataclass(frozen=True)
class TO126:
    Wb: float = 8.0
    Hb: float = 11.0
    Tb: float = 3.25
    lead_w: float = 0.75
    lead_t: float = 0.525
    shoulder_w: float = 1.60
    shoulder_l: float = 3.0      # one step for the 3.20 wide part with its taper (module docstring)
    shoulder_pins: tuple = ("C",)    # only the middle lead (the collector) has the wide part
    lead_back: float = 1.75      # from the mounting face to the lead's back face
    e: float = 2.29
    mount_hole: float = 3.20     # diameter of the mounting hole
    mount_hole_z: float = 3.90   # from the top of the body to the hole's centre
    # assumptions (inside)
    post: float = 2.0
    c_post: float = 1.5
    paddle_y: float = 0.55       # paddle centre from the mounting face
    paddle_t: float = 0.5
    paddle_path_w: float = 4.0
    die_z: float = 5.0
    die: float = 1.0
    die_t: float = 0.25
    pad_dx: float = 0.3
    d_wire: float = 0.030        # gold bond wires
    hole: float = 1.2            # finished board hole: the lead's largest section 0.85 x 0.60 (diagonal 1.04)
    #                              plus 0.15
    # discretisation of the paddle's plane: 7 filaments through the 0.5 mm with the ratio 5 make the
    # outermost 0.5 / 187 = 2.7 um
    tab_pitch: float = 0.5
    tab_nhinc: int = 7
    tab_rh: float = 5.0


def via(g: Geometry, name: str, x: float, y: float, net: str, board: Board, drill: float = 0.4,
        plating: float = 0.025, top: str | None = None, bottom: str | None = None,
        bottom_z: float | None = None) -> tuple[str, str]:
    """A plated via from the top copper to the bottom copper, as one square segment (geometry.py).
    ``drill`` is the finished hole.  The default is the standard via of 0.4 mm finished hole and
    0.8 mm pad: in Eurocircuits' classification table (07/05/2024, refs/pcb_rules/) a plated hole is
    drilled with a tool 0.10 mm larger than its finished size, so 0.5 mm, which is drill class B, and
    the annular ring is (0.8 - 0.5)/2 = 0.15 mm, which is pattern class 5; both are in their standard
    services, and it is also the default via of KiCad.  The plating thickness is an assumption; the
    via's inductance hardly depends on it.  ``bottom_z``: where the via's current leaves it, if not at
    the bottom copper (a ground via of a four-layer board ends at the L2 plane, Board4.z_l2)."""
    zb = board.z_bot if bottom_z is None else bottom_z
    s, sig = square_for_tube(drill + 2 * plating, plating, SIGMA_CU, length=board.z_top - zb)
    nt = g.node(top or f"{name}_top", (x, y, board.z_top))
    nb = g.node(bottom or f"{name}_bot", (x, y, zb))
    g.seg(f"{name}_v", nt, nb, s, s, net, sigma=sig, kind="via", part=name)
    return nt, nb


def pad(g: Geometry, name: str, x: tuple, y: tuple, net: str, board: Board, part: str = "") -> None:
    """A copper pad on the top layer, drawn and used by the capacitance model (no current path)."""
    g.solid(name, x, y, (0.0, board.t_cu), "conductor", net, label="pad", part=part)


def hole_side(d: float) -> float:
    """Side of the square with the area of a round hole of diameter d."""
    return d * math.sqrt(math.pi) / 2


def plate_with_hole(g: Geometry, name: str, x: tuple, y: tuple, z: tuple, hole_x: float, hole_z: float,
                    side: float, kind: str, what: str, label: str, part: str) -> None:
    """A box standing in an x-z plane with a square hole through it along y, as up to four boxes:
    left and right of the hole over the full height, and below and above it between them."""
    hx0, hx1 = hole_x - side / 2, hole_x + side / 2
    hz0, hz1 = hole_z - side / 2, hole_z + side / 2
    pieces = (("l", (x[0], hx0), z), ("r", (hx1, x[1]), z), ("b", (hx0, hx1), (z[0], min(hz0, z[1]))),
              ("t", (hx0, hx1), (max(hz1, z[0]), z[1])))
    for tag, xs, zs in pieces:
        if xs[1] - xs[0] > 1e-9 and zs[1] - zs[0] > 1e-9:
            g.solid(f"{name}_{tag}", xs, y, zs, kind, what, label=label, part=part)


def to220_body(g: Geometry, ref: str, x0: float, y_back: float, z_b: float, net: str, p: TO220) -> None:
    """The TO-220's tab and moulding as boxes, after the drawing (module docstring).  The tab lies
    in y_back < y < y_back + A1: above the moulding over the full width D, with the mounting hole;
    within the moulding over D1, from E - E1 above the moulding's bottom to the moulding's top.  The
    moulding fills the rest: the block in front of the tab, and in the tab's layer the strips beside
    the bare back and below it."""
    y_tab = (y_back, y_back + p.A1)
    z_top, z_mould, z_bare = z_b + p.E, z_b + p.E - p.H1, z_b + p.E - p.E1
    xl, xr = x0 - p.D / 2, x0 + p.D / 2
    plate_with_hole(g, f"{ref}_tab", (xl, xr), y_tab, (z_mould, z_top), x0, z_top - p.Q, hole_side(p.P),
                    "conductor", net, "tab", ref)
    g.solid(f"{ref}_tab_m", (x0 - p.D1 / 2, x0 + p.D1 / 2), y_tab, (z_bare, z_mould), "conductor", net,
            label="tab", part=ref)
    g.solid(f"{ref}_mould", (xl, xr), (y_back + p.A1, y_back + p.A), (z_b, z_mould), "dielectric", "mould",
            label="mould", part=ref)
    for tag, xs, zs in (("l", (xl, x0 - p.D1 / 2), (z_bare, z_mould)), ("r", (x0 + p.D1 / 2, xr), (z_bare, z_mould)),
                        ("b", (xl, xr), (z_b, z_bare))):
        g.solid(f"{ref}_mould_{tag}", xs, y_tab, zs, "dielectric", "mould", label="mould", part=ref)


def to220_tab_plane(ref: str, x0: float, y_back: float, z_b: float, net: str, p: TO220, contacts: dict) -> Plane:
    """The TO-220's tab as a plane for FastHenry (module docstring), with the outline of the solids of
    to220_body: the full width D above the moulding, with the mounting hole, and D1 within it down to
    E - E1 above the moulding's bottom.  The two lower corners outside D1 are holes of the plane."""
    z_top, z_mould, z_bare = z_b + p.E, z_b + p.E - p.H1, z_b + p.E - p.E1
    xl, xr = x0 - p.D / 2, x0 + p.D / 2
    holes = [("circle", (x0, z_top - p.Q), p.P / 2),
             ("rect", (xl, x0 - p.D1 / 2), (z_bare, z_mould)), ("rect", (x0 + p.D1 / 2, xr), (z_bare, z_mould))]
    return Plane(f"{ref}_tab", "y", y_back + p.A1 / 2, (xl, xr), (z_bare, z_top), p.A1, p.tab_pitch, net=net,
                 sigma=SIGMA_LEADFRAME, nhinc=p.tab_nhinc, rh=p.tab_rh, holes=holes, contacts=contacts, kind="tab",
                 part=ref, in_capacitance_model=False)


def to220_transistor(g: Geometry, ref: str, x0: float, y_back: float, z_b: float, nets: dict, board: Board,
                     pkg: TO220 = TO220(), bottom_pins: tuple = (), tab_plane: bool = True) -> dict:
    """A TO-220 transistor standing on the board with its tab's back at y = y_back (against an
    insulating pad on the heat sink), its moulding's bottom at height z_b and its leads straight
    down through the board.  ``nets`` maps 'B', 'C', 'E' to net names.  Pin 1 (base) lies at +x,
    which is the left as seen from the front, as in the drawing.  Returns the node names: the pins
    at the top copper ('B', 'C', 'E'), at the bottom copper for the pins listed in ``bottom_pins``
    ('C_bot' ...), and the die terminals ('die_B', 'die_C', 'die_E')."""
    p = pkg
    y_lead = y_back + p.A2 + p.c / 2
    xs = {"B": x0 + p.e, "C": x0, "E": x0 - p.e}
    out = {}
    for pin, x in xs.items():
        net = nets[pin]
        n_top = g.node(f"{ref}.{pin}", (x, y_lead, board.z_top))
        n_sh = g.node(f"{ref}.{pin}_sh", (x, y_lead, max(z_b - p.L1, board.z_top + 0.1)))
        n_b = g.node(f"{ref}.{pin}_body", (x, y_lead, z_b))
        g.seg(f"{ref}_{pin}_lead", n_top, n_sh, p.b1, p.c, net, sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
        g.seg(f"{ref}_{pin}_shoulder", n_sh, n_b, p.b, p.c, net, sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
        pad(g, f"{ref}_{pin}_pad", (x - 1.0, x + 1.0), (y_lead - 1.0, y_lead + 1.0), net, board, part=ref)
        out[pin] = n_top
        if pin in bottom_pins:
            s, sig = square_for_tube(p.hole + 0.05, 0.025, SIGMA_CU, length=board.z_top - board.z_bot)
            nb = g.node(f"{ref}.{pin}_bot", (x, y_lead, board.z_bot))
            g.seg(f"{ref}_{pin}_hole", n_top, nb, s, s, net, sigma=sig, kind="via", part=ref)
            out[f"{pin}_bot"] = nb
    # inside: base and emitter posts and bond wires
    y_die_top = y_back + p.A1 + p.die_t
    for pin, dx, d in (("B", +p.pad_dx, p.d_wire_b), ("E", -p.pad_dx, p.d_wire_e)):
        x = xs[pin]
        n_post = g.node(f"{ref}.{pin}_post", (x, y_lead, z_b + p.post))
        g.seg(f"{ref}_{pin}_post", f"{ref}.{pin}_body", n_post, p.b, p.c, nets[pin], sigma=SIGMA_LEADFRAME,
              kind="lead", part=ref)
        n_die = g.node(f"{ref}.die_{pin}", (x0 + dx, y_die_top, z_b + p.die_z))
        s, sig = square_for_wire(d, SIGMA_AL)
        g.seg(f"{ref}_{pin}_bond", n_post, n_die, s, s, nets[pin], sigma=sig, kind="bond", part=ref)
        out[f"die_{pin}"] = n_die
    # collector: post, strap to the tab's mid-plane, tab path up to the die
    y_tab = y_back + p.A1 / 2
    n_cp = g.node(f"{ref}.C_post", (x0, y_lead, z_b + p.c_post))
    g.seg(f"{ref}_C_post", f"{ref}.C_body", n_cp, p.b, p.c, nets["C"], sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
    n_ct = g.node(f"{ref}.C_tab", (x0, y_tab, z_b + p.c_post))
    g.seg(f"{ref}_C_strap", n_cp, n_ct, p.b, p.c, nets["C"], sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
    n_dc = g.node(f"{ref}.die_C", (x0, y_tab, z_b + p.die_z))
    if tab_plane:
        g.plane(to220_tab_plane(ref, x0, y_back, z_b, nets["C"], p,
                                {n_ct: (x0, z_b + p.c_post), n_dc: (x0, z_b + p.die_z)}))
    else:
        g.seg(f"{ref}_C_tab", n_ct, n_dc, p.tab_path_w, p.A1, nets["C"], sigma=SIGMA_LEADFRAME, kind="plate",
              part=ref)
    out["die_C"] = n_dc
    # solids: tab and moulding, die
    to220_body(g, ref, x0, y_back, z_b, nets["C"], p)
    g.solid(f"{ref}_die", (x0 - p.die / 2, x0 + p.die / 2), (y_back + p.A1, y_die_top),
            (z_b + p.die_z - p.die / 2, z_b + p.die_z + p.die / 2), "conductor", nets["C"], label="die", part=ref)
    return out


def to126_transistor(g: Geometry, ref: str, x0: float, y_back: float, z_b: float, nets: dict, board: Board,
                     pkg: TO126 = TO126(), bottom_pins: tuple = (), tab_plane: bool = True) -> dict:
    """A TO-126 transistor mounted like the TO-220 above.  Pin 1 (emitter) lies at +x.  With
    ``tab_plane`` the die paddle is a plane for FastHenry (module docstring); the mounting hole cuts
    through its top edge, so the plane is U-shaped, as the solids are."""
    p = pkg
    y_lead = y_back + p.lead_back + p.lead_t / 2
    xs = {"E": x0 + p.e, "C": x0, "B": x0 - p.e}
    out = {}
    for pin, x in xs.items():
        net = nets[pin]
        n_top = g.node(f"{ref}.{pin}", (x, y_lead, board.z_top))
        n_b = g.node(f"{ref}.{pin}_body", (x, y_lead, z_b))
        if pin in p.shoulder_pins:
            if z_b - p.shoulder_l < board.z_top + 0.1:
                raise ValueError(f"{ref}: the body stands {z_b} mm above the board, too low for the "
                                 f"{p.shoulder_l} mm wide part of the collector lead")
            n_sh = g.node(f"{ref}.{pin}_sh", (x, y_lead, z_b - p.shoulder_l))
            g.seg(f"{ref}_{pin}_lead", n_top, n_sh, p.lead_w, p.lead_t, net, sigma=SIGMA_LEADFRAME, kind="lead",
                  part=ref)
            g.seg(f"{ref}_{pin}_shoulder", n_sh, n_b, p.shoulder_w, p.lead_t, net, sigma=SIGMA_LEADFRAME,
                  kind="lead", part=ref)
        else:
            g.seg(f"{ref}_{pin}_lead", n_top, n_b, p.lead_w, p.lead_t, net, sigma=SIGMA_LEADFRAME, kind="lead",
                  part=ref)
        pad(g, f"{ref}_{pin}_pad", (x - 0.9, x + 0.9), (y_lead - 0.9, y_lead + 0.9), net, board, part=ref)
        out[pin] = n_top
        if pin in bottom_pins:
            s, sig = square_for_tube(p.hole + 0.05, 0.025, SIGMA_CU, length=board.z_top - board.z_bot)
            nb = g.node(f"{ref}.{pin}_bot", (x, y_lead, board.z_bot))
            g.seg(f"{ref}_{pin}_hole", n_top, nb, s, s, net, sigma=sig, kind="via", part=ref)
            out[f"{pin}_bot"] = nb
    y_pad_front = y_back + p.paddle_y + p.paddle_t / 2
    y_die_top = y_pad_front + p.die_t
    for pin, dx in (("E", +p.pad_dx), ("B", -p.pad_dx)):
        x = xs[pin]
        n_post = g.node(f"{ref}.{pin}_post", (x, y_lead, z_b + p.post))
        g.seg(f"{ref}_{pin}_post", f"{ref}.{pin}_body", n_post, p.lead_w, p.lead_t, nets[pin],
              sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
        n_die = g.node(f"{ref}.die_{pin}", (x0 + dx, y_die_top, z_b + p.die_z))
        s, sig = square_for_wire(p.d_wire, SIGMA_AU)
        g.seg(f"{ref}_{pin}_bond", n_post, n_die, s, s, nets[pin], sigma=sig, kind="bond", part=ref)
        out[f"die_{pin}"] = n_die
    y_pad = y_back + p.paddle_y
    n_cp = g.node(f"{ref}.C_post", (x0, y_lead, z_b + p.c_post))
    g.seg(f"{ref}_C_post", f"{ref}.C_body", n_cp, p.lead_w, p.lead_t, nets["C"], sigma=SIGMA_LEADFRAME,
          kind="lead", part=ref)
    n_ct = g.node(f"{ref}.C_paddle", (x0, y_pad, z_b + p.c_post))
    g.seg(f"{ref}_C_strap", n_cp, n_ct, p.lead_w, p.lead_t, nets["C"], sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
    n_dc = g.node(f"{ref}.die_C", (x0, y_pad, z_b + p.die_z))
    z_hole, side = z_b + p.Hb - p.mount_hole_z, hole_side(p.mount_hole)
    if tab_plane:
        g.plane(Plane(f"{ref}_paddle", "y", y_pad, (x0 - 3.0, x0 + 3.0), (z_b + p.c_post, z_b + p.c_post + 7.0),
                      p.paddle_t, p.tab_pitch, net=nets["C"], sigma=SIGMA_LEADFRAME, nhinc=p.tab_nhinc, rh=p.tab_rh,
                      holes=[("circle", (x0, z_hole), p.mount_hole / 2)],
                      contacts={n_ct: (x0, z_b + p.c_post), n_dc: (x0, z_b + p.die_z)}, kind="paddle", part=ref,
                      in_capacitance_model=False))
    else:
        g.seg(f"{ref}_C_paddle", n_ct, n_dc, p.paddle_path_w, p.paddle_t, nets["C"], sigma=SIGMA_LEADFRAME,
              kind="plate", part=ref)
    out["die_C"] = n_dc
    # moulding and paddle, both with the mounting hole (the paddle's outline is an assumption)
    plate_with_hole(g, f"{ref}_mould", (x0 - p.Wb / 2, x0 + p.Wb / 2), (y_back, y_back + p.Tb), (z_b, z_b + p.Hb),
                    x0, z_hole, side, "dielectric", "mould", "mould", ref)
    plate_with_hole(g, f"{ref}_paddle", (x0 - 3.0, x0 + 3.0), (y_pad - p.paddle_t / 2, y_pad + p.paddle_t / 2),
                    (z_b + p.c_post, z_b + p.c_post + 7.0), x0, z_hole, side, "conductor", nets["C"], "paddle", ref)
    return out


def to220_resistor(g: Geometry, ref: str, x0: float, y_back: float, z_b: float, nets: tuple, tab_net: str,
                   board: Board, pkg: TO220 = TO220(), t_alumina: float = 0.6, film_w: float = 3.0,
                   film_t: float = 0.02, film_z: float = 4.0, tab_plane: bool = True) -> dict:
    """A two-lead TO-220 power resistor (leads at pin 1 and pin 3) with its element as a straight
    film on an alumina layer over the tab.  The element's shape is an assumption; a real element
    meanders.  The film is modelled as copper, so the extraction gives the path's inductance and the
    netlist keeps the nominal resistance.  ``nets`` = (net at the +x lead, net at the -x lead).  The
    tab is insulated from the element, so its plane (``tab_plane``) has no contacts and carries only
    the currents that the element's loop induces in it."""
    p = pkg
    y_lead = y_back + p.A2 + p.c / 2
    y_film = y_back + p.A1 + t_alumina + film_t / 2
    out = {}
    tops = []
    for k, (pin, x, net) in enumerate((("1", x0 + p.e, nets[0]), ("2", x0 - p.e, nets[1]))):
        n_top = g.node(f"{ref}.{pin}", (x, y_lead, board.z_top))
        n_sh = g.node(f"{ref}.{pin}_sh", (x, y_lead, max(z_b - p.L1, board.z_top + 0.1)))
        n_b = g.node(f"{ref}.{pin}_body", (x, y_lead, z_b))
        g.seg(f"{ref}_{pin}_lead", n_top, n_sh, p.b1, p.c, net, sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
        g.seg(f"{ref}_{pin}_shoulder", n_sh, n_b, p.b, p.c, net, sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
        n_post = g.node(f"{ref}.{pin}_post", (x, y_lead, z_b + 2.0))
        g.seg(f"{ref}_{pin}_post", n_b, n_post, p.b, p.c, net, sigma=SIGMA_LEADFRAME, kind="lead", part=ref)
        n_t = g.node(f"{ref}.{pin}_term", (x, y_film, z_b + 2.0))
        g.seg(f"{ref}_{pin}_strap", n_post, n_t, p.b, p.c, net, sigma=SIGMA_CU, kind="lead", part=ref)
        n_f = g.node(f"{ref}.{pin}_film", (x, y_film, z_b + film_z))
        g.seg(f"{ref}_{pin}_term", n_t, n_f, 1.5, film_t, net, sigma=SIGMA_CU, wdir=(1, 0, 0), kind="term", part=ref)
        pad(g, f"{ref}_{pin}_pad", (x - 1.0, x + 1.0), (y_lead - 1.0, y_lead + 1.0), net, board, part=ref)
        out[pin] = n_top
        tops.append(n_f)
    g.seg(f"{ref}_film", tops[0], tops[1], film_w, film_t, nets[0], sigma=SIGMA_CU, wdir=(0, 0, 1), kind="body", part=ref)
    # tab and moulding as the transistor's (the resistor maker's drawing is not yet chosen), then
    # the alumina inside the moulding (listed later, so it wins where the two overlap)
    to220_body(g, ref, x0, y_back, z_b, tab_net, p)
    g.solid(f"{ref}_alumina", (x0 - 4.0, x0 + 4.0), (y_back + p.A1, y_back + p.A1 + t_alumina), (z_b + 1.0, z_b + 7.0),
            "dielectric", "alumina", label="alumina", part=ref)
    if tab_plane:
        g.plane(to220_tab_plane(ref, x0, y_back, z_b, tab_net, p, {}))
    return out


# Chip parts.  L along the part, W across, T height, a_top / a_bot the top and bottom wraps of the
# terminations, pads: w length along the part, l width across, s gap (Vishay G, Y, X).  Sources in
# the module docstring; the 1210 capacitor's body is an assumption.
CHIPS = {
    "0603": dict(L=1.55, W=0.85, T=0.45, a_top=0.30, a_bot=0.30, w=0.90, l=1.00, s=0.70),
    "0805": dict(L=2.00, W=1.25, T=0.50, a_top=0.30, a_bot=0.30, w=0.90, l=1.45, s=1.00),
    "1206": dict(L=3.20, W=1.60, T=0.55, a_top=0.40, a_bot=0.45, w=1.15, l=1.80, s=1.75),
    "2512": dict(L=6.30, W=3.15, T=0.60, a_top=0.60, a_bot=0.60, w=1.45, l=3.50, s=4.75),
    "1210": dict(L=3.20, W=2.50, T=2.50, a_top=0.50, a_bot=0.50, w=1.15, l=2.65, s=1.75),
}
T_TERM = 0.015     # termination metal thickness; no data sheet gives it (an assumption)
STANDOFF = 0.03    # solder between pad and bottom wrap; no data sheet gives it (an assumption)


def chip(g: Geometry, ref: str, xc: float, yc: float, axis: str, size: str, nets: tuple, board: Board,
         kind: str = "resistor") -> dict:
    """A two-terminal chip part centred at (xc, yc) on the top layer, its length along ``axis``
    ('x' or 'y'); net nets[0] at the lower coordinate along the axis, nets[1] at the higher one.

    Construction, as on the real part
    ---------------------------------
    * The body is a box of L x W x T, of alumina for a resistor and of ceramic for a capacitor,
      resting STANDOFF above the pads.
    * Each termination is metal of thickness T_TERM: an end cap over the whole end face, a top
      wrap of length a_top and a bottom wrap of length a_bot, and, for a capacitor, side wraps of
      length a_top on both long faces (a multilayer capacitor's terminations cover all four sides;
      a chip resistor's data sheet draws top and bottom wraps only).
    * Solder fills the stand-off under each bottom wrap.
    * A resistor's film lies on the top face between the top wraps.
    These are conductor and dielectric solids, used by the drawings and by the capacitance model;
    the film, whose potential varies along it, is left out of the capacitance model.

    For the inductance model the part is a current path: from each pad's centre along the pad to
    below the termination, up the termination, and across the part, along the film at the top for
    a resistor or through the middle of the body for a capacitor (whose internal electrodes carry
    the current over the whole height).  These segments have kind 'term' and 'body': the layout's
    extraction leaves the part out, so that its pads end the traces, and a separate extraction gives
    the mounted part's own inductance (fasthenry.part_inductance).

    Returns the node names of the two pad centres, '1' and '2'."""
    d = CHIPS[size]
    L, W, T, at, ab = d["L"], d["W"], d["T"], d["a_top"], d["a_bot"]
    t = T_TERM
    z0 = board.t_cu + STANDOFF          # body's lower face
    z1 = z0 + T                         # body's upper face

    def box(lo_along, hi_along, lo_across, hi_across):
        """(x-interval, y-interval) of a box given along/across the part, relative to its centre."""
        if axis == "x":
            return (xc + lo_along, xc + hi_along), (yc + lo_across, yc + hi_across)
        return (xc + lo_across, xc + hi_across), (yc + lo_along, yc + hi_along)

    def pt(along, z):
        return (xc + along, yc, z) if axis == "x" else (xc, yc + along, z)

    out = {}
    tops = []
    for k, sign in (("1", -1), ("2", +1)):
        net = nets[0] if k == "1" else nets[1]
        # pad
        off = sign * (d["s"] / 2 + d["w"] / 2)
        n_pad = g.node(f"{ref}.{k}", pt(off, board.z_top))
        bx, by = box(off - d["w"] / 2, off + d["w"] / 2, -d["l"] / 2, d["l"] / 2)
        pad(g, f"{ref}_{k}_pad", bx, by, net, board, part=ref)
        # terminations
        e_out = sign * L / 2
        e_in_top, e_in_bot = sign * (L / 2 - at), sign * (L / 2 - ab)
        lo, hi = sorted((e_out - sign * t, e_out))
        bx, by = box(lo, hi, -W / 2, W / 2)
        g.solid(f"{ref}_{k}_cap", bx, by, (z0, z1), "conductor", net, label="termination", part=ref)
        lo, hi = sorted((e_in_top, e_out))
        bx, by = box(lo, hi, -W / 2, W / 2)
        g.solid(f"{ref}_{k}_top", bx, by, (z1 - t, z1), "conductor", net, label="termination", part=ref)
        lo, hi = sorted((e_in_bot, e_out))
        bx, by = box(lo, hi, -W / 2, W / 2)
        g.solid(f"{ref}_{k}_bot", bx, by, (z0, z0 + t), "conductor", net, label="termination", part=ref)
        g.solid(f"{ref}_{k}_solder", bx, by, (board.t_cu, z0), "conductor", net, label="solder", part=ref)
        if kind == "capacitor":
            lo, hi = sorted((e_in_top, e_out))
            for side, (a0, a1) in (("L", (-W / 2, -W / 2 + t)), ("R", (W / 2 - t, W / 2))):
                bx, by = box(lo, hi, a0, a1)
                g.solid(f"{ref}_{k}_side{side}", bx, by, (z0, z1), "conductor", net, label="termination", part=ref)
        # current path of the part (kinds 'term' and 'body')
        x_term = sign * (L / 2 - t / 2)
        n_t0 = g.node(f"{ref}.{k}_t0", pt(x_term, board.z_top))
        if abs(x_term - off) > 1e-6:
            g.seg(f"{ref}_{k}_padpath", n_pad, n_t0, d["l"], board.t_cu, net, kind="term", part=ref)
        z_turn = (z1 - t / 2) if kind == "resistor" else (z0 + z1) / 2
        n_t1 = g.node(f"{ref}.{k}_t1", pt(x_term, z_turn))
        g.seg(f"{ref}_{k}_term", n_t0, n_t1, W, t, net, wdir=(0, 1, 0) if axis == "x" else (1, 0, 0),
              kind="term", part=ref)
        n_t2 = g.node(f"{ref}.{k}_t2", pt(sign * (L / 2 - at), z_turn))
        if kind == "resistor":
            g.seg(f"{ref}_{k}_wrap", n_t1, n_t2, W, t, net, kind="term", part=ref)
        else:
            g.seg(f"{ref}_{k}_wrap", n_t1, n_t2, W, T, net, kind="term", part=ref)
        out[k] = n_pad
        tops.append(n_t2)
    if kind == "resistor":
        g.seg(f"{ref}_film", tops[0], tops[1], W, 0.01, nets[0], kind="body", part=ref)
    else:
        g.seg(f"{ref}_body", tops[0], tops[1], W, T, nets[0], kind="body", part=ref)
    bx, by = box(-L / 2, L / 2, -W / 2, W / 2)
    g.solid(f"{ref}_box", bx, by, (z0, z1), "dielectric", "alumina" if kind == "resistor" else "ceramic",
            label=kind, part=ref)
    if kind == "resistor":
        bx, by = box(-(L / 2 - at), L / 2 - at, -W / 2, W / 2)
        g.solid(f"{ref}_film", bx, by, (z1, z1 + 0.005), "film", "resistive film", label="film", part=ref)
    return out


@dataclass(frozen=True)
class TO92:
    """Case 29-11 (module docstring), middles of the ranges."""
    A: float = 4.825            # width
    B: float = 4.825            # height above the seating plane
    C: float = 3.685            # depth, flat face to back
    N: float = 2.35             # leads' centre line to the round back
    lead_w: float = 0.47        # D, along the row
    lead_t: float = 0.445       # J
    e: float = 1.27

    @property
    def front(self) -> float:
        """From the flat face to the leads' centre line."""
        return self.C - self.N


@dataclass(frozen=True)
class SOT23:
    """Case 318 (module docstring), nominal values and the recommended footprint."""
    D: float = 2.90
    E: float = 1.30
    A: float = 1.00
    A1: float = 0.06
    e: float = 1.90
    b: float = 0.44
    c: float = 0.14
    pad_w: float = 0.56         # across the lead
    pad_l: float = 0.95         # along the lead
    row: float = 0.975          # pad centres from the body's centre line


def to92(g: Geometry, ref: str, x0: float, y_face: float, z_b: float, nets: dict, board: Board,
         order: tuple = ("E", "B", "C"), pkg: TO92 = TO92()) -> dict:
    """A TO-92 transistor standing on the board with its flat face at y = ``y_face`` looking towards
    -y (towards the heat sink in the layout), its leads' centre line ``pkg.front`` behind the face
    and its round back, modelled as a box, ``pkg.N`` behind that.  The die terminals are taken at the
    lead tops; the bond wires of so small a part are left out."""
    p = pkg
    y0 = y_face + p.front
    out = {}
    for k, pin in enumerate(order):
        x = x0 + (k - 1) * p.e
        n_top = g.node(f"{ref}.{pin}", (x, y0, board.z_top))
        n_b = g.node(f"{ref}.die_{pin}", (x, y0, z_b))
        g.seg(f"{ref}_{pin}_lead", n_top, n_b, p.lead_w, p.lead_t, nets[pin], sigma=SIGMA_LEADFRAME, kind="lead",
              part=ref)
        pad(g, f"{ref}_{pin}_pad", (x - 0.5, x + 0.5), (y0 - 0.5, y0 + 0.5), nets[pin], board, part=ref)
        out[pin] = n_top
        out[f"die_{pin}"] = n_b
    g.solid(f"{ref}_mould", (x0 - p.A / 2, x0 + p.A / 2), (y_face, y_face + p.C), (z_b, z_b + p.B), "dielectric",
            "mould", label="mould", part=ref)
    return out


def sot23(g: Geometry, ref: str, xc: float, yc: float, nets: dict, board: Board, flip: bool = False,
          pkg: SOT23 = SOT23()) -> dict:
    """A SOT-23 transistor on the recommended footprint: pins 1 (base) and 2 (emitter) at -y, e apart,
    pin 3 (collector) at +y, each joined to a terminal of its own on the die (die_B, die_E, die_C,
    0.2 mm from the body's centre towards its pin) by a segment standing for lead and bond wire (the
    inside is not published, so this path is an assumption).  The terminals are separate nodes, as
    in the other packages, so that the netlist's transistor connects them.  ``flip`` mirrors the part
    in x (base at +x)."""
    p = pkg
    sx = -1 if flip else 1
    pos = {"B": (xc - sx * p.e / 2, yc - p.row), "E": (xc + sx * p.e / 2, yc - p.row), "C": (xc, yc + p.row)}
    z_body = board.t_cu + p.A1
    z_die = z_body + p.A / 2
    out = {}
    for pin, (x, y) in pos.items():
        n = g.node(f"{ref}.{pin}", (x, y, board.z_top))
        dx, dy = x - xc, y - yc
        r = (dx * dx + dy * dy) ** 0.5
        nd = g.node(f"{ref}.die_{pin}", (xc + 0.2 * dx / r, yc + 0.2 * dy / r, z_die))
        g.seg(f"{ref}_{pin}_lead", n, nd, p.b, p.c, nets[pin], kind="lead", part=ref)
        pad(g, f"{ref}_{pin}_pad", (x - p.pad_w / 2, x + p.pad_w / 2), (y - p.pad_l / 2, y + p.pad_l / 2), nets[pin],
            board, part=ref)
        out[pin] = n
        out[f"die_{pin}"] = nd
    g.solid(f"{ref}_mould", (xc - p.D / 2, xc + p.D / 2), (yc - p.E / 2, yc + p.E / 2), (z_body, board.t_cu + p.A),
            "dielectric", "mould", label="mould", part=ref)
    return out
