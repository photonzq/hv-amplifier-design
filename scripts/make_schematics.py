"""Schematics of the designs in HV_piezo_amplifier.md, drawn with schematic_style.py, and a check
of every drawing against its netlist.

Sheets (each written as PNG at 600 dpi and as PDF):
  schematic_output_stage       output stage shared by designs A, B, C1 and C2: bias spreader,
                               drivers, output pair, current limiters, output network
  schematic_designA_front_end  design A's input stage and voltage amplifier, with RF and RG
  schematic_designB_front_end  design B's input stage and current mirrors, with RF and RG
  schematic_servo              design A with the op-amp DC servo
  schematic_designA2_drivers   design A2's paired drivers, which replace Q13, Q14 and RD
  schematic_four_modules       four design-A1 modules in parallel for 1 nF
  schematic_bridge             bridge drive of a floating 1 nF load
  schematic_designC1_front_end design C1's op amp, level shifters, high-voltage current mirrors
                               and cascodes, with RF and RG
  schematic_designC2_front_end design C2's op amp, converter resistors, input cascodes and
                               design A's voltage amplifier, with RF and RG
  schematic_output_stage_mosfet
                               the output stage with MOSFET source followers (FDD5N50NZ and
                               FQP3P50), gate stoppers, RD = 430 ohm, RB1 for about 9.8 V

The check rebuilds each drawing's nets from its geometry alone (wires, T-junctions, part pins,
ground, supply, reference and off-sheet labels).  It then compares the parts, values,
transistor types and every connection with the netlists in ../netlists/, including designs A1
and A2 through the part substitutions of the note's Table 8.  It also lists missing or
superfluous junction dots, wire crossings, and wires that run over a part.  Transistors drawn
as Q5-Q16, QS1, QS2 and QM1-QM4 are XQ5-XQ16, XQS1, XQS2 and XQM1-XQM4 in the netlists, where
the vendor models are wrapped as subcircuits.

Usage: python make_schematics.py [outdir]       (default: ../figures)
"""
from __future__ import annotations

import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import schemdraw.elements as elm

import schematic_style as ss

ROOT = Path(__file__).resolve().parent.parent
NETLISTS = ROOT / "netlists"
OHM, MU, MINUS = "Ω", "µ", "−"
TOL = 2e-3       # points closer than this (drawing units) are one point


# ----------------------------------------------------------------------------- formatting --
def fmt_r(v: float) -> str:
    return f"{v / 1e3:.4g} k{OHM}" if v >= 1e3 else f"{v:.4g} {OHM}"


def fmt_c(v: float) -> str:
    if v == 0:
        return "not fitted"
    for scale, pre in ((1e-6, MU), (1e-9, "n"), (1e-12, "p")):
        if v >= 0.999 * scale:
            return f"{v / scale:.4g} {pre}F"
    raise ValueError(v)


def volts_text(v: float) -> str:
    return ("+" if v > 0 else (MINUS if v < 0 else "")) + f"{abs(v):g} V"


def P(p) -> tuple[float, float]:
    return (round(float(p[0]), 4), round(float(p[1]), 4))


# ------------------------------------------------------------------------- sheet with registry --
class Sch(ss.Sheet):
    """A Sheet that records every electrical wire, part pin, junction dot and net tie, so that
    the drawing's connectivity can be rebuilt from its geometry and checked."""

    def __init__(self, name: str):
        super().__init__()
        self.name = name
        self.comps: dict[str, dict] = {}
        self.wires: list[tuple] = []
        self.ties: list[tuple] = []          # (point, net name, label text, kind)
        self.dots: list[tuple] = []
        self._pts: list[tuple] = []

    def _snap(self, p):
        """Recorded coordinates: a point within TOL of an earlier one is that point (the
        symbol anchors differ from the layout's rounded offsets in the fourth decimal)."""
        p = P(p)
        for q in self._pts:
            if abs(q[0] - p[0]) <= TOL and abs(q[1] - p[1]) <= TOL:
                return q
        self._pts.append(p)
        return p

    # ---- text exactly where it is placed
    def text(self, p, s: str, ha: str = "left", va: str = "center", color=None, size=ss.FONT_SIZE):
        """schemdraw places a Label's text at the centre of the element's bounding box, which
        for an empty Label defaults to (0.1, 0.1) units from its position, and that offset turns
        with the drawing's last direction.  A fixed direction and an offset of (-0.1, -0.1) put
        every label exactly at p."""
        self.add(elm.Label().right().at(p).label(s, fontsize=size, color=color or ss.COLORS["text"],
                                                 halign=ha, valign=va, ofst=(-0.1, -0.1)))

    # ---- electrical wires and drawing-only lines
    def wire(self, *pts, color=None, dashed=False, lw=None):
        super().wire(*pts, color=color, dashed=dashed, lw=lw)
        for a, b in zip(pts[:-1], pts[1:]):
            self.wires.append((self._snap(a), self._snap(b)))

    def line(self, *pts, color=None, dashed=False):
        ss.Sheet.wire(self, *pts, color=color, dashed=dashed)

    def dot(self, p, color=None):
        self.dots.append(self._snap(p))
        return super().dot(p, color)

    def _reg(self, ref, kind, pins, **kw):
        if ref in self.comps:
            raise ValueError(f"{self.name}: {ref} drawn twice")
        self.comps[ref] = dict(kind=kind, pins={k: self._snap(v) for k, v in pins.items()}, **kw)

    # ---- parts
    def R(self, ref, value, p1, p2, side=None, values=None, text=None, dashed=False):
        self.res(p1, p2, f"{ref}\n{text or fmt_r(value)}", side, dashed=dashed)
        self._reg(ref, "R", {"1": p1, "2": p2}, value=value, values=values, optional=dashed)

    def C(self, ref, value, p1, p2, side=None, dashed=False):
        self.cap(p1, p2, f"{ref}\n{fmt_c(value)}", side, dashed=dashed)
        self._reg(ref, "C", {"1": p1, "2": p2}, value=value, optional=dashed)

    def Q(self, ref, part, base_at, mirror=False, label="out", kind=None):
        """Bipolar transistor; label='out' puts the name and part on the side away from the
        base, or give (dx, dy, ha, va) relative to the transistor's centre."""
        kind = kind or ss_kind(part)
        e = (self.npn if kind == "npn" else self.pnp)(base_at, mirror=mirror)
        self._reg(ref, kind, {"c": e.collector, "b": e.base, "e": e.emitter}, part=part,
                  center=P(e.center))
        c = e.center
        if label == "out":
            label = (-0.62, 0.0, "right", "center") if mirror else (0.62, 0.0, "left", "center")
        dx, dy, ha, va = label
        self.text((c[0] + dx, c[1] + dy), f"{ref}\n{part}", ha=ha, va=va)
        return e

    def M(self, ref, part, gate_at, kind, label=None):
        """Discrete enhancement-mode power MOSFET (schemdraw's NMos/PMos with the body diode, in an
        envelope like the bipolar symbols): broken channel, body arrow tied to the source (pointing
        in for N-channel, out for P-channel) and the body diode from source to drain (N) or drain to
        source (P).  The gate lead ends at gate_at; the drain-source line is FX to the right, with
        the N-channel's drain up and the P-channel's down.  label is (dx, dy, ha, va) relative to
        the point of the drain-source line level with the gate."""
        e = (elm.NMos if kind == "nmos" else elm.PMos)(diode=True, circle=True).scale(ss.BJT_SCALE)
        e = self.add(e.anchor("gate").at(gate_at))
        sgn = 1.0 if kind == "nmos" else -1.0
        self._reg(ref, kind, {"d": e.drain, "g": e.gate, "s": e.source}, part=part,
                  center=P((gate_at[0] + 0.53, gate_at[1] + sgn * 0.24)))
        if label:
            dx, dy, ha, va = label
            self.text((e.drain[0] + dx, gate_at[1] + dy), f"{ref}\n{part}", ha=ha, va=va)
        return e

    def OA(self, ref, part, minus_at, minus_on_top=True, scale=0.72, left=False, name=None,
           kind="OA", implicit=("v+", "v-"), name_dxy=(0.0, 0.0), supply_pins=False):
        """Op amp with its inverting input at minus_at.  supply_pins=True draws and checks the
        supply pins: v+ on the triangle's upper edge and v- on its lower edge (schemdraw's vd
        and vs anchors, which a flip exchanges); otherwise they are implicit."""
        e = elm.Opamp(leads=True).scale(scale)
        e = e.left() if left else e.right()
        if minus_on_top == left:
            e = e.flip()
        e = self.add(e.anchor("in1").at(minus_at))
        if kind == "X":
            pins = {"inn": e.in1, "inp": e.in2, "outi": e.out}
            implicit = ("vp", "vn", "vpl", "vnl")
        else:
            pins = {"-": e.in1, "+": e.in2, "out": e.out}
        if supply_pins:
            top, bottom = sorted((tuple(e.vd), tuple(e.vs)), key=lambda q: -q[1])
            pins.update({"v+": top, "v-": bottom})
            implicit = ()
        self._reg(ref, kind, pins, part=part, implicit=set(implicit))
        if name:
            cx = 0.5 * (e.in1[0] + e.out[0]) + name_dxy[0]
            self.text((cx, e.out[1] + name_dxy[1]), name, ha="center", va="center")
        return e

    def block(self, ref, in_at, text, h=1.3, lead=0.45, kind="M", left=False, name=None,
              name_at=None, implicit=()):
        """Triangle gain block (a module with its feedback network, or an inverter) with an
        input and an output lead; returns the output point."""
        sgn = -1.0 if left else 1.0
        x0, y0 = in_at
        xb = x0 + sgn * lead
        xa = xb + sgn * 0.866 * h
        out = (xa + sgn * lead, y0)
        self.line((x0, y0), (xb, y0))
        self.line((xb, y0 - h / 2), (xb, y0 + h / 2), (xa, y0), (xb, y0 - h / 2))
        self.line((xa, y0), out)
        self.text((xb + sgn * 0.866 * h * 0.38, y0), text, ha="center", va="center")
        if name:
            nx, ny, ha, va = name_at
            self.text((x0 + nx, y0 + ny), name, ha=ha, va=va)
        self._reg(ref, kind, {"in": in_at, "out": out}, implicit=set(implicit))
        return out

    # ---- net ties
    def gnd(self, p):
        self.ground(p)
        self.ties.append((self._snap(p), "0", "ground", "tie"))

    def rail(self, p, volts: float, net: str, up=None, side=None):
        """Supply rail or reference voltage: a bar with its value (net = netlist node)."""
        up = volts > 0 if up is None else up
        txt = volts_text(volts)
        self.supply(p, txt, up=up, side=side)
        self.ties.append((self._snap(p), net, txt, "tie"))

    def rail_line(self, p_label_end, p_other, volts: float, net: str, label_side="left"):
        """A drawn rail: a wire with its value at one end."""
        self.wire(p_label_end, p_other)
        x, y = p_label_end
        txt = volts_text(volts)
        if label_side == "left":
            self.text((x - 0.15, y), txt, ha="right", va="center")
        else:
            self.text((x + 0.15, y), txt, ha="left", va="center")
        self.ties.append((self._snap(p_label_end), net, txt, "tie"))

    def offsheet(self, p, net, side="right", text=None):
        self.terminal(p, text or net, side=side)
        self.ties.append((self._snap(p), net, text or net, "tie"))

    def netlabel(self, p, net, dxy=(0.0, 0.12), ha="center", va="bottom"):
        self.text((p[0] + dxy[0], p[1] + dxy[1]), net, ha=ha, va=va)
        self.ties.append((self._snap(p), net, net, "label"))


def ss_kind(part: str) -> str:
    return BJT[part]


BJT = {"2N3904": "npn", "2N3906": "pnp", "KSC3503": "npn", "KSA1381": "pnp", "FZT458": "npn",
       "FZT558": "pnp", "MJE15034": "npn", "MJE15035": "pnp"}
# MOSFET subcircuits (pins D G S), the output pairs of Section 6.2
FET = {"FDP5N50NZ": "nmos", "FQP5N50C": "nmos", "FQP3P50": "pmos"}


# =============================================================================== the sheets ==
# Transistor symbols at the shared scale: the base anchor sits on the circle, and the collector
# and emitter are BX to the side and BY above or below it.  Vertical buses are kept clear of
# the circles by short base stubs.
BX, BY = 0.541, 0.502
# MOSFET (schemdraw NMos/PMos with body diode and envelope, unreversed, at the BJT scale): the drain-
# source line FX to the right of the gate; the drain FD and the source FS from the gate's level, the
# N-channel's drain above and the P-channel's below
FX, FD, FS = 0.600, 0.840, 0.360
STUB = 0.66


# Output stage shared by designs A and B -----------------------------------------------------
def sheet_output(mos: bool = False) -> Sch:
    """The output stage; mos=True draws the MOSFET version of Section 6.2 (gate stoppers RG15 and
    RG16, MOSFET source followers, RD = 430 ohm, RO1 = RO2 = 0.82 ohm, RB1 for about 9.8 V of
    spread)."""
    S = Sch("output stage, MOSFET" if mos else "output stage")
    YO = 2.9                              # driver emitters = output-transistor bases
    YB, YT = YO + BY, 5.4                 # bp/bn (driver bases), rails
    x_cb, x_rb = 1.0, (3.4 if mos else 2.95)
    x_qb = x_rb + 0.8
    xqb = x_qb + BX
    x_dr = xqb + (2.1 if mos else 2.0)
    x13 = x_dr + BX
    x_rd = x13 + (1.0 if mos else 0.9)
    x_cdd = x_rd + 1.0
    if mos:
        x_rg = x_cdd + 0.75               # gate stoppers from x_rg to x_rg + 1.0
        x_o = x_rg + 1.35                 # the MOSFETs' gates
        x15 = x_o + FX                    # their drain-source line
    else:
        x_ca = x_cdd + 1.45               # the clamp's divider RCA/RCB, clear of CDD's label
        x_qc = x_ca + 1.05                # the clamp transistor's base, clear of RCA's label
        xqc = x_qc + BX
        x_o = xqc + 1.55                  # room for the clamp's label left of the RO line
        x15 = x_o + BX
    x_l = x15 + (1.8 if mos else 1.7)
    xl = x_l + BX
    x_l2 = x_l + 0.8
    xl2 = x_l2 + BX
    x_rs = xl2 + (1.0 if mos else 0.6)
    l_rs = 1.6 if mos else 1.2            # the series resistor's drawn length
    x_on = x_rs + l_rs + (0.4 if mos else 0.3)
    yl, yro = 2.2, 2.0                    # limiter bases, top of the emitter resistors
    # inputs from the voltage amplifier, bias spreader
    S.offsheet((0, YB), "bp", side="left")
    S.offsheet((0, -YB), "bn", side="left")
    S.wire((0, YB), (x_dr, YB))
    S.wire((0, -YB), (x_dr, -YB))
    S.C("CB", 10e-9, (x_cb, YB), (x_cb, -YB), side="left")
    if mos:
        S.R("RB1", 12663, (x_rb, YB), (x_rb, 1.5), side="left", values={12663, 12678}, text=f"≈ 12.7 k{OHM}")
    else:
        S.R("RB1", 2742, (x_rb, YB), (x_rb, 1.5), side="left",
            values={2742, 2740, 2752, 2827, 2792, 2782, 2746}, text=f"≈ 2.7 k{OHM}")
    S.wire((x_rb, 1.5), (x_rb, -1.5))
    S.R("RB2", 1000, (x_rb, -1.5), (x_rb, -YB), side="left")
    for x in (x_cb, x_rb, xqb):
        S.dot((x, YB))
        S.dot((x, -YB))
    S.dot((x_rb, 0))
    S.wire((x_rb, 0), (x_qb, 0))
    S.Q("QB", "2N3904", (x_qb, 0))
    S.wire((xqb, BY), (xqb, YB))
    S.wire((xqb, -BY), (xqb, -YB))
    # drivers, their emitter resistor and the speed-up capacitor
    S.Q("Q13", "KSC3503", (x_dr, YB), label=(0.35, 0.85, "left", "center"))
    S.Q("Q14", "KSA1381", (x_dr, -YB), label=(0.35, -0.85, "left", "center"))
    x_end = x_rg if mos else x_o          # where the drivers' emitter wires end
    S.wire((x13, YO), (x_end, YO))
    S.wire((x13, -YO), (x_end, -YO))
    S.R("RD", 430 if mos else 68, (x_rd, YO), (x_rd, -YO), side="left")
    S.C("CDD", 1e-6, (x_cdd, YO), (x_cdd, -YO), side="right")
    for x in (x_rd, x_cdd):
        S.dot((x, YO))
        S.dot((x, -YO))
    if not mos:
        # the clamp across the link: a VBE multiplier (QC, RCA over RCB), about 5 mA at idle
        S.R("RCA", 820, (x_ca, YO), (x_ca, 1.2), side="right")
        S.wire((x_ca, 1.2), (x_ca, -1.2))
        S.R("RCB", 1000, (x_ca, -1.2), (x_ca, -YO), side="right")
        S.wire((x_ca, 0.0), (x_qc, 0.0))
        S.Q("QC", "2N3904", (x_qc, 0.0))
        S.wire((xqc, BY), (xqc, YO))
        S.wire((xqc, -BY), (xqc, -YO))
        for x in (x_ca, xqc):
            S.dot((x, YO))
            S.dot((x, -YO))
        S.dot((x_ca, 0.0))
    xm = 0.5 * ((x_cdd if mos else xqc) + x_end)
    S.netlabel((xm, YO), "d1")
    S.netlabel((xm, -YO), "d2", dxy=(0.0, -0.12), va="top")
    # output pair and emitter (source) resistors
    if mos:
        S.R("RG15", 22, (x_rg, YO), (x_rg + 1.0, YO), side="top")
        S.R("RG16", 22, (x_rg, -YO), (x_rg + 1.0, -YO), side="bottom")
        S.wire((x_rg + 1.0, YO), (x_o, YO))
        S.wire((x_rg + 1.0, -YO), (x_o, -YO))
        S.M("Q15", "FDD5N50NZ", (x_o, YO), "nmos", label=(0.25, 1.45, "left", "center"))
        S.M("Q16", "FQP3P50", (x_o, -YO), "pmos", label=(0.25, -1.45, "left", "center"))
        ty_s, ty_d = FS, FD                # source and drain offsets from the gate's level
    else:
        S.Q("Q15", "MJE15034", (x_o, YO), label=(-0.3, 1.2, "right", "center"))
        S.Q("Q16", "MJE15035", (x_o, -YO), label=(-0.3, -1.2, "right", "center"))
        ty_s = ty_d = BY                   # emitter and collector offsets from the base's level
    S.wire((x15, YO - ty_s), (x15, yro))
    S.wire((x15, -YO + ty_s), (x15, -yro))
    # the MOSFET version's source resistors are 0.82 ohm, which raises the current limit enough for
    # the MOSFETs' own output capacitance (note Eq. 74)
    ro_val = 0.82 if mos else 1.0
    # labels on the right in the bipolar sheet, where the clamp's label takes the left
    ro_side = "left" if mos else "right"
    S.R("RO1", ro_val, (x15, yro), (x15, 0.0), side=ro_side)
    S.R("RO2", ro_val, (x15, -yro), (x15, 0.0), side=ro_side)
    # rails
    S.rail_line((x13 - 1.1, YT), (x15, YT), 120, "vp")
    S.wire((x13, YB + BY), (x13, YT))
    S.wire((x15, YO + ty_d), (x15, YT))
    S.dot((x13, YT))
    S.rail_line((x13 - 1.1, -YT), (x15, -YT), -120, "vn")
    S.wire((x13, -YB - BY), (x13, -YT))
    S.wire((x15, -YO - ty_d), (x15, -YT))
    S.dot((x13, -YT))
    # current limiters
    S.R("RL1", 100, (x15, yl), (x_l, yl), side="top")
    S.dot((x15, yl))
    S.Q("QL1", "2N3904", (x_l, yl))
    S.wire((xl, yl + BY), (xl, YB))
    S.netlabel((xl, YB), "bp", dxy=(0.0, 0.08))
    S.wire((xl, yl - BY), (xl, 0.0))
    S.R("RL2", 100, (x15, -yl), (x_l2, -yl), side="bottom")
    S.dot((x15, -yl))
    S.Q("QL2", "2N3906", (x_l2, -yl))
    S.wire((xl2, -yl - BY), (xl2, -YB))
    S.netlabel((xl2, -YB), "bn", dxy=(0.0, -0.08), va="top")
    S.wire((xl2, -yl + BY), (xl2, 0.0))
    # output node, series resistor and load
    S.wire((x15, 0.0), (x_rs, 0.0))
    for x in (x15, xl, xl2):
        S.dot((x, 0.0))
    S.netlabel((x15 + 0.95, 0.0), "outi", dxy=(0.0, -0.12), va="top")
    S.R("RS", 47, (x_rs, 0.0), (x_rs + l_rs, 0.0), side="top")
    S.wire((x_rs + l_rs, 0.0), (x_on + 0.8, 0.0))
    S.C("CL", 300e-12, (x_on, 0.0), (x_on, -1.6), side="right")
    S.gnd((x_on, -1.6))
    S.dot((x_on, 0.0))
    S.offsheet((x_on + 0.8, 0.0), "out")
    return S


# The delayed fold-back limit (Section 5.13) ------------------------------------------------
def sheet_foldback() -> Sch:
    """Design A's output transistors with the delayed fold-back limit: the sense resistors RF1/RF2 in series with
    RO1/RO2, the current limiters QL1/QL2 on RO alone, and the fold transistors QF1/QF2, each with RFA from the
    output transistor's emitter, RFB and RZ + CF to outi and RFC from the rail, and a collector diode QD1/QD2 each
    (a diode-connected 2N3904, as simulated); CLD1/CLD2 across RL1/RL2 steady the limiters' own loop.  It replaces
    Q15, Q16, RO1, RO2, RL1, RL2, QL1 and QL2 of the output-stage sheet and joins it at d1, d2, bp, bn, outi and the
    rails."""
    S = Sch("fold-back limit")
    YT, YO = 7.0, 5.6                     # rails, output-transistor bases
    x_o = 1.8                             # bases of Q15/Q16
    x15 = x_o + BX                        # their collector-emitter line
    ya, yl = 4.5, 3.95                    # taps of RFA (to the right) and RL (to the left) on each emitter node
    yr1, ym, yr2 = 3.3, 2.0, 0.7          # RO from yr1 to ym, RF from ym to yr2
    x_ql = x15 - 2.0                      # QL1/QL2 bases (drawn facing left)
    xql = x_ql - BX
    x_rl = x_ql + 0.35                    # RL ends here; a stub continues to QL's base, and CLD joins the stub
    # each half's fold network: RFA, then RFC up (down) to the rail, RFB and CF to outi, QF's base
    def net_x(x0):
        return dict(ra=x0 + 1.5, rc=x0 + 2.9, rb=x0 + 3.7, cf=x0 + 5.2, qf=x0 + 6.2)
    n1 = net_x(x15)
    x_w2 = n1["qf"] + BX + 0.8            # the PNP half's network starts right of QF1, so no vertical shares outi
    n2 = net_x(x_w2)
    x_out = n2["qf"] + BX + 1.0
    for s, n in ((1, n1), (-1, n2)):
        up = s > 0
        q, qpart = ("Q15", "MJE15034") if up else ("Q16", "MJE15035")
        k = "1" if up else "2"
        S.offsheet((0, s * YO), "d1" if up else "d2", side="left")
        S.wire((0, s * YO), (x_o, s * YO))
        S.Q(q, qpart, (x_o, s * YO), label=(BX + 0.3, s * 0.5, "left", "center"))
        S.wire((x15, s * (YO + BY)), (x15, s * YT))
        S.wire((x15, s * (YO - BY)), (x15, s * yr1))
        S.R("RO" + k, 1.0, (x15, s * yr1), (x15, s * ym), side="right")
        S.R("RF" + k, 1.5, (x15, s * ym), (x15, s * yr2), side="right")
        S.wire((x15, s * yr2), (x15, 0.0))
        # current limiter on RO alone, with CLD across RL against the limiter loop's ringing (foldback_loop.py)
        S.R("RL" + k, 100, (x15, s * yl), (x_rl, s * yl), side="top" if up else "bottom")
        S.wire((x_rl, s * yl), (x_ql, s * yl))
        yc = s * (yl - 0.45)
        S.wire((x15, yc), (x15 - 0.6, yc))
        S.C("CLD" + k, 220e-12, (x15 - 0.6, yc), (x_rl, yc), side="bottom" if up else "top")
        S.wire((x_rl, yc), (x_rl, s * yl))
        S.dot((x_rl, s * yl))
        S.dot((x15, yc))
        S.Q("QL" + k, "2N3904" if up else "2N3906", (x_ql, s * yl), mirror=True,
            label=(-BX - 0.3, s * 0.0, "right", "center"))
        S.wire((xql, s * (yl + BY)), (xql, s * (yl + BY + 0.25)))
        if up:
            S.netlabel((xql, yl + BY + 0.25), "bp", dxy=(0.0, 0.08))
        else:
            S.netlabel((xql, -yl - BY - 0.25), "bn", dxy=(0.0, -0.08), va="top")
        S.wire((xql, s * (yl - BY)), (xql, s * ym), (x15, s * ym))
        for y in (yl, ym):
            S.dot((x15, s * y))
        # the fold network
        if up:
            S.R("RFA1", 330, (x15, ya), (n["ra"], ya), side="bottom")
        else:
            S.wire((x15, -ya), (x_w2, -ya))
            S.R("RFA2", 330, (x_w2, -ya), (n["ra"], -ya), side="bottom")
        S.dot((x15, s * ya))
        S.wire((n["ra"], s * ya), (n["qf"], s * ya))
        S.R("RFC" + k, 130e3, (n["rc"], s * ya), (n["rc"], s * (ya + 1.5)), side="right")
        S.wire((n["rc"], s * (ya + 1.5)), (n["rc"], s * YT))
        S.R("RFB" + k, 4300, (n["rb"], s * ya), (n["rb"], s * (ya - 2.4)), side="left")
        S.wire((n["rb"], s * (ya - 2.4)), (n["rb"], 0.0))
        # RZ in series with CF: the zero in the loop that QF closes while it limits (foldback_loop.py)
        S.R("RZ" + k, 10, (n["cf"], s * ya), (n["cf"], s * (ya - 1.5)), side="right")
        S.C("CF" + k, 33e-9, (n["cf"], s * (ya - 1.5)), (n["cf"], s * (ya - 3.3)), side="right")
        S.wire((n["cf"], s * (ya - 3.3)), (n["cf"], 0.0))
        S.Q("QF" + k, "2N3904" if up else "2N3906", (n["qf"], s * ya), label=(BX + 0.3, s * 0.0, "left", "center"))
        xq = n["qf"] + BX
        # the collector diode QD (a diode-connected 2N3904, as simulated): anode (collector and base) towards bp
        # above QF1, cathode (emitter) towards bn below QF2, so that QF only takes current from bp or gives it to bn
        yd = s * (ya + 2 * BY + 0.35)
        S.Q("QD" + k, "2N3904", (n["qf"], yd), label=(BX + 0.3, 0.0, "left", "center"))
        if up:
            S.wire((xq, ya + BY), (xq, yd - BY))                  # QD1's emitter to QF1's collector
            S.wire((xq, yd + BY), (xq, yd + BY + 0.25))           # QD1's collector up to bp
            S.wire((n["qf"], yd), (n["qf"] - 0.25, yd), (n["qf"] - 0.25, yd + BY + 0.12), (xq, yd + BY + 0.12))
            S.dot((xq, yd + BY + 0.12))
            S.netlabel((xq, yd + BY + 0.25), "bp", dxy=(0.0, 0.08))
        else:
            S.wire((xq, -ya - BY), (xq, yd + BY))                 # QF2's collector to QD2's collector
            S.wire((n["qf"], yd), (n["qf"] - 0.25, yd), (n["qf"] - 0.25, yd + BY + 0.12), (xq, yd + BY + 0.12))
            S.dot((xq, yd + BY + 0.12))
            S.wire((xq, yd - BY), (xq, yd - BY - 0.25))           # QD2's emitter down to bn
            S.netlabel((xq, yd - BY - 0.25), "bn", dxy=(0.0, -0.08), va="top")
        S.wire((xq, s * (ya - BY)), (xq, 0.0))
        for x in (n["rc"], n["rb"], n["cf"]):
            S.dot((x, s * ya))
        for x in (n["rb"], n["cf"], xq):
            S.dot((x, 0.0))
    S.rail_line((x15 - 1.0, YT), (n1["rc"], YT), 120, "vp")
    S.dot((x15, YT))
    S.rail_line((x15 - 1.0, -YT), (n2["rc"], -YT), -120, "vn")
    S.dot((x15, -YT))
    S.wire((x15, 0.0), (x_out, 0.0))
    S.dot((x15, 0.0))
    S.offsheet((x_out, 0.0), "outi")
    return S


# Design A front end ------------------------------------------------------------------------
def sheet_front_a() -> Sch:
    S = Sch("design A front end")
    YT = 10.4
    xc1, x_mid = 3.3, 6.2
    xc2 = 2 * x_mid - xc1
    xb1, xb2 = xc1 - BX, xc2 + BX            # base anchors of Q1/Q3 and of Q2/Q4
    x_bus, x_inn = xb1 - STUB, xb2 + STUB
    x_fb = x_inn + 0.9
    x_v = x_fb + 4.0
    xv = x_v + BX
    x_cc, x_out = xv + 1.6, xv + 3.3
    yq, yk, ya, ytn = 5.8, 7.3, 8.6, 4.0      # input pair, cascode, a1/b1, tail
    # input, termination, the two input buses
    S.offsheet((0.0, 0.0), "in", side="left")
    S.wire((0.0, 0.0), (x_bus, 0.0))
    S.R("RTERM", 50, (0.9, 0.0), (0.9, -1.6), side="left")
    S.gnd((0.9, -1.6))
    S.dot((0.9, 0.0))
    S.wire((x_bus, yq), (x_bus, -yq))
    S.dot((x_bus, 0.0))
    S.wire((x_inn, yq), (x_inn, -yq))
    for s in (1, -1):                 # s = 1: NPN half (upper), s = -1: PNP half (lower)
        up = s > 0
        # input pair
        S.Q("Q1" if up else "Q3", "2N3904" if up else "2N3906", (xb1, s * yq))
        S.wire((x_bus, s * yq), (xb1, s * yq))
        S.Q("Q2" if up else "Q4", "2N3904" if up else "2N3906", (xb2, s * yq), mirror=True)
        S.wire((xb2, s * yq), (x_inn, s * yq))
        # cascodes, bases facing the centre, one bias reference
        S.Q("Q5" if up else "Q7", "KSC3503" if up else "KSA1381", (xc1 + BX, s * yk), mirror=True)
        S.Q("Q6" if up else "Q8", "KSC3503" if up else "KSA1381", (xc2 - BX, s * yk))
        S.wire((xc1 + BX, s * yk), (xc2 - BX, s * yk))
        S.dot((x_mid, s * yk))
        S.rail((x_mid, s * yk), 6 * s, "bcn" if up else "bcp", side="right")
        for x in (xc1, xc2):
            S.wire((x, s * (yq + BY)), (x, s * (yk - BY)))
            S.wire((x, s * (yk + BY)), (x, s * 9.0))
        S.R("RC1" if up else "RC3", 100, (xc1, s * 9.0), (xc1, s * YT), side="left")
        S.R("RC2" if up else "RC4", 100, (xc2, s * 9.0), (xc2, s * YT), side="right")
        # emitter resistors and tail current source
        S.R("RE1" if up else "RE3", 100, (xc1, s * (yq - BY)), (xc1, s * ytn), side="right")
        S.R("RE2" if up else "RE4", 100, (xc2, s * (yq - BY)), (xc2, s * ytn), side="left")
        S.wire((xc1, s * ytn), (xc2, s * ytn))
        S.dot((x_mid, s * ytn))
        bt = (x_mid - BX, s * (ytn - BY))
        S.Q("QTN" if up else "QTP", "2N3904" if up else "2N3906", bt)
        S.R("RTN" if up else "RTP", 66.5, (x_mid, s * (ytn - 2 * BY)), (x_mid, s * 1.7), side="right")
        S.rail((x_mid, s * 1.7), -12 * s, "vnl" if up else "vpl", up=not up)
        S.wire(bt, (bt[0] - 0.7, bt[1]))
        S.rail((bt[0] - 0.7, bt[1]), -10 * s, "btn" if up else "btp", up=not up)
        # voltage amplifier with its cascode
        S.wire((xc1, s * ya), (x_v, s * ya))
        S.dot((xc1, s * ya))
        S.Q("Q9" if up else "Q10", "2N3906" if up else "2N3904", (x_v, s * ya))
        S.R("REV1" if up else "REV2", 33, (xv, s * (ya + BY)), (xv, s * YT), side="right")
        S.Q("Q11" if up else "Q12", "KSA1381" if up else "KSC3503", (x_v, s * 7.0))
        S.wire((xv, s * (ya - BY)), (xv, s * (7.0 + BY)))
        S.wire((x_v, s * 7.0), (x_v - 0.7, s * 7.0))
        S.rail((x_v - 0.7, s * 7.0), 114 * s, "bcv1" if up else "bcv2")
        S.wire((xv, s * (7.0 - BY)), (xv, s * 3.0), (x_out, s * 3.0))
        S.C("CC1" if up else "CC2", 3e-12, (x_cc, s * 3.0), (x_cc, s * 3.0 - 1.2), side="right")
        S.gnd((x_cc, s * 3.0 - 1.2))
        S.dot((x_cc, s * 3.0))
        S.offsheet((x_out, s * 3.0), "bp" if up else "bn")
        # rails
        S.rail_line((xc1 - 1.0, s * YT), (xv, s * YT), 120 * s, "vp" if up else "vn")
        S.dot((xc1, s * YT))
        S.dot((xc2, s * YT))
    # gain network on the inverting input
    S.wire((x_inn, 0.0), (x_fb, 0.0))
    S.dot((x_inn, 0.0))
    S.R("RG", 100, (x_fb, 0.0), (x_fb, -1.6), side="right")
    S.gnd((x_fb, -1.6))
    S.R("RF", 3900, (x_fb, 0.0), (x_fb + 2.0, 0.0), side="top")
    S.dot((x_fb, 0.0))
    S.wire((x_fb + 2.0, 0.0), (x_out, 0.0))
    S.offsheet((x_out, 0.0), "outi")
    return S


# Design B front end ------------------------------------------------------------------------
def sheet_front_b() -> Sch:
    S = Sch("design B front end")
    YT = 9.6
    xbf = 2.459                          # base anchors of the followers and current sources
    xf = xbf + BX                        # follower column
    x_bus = xbf - STUB
    x3b = 7.2
    x3 = x3b + BX                        # Q3/Q4 column: cascodes and mirror inputs
    x8b = x3 + BX + 1.6
    x8 = x8b + BX                        # mirror outputs
    x_fb = x3 + 1.0
    x_cc, x_out = x8 + 1.6, x8 + 3.4
    y_m = 7.6                            # mirror bases
    S.offsheet((0.0, 0.0), "in", side="left")
    S.wire((0.0, 0.0), (x_bus, 0.0))
    S.R("RTERM", 50, (0.9, 0.0), (0.9, -1.6), side="left")
    S.gnd((0.9, -1.6))
    S.dot((0.9, 0.0))
    S.wire((x_bus, 2.6), (x_bus, -2.6))
    S.dot((x_bus, 0.0))
    for s in (1, -1):
        up = s > 0
        # diamond buffer: follower and its current source
        S.Q("Q1" if up else "Q2", "2N3906" if up else "2N3904", (xbf, s * 2.6))
        S.wire((x_bus, s * 2.6), (xbf, s * 2.6))
        S.wire((xf, s * (2.6 - BY)), (xf, s * 1.6))
        S.rail((xf, s * 1.6), -12 * s, "vnl" if up else "vpl", up=not up, side="right")
        S.wire((xf, s * (2.6 + BY)), (xf, s * 4.1))
        S.Q("QI1" if up else "QI2", "2N3906" if up else "2N3904", (xbf, s * (4.1 + BY)))
        S.R("RI1" if up else "RI2", 135, (xf, s * (4.1 + 2 * BY)), (xf, s * 6.5), side="right")
        S.rail((xf, s * 6.5), 12 * s, "vpl" if up else "vnl", side="right")
        S.wire((xbf, s * (4.1 + BY)), (1.6, s * (4.1 + BY)))
        S.rail((1.6, s * (4.1 + BY)), 10 * s, "bi1" if up else "bi2")
        # complementary pair whose emitters form the inverting input
        S.wire((xf, s * 3.55), (x3b, s * 3.55))
        S.dot((xf, s * 3.55))
        S.Q("Q3" if up else "Q4", "2N3904" if up else "2N3906", (x3b, s * 3.55))
        S.R("R3" if up else "R4", 3.3, (x3, s * (3.55 - BY)), (x3, s * 1.4), side="left")
        S.wire((x3, s * 1.4), (x3, 0.0))
        # cascode
        S.Q("Q5" if up else "Q6", "KSC3503" if up else "KSA1381", (x3b, s * 5.4))
        S.wire((x3, s * (3.55 + BY)), (x3, s * (5.4 - BY)))
        S.wire((x3b, s * 5.4), (x3b - 0.7, s * 5.4))
        S.rail((x3b - 0.7, s * 5.4), 6 * s, "bcn" if up else "bcp")
        # current mirror into the bias spreader
        y7 = s * y_m
        S.Q("Q7" if up else "Q9", "KSA1381" if up else "KSC3503", (x3 + BX, y7), mirror=True)
        S.Q("Q8" if up else "Q10", "KSA1381" if up else "KSC3503", (x8b, y7))
        S.wire((x3 + BX, y7), (x8b, y7))
        S.wire((x3, s * (5.4 + BY)), (x3, s * (y_m - BY)))
        yd = 0.5 * (5.4 + BY + y_m - BY)
        S.wire((x3, s * yd), (x3 + 1.0, s * yd), (x3 + 1.0, y7))
        S.dot((x3, s * yd))
        S.dot((x3 + 1.0, y7))
        S.R("RM7" if up else "RM9", 100, (x3, s * (y_m + BY)), (x3, s * YT), side="left")
        S.R("RM8" if up else "RM10", 100, (x8, s * (y_m + BY)), (x8, s * YT), side="right")
        S.rail_line((x3 - 1.0, s * YT), (x8, s * YT), 120 * s, "vp" if up else "vn")
        S.dot((x3, s * YT))
        S.wire((x8, s * (y_m - BY)), (x8, s * 3.0), (x_out, s * 3.0))
        S.C("CC1" if up else "CC2", 0.0, (x_cc, s * 3.0), (x_cc, s * 3.0 - 1.2), side="right",
            dashed=True)
        S.gnd((x_cc, s * 3.0 - 1.2))
        S.dot((x_cc, s * 3.0))
        S.offsheet((x_out, s * 3.0), "bp" if up else "bn")
    S.dot((x3, 0.0))
    S.wire((x3, 0.0), (x_fb, 0.0))
    S.R("RG", 38.46, (x_fb, 0.0), (x_fb, -1.6), side="right")
    S.gnd((x_fb, -1.6))
    S.R("RF", 1500, (x_fb, 0.0), (x_fb + 2.0, 0.0), side="top")
    S.dot((x_fb, 0.0))
    S.wire((x_fb + 2.0, 0.0), (x_out, 0.0))
    S.offsheet((x_out, 0.0), "outi")
    return S


# Design C1 front end -----------------------------------------------------------------------
def sheet_front_c1() -> Sch:
    """U1's supply currents run straight up (down) from its supply pins through the level
    shifter QS1 (QS2) into the mirror input QM1 (QM3); the mirrored copy comes down (up) the
    right-hand column through QM2 (QM4) and the cascode Q11 (Q12) to bp (bn).  The inverting
    input's wire to inn crosses U1's negative supply lead below U1."""
    S = Sch("design C1 front end")
    YT = 9.0
    x_a = 2.8                                  # U1's inverting input (lower input lead)
    S.OA("XU1", "THS3001", (x_a, -0.45), minus_on_top=False, supply_pins=True)
    u = S.comps["XU1"]["pins"]
    xs = u["v+"][0]                            # supply pins, level shifters, mirror inputs
    y_s, y_k, y_m, y_d = 4.0, 4.6, 6.8, 5.6    # level shifters, cascodes, mirrors, diode tie
    y_bp, y_f = 3.0, 2.9                       # bp/bn, the inverting input's wire
    x_u = 5.9                                  # uo: RL, then RFB clear of RL's label
    x_j = x_u + 3.3                            # inn: RFB, RF, RG and U1's inverting input
    x_m = x_j + 2.6                            # mirror outputs and cascodes
    x_cc, x_out = x_m + 2.8, x_m + 4.5         # CC1/CC2 clear of the Q11/Q12 labels
    # input, termination, U1 with its output load RL and its local feedback RFB
    S.offsheet((0.0, 0.45), "in", side="left")
    S.wire((0.0, 0.45), u["+"])
    S.R("RTERM", 50, (0.9, 0.45), (0.9, -1.15), side="left")
    S.gnd((0.9, -1.15))
    S.dot((0.9, 0.45))
    S.text((x_a + 0.25, 1.5), "U1\nTHS3001", ha="right")
    S.wire(u["out"], (x_j - 2.0, 0.0))
    S.R("RL", 276, (x_u, 0.0), (x_u, -1.6), side="right")
    S.gnd((x_u, -1.6))
    S.R("RFB", 1020, (x_j - 2.0, 0.0), (x_j, 0.0), side="top")
    S.dot((x_u, 0.0))
    # the inverting input runs under U1, across its negative supply lead, to inn
    S.wire(u["-"], (x_a, -y_f), (x_j, -y_f), (x_j, 0.0))
    S.R("RG", 236, (x_j, -y_f), (x_j, -y_f - 1.6), side="right")
    S.gnd((x_j, -y_f - 1.6))
    S.dot((x_j, -y_f))
    S.R("RF", 7800, (x_j, 0.0), (x_j + 2.0, 0.0), side="top")
    S.dot((x_j, 0.0))
    S.wire((x_j + 2.0, 0.0), (x_out, 0.0))
    S.offsheet((x_out, 0.0), "outi")
    for s in (1, -1):                          # s = 1: positive supply path, s = -1: negative
        up = s > 0
        # level shifter: base on the +-15 V rail, emitter = U1's supply pin
        S.wire(u["v+"] if up else u["v-"], (xs, s * (y_s - BY)))
        S.Q("QS1" if up else "QS2", "KSC3503" if up else "KSA1381", (xs - BX, s * y_s))
        S.wire((xs - BX, s * y_s), (xs - BX - 0.7, s * y_s))
        S.rail((xs - BX - 0.7, s * y_s), 15 * s, "vpl" if up else "vnl")
        # current mirror at the 120 V rail, its input QM1 (QM3) above the level shifter
        S.wire((xs, s * (y_s + BY)), (xs, s * (y_m - BY)))
        S.Q("QM1" if up else "QM3", "KSA1381" if up else "KSC3503", (xs + BX, s * y_m), mirror=True)
        S.Q("QM2" if up else "QM4", "KSA1381" if up else "KSC3503", (x_m - BX, s * y_m))
        S.wire((xs + BX, s * y_m), (x_m - BX, s * y_m))
        S.wire((xs, s * y_d), (xs + 1.0, s * y_d), (xs + 1.0, s * y_m))
        S.dot((xs, s * y_d))
        S.dot((xs + 1.0, s * y_m))
        S.R("RM1" if up else "RM3", 47, (xs, s * (y_m + BY)), (xs, s * YT), side="left")
        S.R("RM2" if up else "RM4", 47, (x_m, s * (y_m + BY)), (x_m, s * YT), side="right")
        S.rail_line((xs - 1.0, s * YT), (x_m, s * YT), 120 * s, "vp" if up else "vn")
        S.dot((xs, s * YT))
        # cascode from the mirror output onto the node
        S.wire((x_m, s * (y_m - BY)), (x_m, s * (y_k + BY)))
        S.Q("Q11" if up else "Q12", "KSA1381" if up else "KSC3503", (x_m - BX, s * y_k))
        S.wire((x_m - BX, s * y_k), (x_m - BX - 0.7, s * y_k))
        S.rail((x_m - BX - 0.7, s * y_k), 112 * s, "bcv1" if up else "bcv2")
        S.wire((x_m, s * (y_k - BY)), (x_m, s * y_bp), (x_out, s * y_bp))
        S.C("CC1" if up else "CC2", 3e-12, (x_cc, s * y_bp), (x_cc, s * y_bp - 1.2), side="right")
        S.gnd((x_cc, s * y_bp - 1.2))
        S.dot((x_cc, s * y_bp))
        S.offsheet((x_out, s * y_bp), "bp" if up else "bn")
    return S


# Design C2 front end -----------------------------------------------------------------------
def sheet_front_c2() -> Sch:
    """U1, inverting for the input because the converter inverts, drives the emitters of the
    input cascodes Q5 and Q7 through RP and RN; from the cascodes' collectors on, the drawing is
    design A's (RC1/RC3, the VAS Q9/Q10 and its cascodes Q11/Q12).  The non-inverting input's
    wire to RF crosses the lead between uo and RN."""
    S = Sch("design C2 front end")
    YT = 7.6
    x_a = 5.7                                  # U1's inverting input (upper input lead)
    S.OA("XU1", "THS3001", (x_a, 0.45), minus_on_top=True, supply_pins=True)
    u = S.comps["XU1"]["pins"]
    x_n = x_a - 1.8                            # ni: RIN, RFB and U1's inverting input
    x_f, x_c = 8.7, 9.6                        # RFB's tap on uo; uo at RP/RN, the cascodes' column
    x_v = x_c + 4.0                            # base anchors of the VAS and its cascodes
    xv = x_v + BX
    x_cc, x_out = xv + 2.8, xv + 4.5           # CC1/CC2 clear of the Q11/Q12 labels
    y5, ya, y11, y_bp = 4.2, 5.5, 3.9, 3.0     # input cascodes, a1/b1, VAS cascodes, bp/bn
    y_fb, y_i = 2.4, 1.7                       # RFB's loop, the non-inverting input's wire
    # input, termination, input resistor, U1 on the +-15 V rails
    S.offsheet((0.0, 0.45), "in", side="left")
    S.wire((0.0, 0.45), (1.5, 0.45))
    S.R("RTERM", 50, (0.9, 0.45), (0.9, -1.15), side="left")
    S.gnd((0.9, -1.15))
    S.dot((0.9, 0.45))
    S.R("RIN", 200, (1.5, 0.45), (3.5, 0.45), side="top")
    S.wire((3.5, 0.45), u["-"])
    S.dot((x_n, 0.45))
    S.rail(u["v+"], 15, "vpl", side="right")
    S.rail(u["v-"], -15, "vnl", side="right")
    S.text((x_a + 0.2, 1.4), "U1\nTHS3001", ha="right")
    # local feedback RFB over U1
    xr = 0.5 * (x_n + x_f) - 1.0
    S.wire((x_n, 0.45), (x_n, y_fb), (xr, y_fb))
    S.R("RFB", 1000, (xr, y_fb), (xr + 2.0, y_fb), side="top")
    S.wire((xr + 2.0, y_fb), (x_f, y_fb), (x_f, 0.0))
    S.wire(u["out"], (x_c, 0.0))
    S.dot((x_f, 0.0))
    S.dot((x_c, 0.0))
    # the non-inverting input: RG to ground, then across RN's lead to RF and outi
    x_rf = x_c + 1.0
    S.wire(u["+"], (x_a, -y_i), (x_rf, -y_i))
    S.R("RG", 82.98, (x_a, -y_i), (x_a, -y_i - 1.6), side="left")
    S.gnd((x_a, -y_i - 1.6))
    S.dot((x_a, -y_i))
    S.R("RF", 3900, (x_rf, -y_i), (x_rf + 2.0, -y_i), side="top")
    S.wire((x_rf + 2.0, -y_i), (x_out, -y_i))
    S.offsheet((x_out, -y_i), "outi")
    for s in (1, -1):                          # s = 1: upper half (Q5), s = -1: lower half (Q7)
        up = s > 0
        # converter resistor into the input cascode's emitter
        S.wire((x_c, 0.0), (x_c, s * (y5 - BY - 1.6)))
        S.R("RP" if up else "RN", 1130, (x_c, s * (y5 - BY - 1.6)), (x_c, s * (y5 - BY)), side="right")
        S.Q("Q5" if up else "Q7", "KSC3503" if up else "KSA1381", (x_c - BX, s * y5))
        S.wire((x_c - BX, s * y5), (x_c - BX - 0.7, s * y5))
        S.rail((x_c - BX - 0.7, s * y5), 11.3 * s, "bcn" if up else "bcp")
        # collector resistor, voltage amplifier and its cascode, as in design A
        S.wire((x_c, s * (y5 + BY)), (x_c, s * (ya + 0.4)))
        S.R("RC1" if up else "RC3", 100, (x_c, s * (ya + 0.4)), (x_c, s * YT), side="left")
        S.wire((x_c, s * ya), (x_v, s * ya))
        S.dot((x_c, s * ya))
        S.Q("Q9" if up else "Q10", "2N3906" if up else "2N3904", (x_v, s * ya))
        S.R("REV1" if up else "REV2", 33, (xv, s * (ya + BY)), (xv, s * YT), side="right")
        S.wire((xv, s * (ya - BY)), (xv, s * (y11 + BY)))
        S.Q("Q11" if up else "Q12", "KSA1381" if up else "KSC3503", (x_v, s * y11))
        S.wire((x_v, s * y11), (x_v - 0.7, s * y11))
        S.rail((x_v - 0.7, s * y11), 114 * s, "bcv1" if up else "bcv2")
        S.wire((xv, s * (y11 - BY)), (xv, s * y_bp), (x_out, s * y_bp))
        S.C("CC1" if up else "CC2", 3e-12, (x_cc, s * y_bp), (x_cc, s * y_bp - 1.2), side="right")
        S.gnd((x_cc, s * y_bp - 1.2))
        S.dot((x_cc, s * y_bp))
        S.offsheet((x_out, s * y_bp), "bp" if up else "bn")
        S.rail_line((x_c - 1.0, s * YT), (xv, s * YT), 120 * s, "vp" if up else "vn")
        S.dot((x_c, s * YT))
    return S


# Design A2's paired drivers ------------------------------------------------------------------
def sheet_a2_drivers() -> Sch:
    S = Sch("design A2 drivers")
    YB, YD, YT = 3.4, 1.3, 5.0
    xa, xb = 2.6, 3.6                         # base anchors of the left and right drivers
    xca, xcb = xa - BX, xb + BX
    xm = 0.5 * (xa + xb)
    x_rd, x_cdd, x_out = 6.3, 7.4, 9.4
    for s in (1, -1):
        up = s > 0
        n1, n2 = ("Q13", "Q13B") if up else ("Q14", "Q14B")
        part = "FZT458" if up else "FZT558"
        S.Q(n1, part, (xa, s * YB), mirror=True)
        S.Q(n2, part, (xb, s * YB))
        S.wire((xa, s * YB), (xb, s * YB))
        S.dot((xm, s * YB))
        S.wire((xm, s * YB), (xm, s * 2.5))
        S.offsheet((xm, s * 2.5), "bp" if up else "bn", side="bottom" if up else "top")
        S.R("R13A" if up else "R14A", 4.7, (xca, s * (YB - BY)), (xca, s * YD), side="left")
        S.R("R13B" if up else "R14B", 4.7, (xcb, s * (YB - BY)), (xcb, s * YD), side="right")
        S.wire((xca, s * YD), (x_out, s * YD))
        S.dot((xcb, s * YD))
        S.offsheet((x_out, s * YD), "d1" if up else "d2")
        S.rail_line((xca - 1.0, s * YT), (xcb, s * YT), 120 * s, "vp" if up else "vn")
        S.wire((xca, s * (YB + BY)), (xca, s * YT))
        S.wire((xcb, s * (YB + BY)), (xcb, s * YT))
        S.dot((xca, s * YT))
    S.R("RD", 100, (x_rd, YD), (x_rd, -YD), side="left")
    S.C("CDD", 1e-6, (x_cdd, YD), (x_cdd, -YD), side="right")
    for x in (x_rd, x_cdd):
        S.dot((x, YD))
        S.dot((x, -YD))
    return S


# Design A with the DC servo ------------------------------------------------------------------
def sheet_servo() -> Sch:
    S = Sch("servo")
    xa = 4.0                                   # inputs of the main amplifier
    A = S.OA("X1", "HVA", (xa, 0.0), minus_on_top=False, scale=1.3, kind="X", name="design A",
             name_dxy=(-0.4, 0.0))
    y_in = A.in2[1]
    x_o, yo = A.out[0] + 0.9, A.out[1]
    S.offsheet((0.0, y_in), "in", side="left")
    S.wire((0.0, y_in), A.in2)
    S.R("RTERM", 50, (1.2, y_in), (1.2, y_in - 1.6), side="right")
    S.gnd((1.2, y_in - 1.6))
    S.dot((1.2, y_in))
    # gain network under the main amplifier
    xn, yn = 2.6, -1.3
    S.wire(A.in1, (xn, 0.0), (xn, yn))
    S.R("RG", 100, (xn, yn), (xn, yn - 1.6), side="left")
    S.gnd((xn, yn - 1.6))
    S.wire((xn, yn), (xa + 0.9, yn))
    S.dot((xn, yn))
    S.R("RF", 3900, (xa + 0.9, yn), (xa + 2.9, yn), side="bottom")
    S.wire((xa + 2.9, yn), (x_o, yn), (x_o, yo))
    S.wire(A.out, (x_o + 0.7, yo))
    S.dot((x_o, yo))
    S.netlabel((x_o, yo), "outi", dxy=(0.0, 0.12))
    # series resistor, load, divider
    x_rs = x_o + 0.7
    S.R("RS", 47, (x_rs, yo), (x_rs + 2.0, yo), side="top")
    x_cl, x_dv, x_t = x_rs + 2.7, x_rs + 4.4, x_rs + 5.6
    S.wire((x_rs + 2.0, yo), (x_t, yo))
    S.C("CL", 300e-12, (x_cl, yo), (x_cl, yo - 1.6), side="left")
    S.gnd((x_cl, yo - 1.6))
    S.dot((x_cl, yo))
    S.R("RD1", 39e3, (x_dv, yo), (x_dv, -2.1), side="right")
    S.R("RD2", 1e3, (x_dv, -2.1), (x_dv, -3.9), side="right")
    S.gnd((x_dv, -3.9))
    S.dot((x_dv, yo))
    S.dot((x_dv, -2.1))
    S.offsheet((x_t, yo), "out")
    # servo integrator U1 (LT1028 class), facing left, below the gain network
    xs = 8.4
    U = S.OA("XU1", "OPBEH", (xs, -6.0), minus_on_top=False, scale=0.72, left=True, name="U1")
    yminus, yplus = U.in1[1], U.in2[1]
    S.wire((x_dv, -2.1), (x_dv - 1.0, -2.1), (x_dv - 1.0, yplus), U.in2)
    xsn = xs + 0.6
    yc = yminus - 0.8
    S.wire(U.in1, (xsn, yminus), (xsn, yc))
    S.C("CSI", 1e-9, (xsn, yc), (U.out[0] - 0.6, yc), side="bottom")
    S.wire((U.out[0] - 0.6, yc), (U.out[0] - 0.6, U.out[1]))
    xi = U.out[0] - 1.4
    S.wire(U.out, (xi, U.out[1]))
    S.dot((U.out[0] - 0.6, U.out[1]))
    yb = yc - 1.5
    S.dot((xsn, yc))
    S.wire((xsn, yc), (xsn, yb))
    S.R("RSI", 10e3, (xsn, yb), (3.4, yb), side="bottom")
    S.wire((3.4, yb), (0.6, yb), (0.6, y_in))
    S.dot((0.6, y_in))
    # injection into the inverting input
    S.R("RINJ", 100e3, (xi, U.out[1]), (xi, yn - 1.0), side="right")
    S.wire((xi, yn - 1.0), (xi, yn))
    S.dot((xi, yn))
    return S


# Four modules in parallel -------------------------------------------------------------------
def sheet_four_modules() -> Sch:
    S = Sch("four modules")
    pitch = 4.1
    x_bus, xa = 1.8, 4.6
    ys = [1.5 * pitch - k * pitch for k in range(4)]
    S.offsheet((0.0, 0.0), "in", side="left")
    S.wire((0.0, 0.0), (x_bus, 0.0))
    S.R("RTERM", 50, (0.9, 0.0), (0.9, -1.6), side="left")
    S.gnd((0.9, -1.6))
    S.dot((0.9, 0.0))
    S.wire((x_bus, ys[0] + 0.9), (x_bus, ys[-1] + 0.9))
    S.dot((x_bus, 0.0))
    x_out = None
    for k, y in enumerate(ys, start=1):
        A = S.OA(f"X{k}", "HVA", (xa, y), minus_on_top=False, scale=0.72, kind="X", name=f"X{k}",
                 name_dxy=(-0.25, 0.0))
        S.wire((x_bus, y + 0.9), A.in2)
        if k not in (1, 4):
            S.dot((x_bus, y + 0.9))
        xn, yn = xa - 0.7, y - 0.9
        S.wire(A.in1, (xn, y), (xn, yn))
        S.R(f"RG{k}", 100, (xn, yn), (xn, yn - 1.2), side="left")
        S.gnd((xn, yn - 1.2))
        S.wire((xn, yn), (xa + 0.2, yn))
        S.dot((xn, yn))
        S.R(f"RF{k}", 3900, (xa + 0.2, yn), (xa + 2.2, yn), side="bottom")
        xo = A.out[0] + 0.7
        S.wire((xa + 2.2, yn), (xo, yn), (xo, A.out[1]))
        S.wire(A.out, (xo + 0.5, A.out[1]))
        S.dot((xo, A.out[1]))
        S.R(f"RS{k}", 47, (xo + 0.5, A.out[1]), (xo + 2.5, A.out[1]), side="top")
        x_out = xo + 3.4
        S.wire((xo + 2.5, A.out[1]), (x_out, A.out[1]))
        if k not in (1, 4):
            S.dot((x_out, A.out[1]))
    y_top, y_bot = ys[0] + 0.45, ys[-1] + 0.45
    S.wire((x_out, y_top), (x_out, y_bot))
    yc = 0.5 * (y_top + y_bot)
    S.wire((x_out, yc), (x_out + 2.8, yc))
    S.dot((x_out, yc))
    S.C("CL", 1e-9, (x_out + 1.4, yc), (x_out + 1.4, yc - 1.6), side="right")
    S.gnd((x_out + 1.4, yc - 1.6))
    S.dot((x_out + 1.4, yc))
    S.offsheet((x_out + 2.8, yc), "out")
    return S


# Bridge ---------------------------------------------------------------------------------------
def sheet_bridge() -> Sch:
    S = Sch("bridge")
    h, pitch = 1.4, 2.0
    x_a = 1.8                                 # side A input bus
    ya = [pitch * (k + 1) for k in range(4)]
    yb = [-pitch * (k + 1) for k in range(4)]
    S.offsheet((0.0, 0.0), "in", side="left")
    S.wire((0.0, 0.0), (x_a, 0.0))
    S.R("RTERM", 50, (0.9, 0.0), (0.9, -1.6), side="left")
    S.gnd((0.9, -1.6))
    S.dot((0.9, 0.0))
    S.wire((x_a, 0.0), (x_a, ya[-1]))
    yi = -1.0
    S.wire((x_a, 0.0), (x_a, yi))
    S.dot((x_a, 0.0))
    inv_out = S.block("EINV", (x_a, yi), f"{MINUS}1", h=h, kind="E", implicit=("out-", "in-"))
    x_b = inv_out[0] + 0.5                    # side B input bus
    S.wire(inv_out, (x_b, yi), (x_b, yb[-1]))
    x_blk = x_b + 2.0
    x_rs = None
    for side, ys, xbus in (("a", ya, x_a), ("b", yb, x_b)):
        for k, y in enumerate(ys, start=1):
            S.wire((xbus, y), (x_blk, y))
            if k < 4:
                S.dot((xbus, y))
            S.text((0.5 * (xbus + x_blk), y + 0.12), f"X{side}{k}", ha="center", va="bottom")
            o = S.block(f"X{side}{k}", (x_blk, y), "A1", h=h)
            x_rs = o[0] + 0.5
            S.wire(o, (x_rs, y))
            S.R(f"RS{side}{k}", 47, (x_rs, y), (x_rs + 2.0, y), side="top")
            S.wire((x_rs + 2.0, y), (x_rs + 2.8, y))
    x_o = x_rs + 2.8
    for ys in (ya, yb):
        S.wire((x_o, ys[0]), (x_o, ys[-1]))
        for y in ys[1:-1]:
            S.dot((x_o, y))
    x_cl = x_o + 1.4
    S.wire((x_o, ya[0]), (x_cl + 1.4, ya[0]))
    S.wire((x_o, yb[0]), (x_cl + 1.4, yb[0]))
    S.dot((x_o, ya[0]))
    S.dot((x_o, yb[0]))
    S.C("CL", 1e-9, (x_cl, ya[0]), (x_cl, yb[0]), side="right")
    S.dot((x_cl, ya[0]))
    S.dot((x_cl, yb[0]))
    S.offsheet((x_cl + 1.4, ya[0]), "outa")
    S.offsheet((x_cl + 1.4, yb[0]), "outb")
    return S


# ============================================================================ geometry checks ==
class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[ra] = rb


def on_seg(p, a, b) -> bool:
    """True if p lies strictly inside segment ab."""
    (px, py), (ax, ay), (bx, by) = p, a, b
    L2 = (bx - ax) ** 2 + (by - ay) ** 2
    if L2 < TOL ** 2:
        return False
    L = math.sqrt(L2)
    if abs((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / L > TOL:
        return False
    t = ((px - ax) * (bx - ax) + (py - ay) * (by - ay)) / L2
    return TOL / L < t < 1 - TOL / L


def crossing(a, b, c, d):
    """Interior intersection point of segments ab and cd, or None."""
    (x1, y1), (x2, y2), (x3, y3), (x4, y4) = a, b, c, d
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(den) < 1e-12:
        return None
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    u = ((x1 - x3) * (y1 - y2) - (y1 - y3) * (x1 - x2)) / den
    l1, l2 = math.hypot(x2 - x1, y2 - y1), math.hypot(x4 - x3, y4 - y3)
    if TOL < t * l1 < l1 - TOL and TOL < u * l2 < l2 - TOL:
        return (round(x1 + t * (x2 - x1), 3), round(y1 + t * (y2 - y1), 3))
    return None


def overlap(a, b, p1, p2) -> bool:
    """True if segments ab and p1p2 are collinear and share more than a point."""
    (ax, ay), (bx, by) = a, b
    L = math.hypot(bx - ax, by - ay)
    if L < TOL:
        return False
    for (px, py) in (p1, p2):
        if abs((bx - ax) * (py - ay) - (by - ay) * (px - ax)) / L > TOL:
            return False
    ux, uy = (bx - ax) / L, (by - ay) / L
    s1 = sorted([0.0, L])
    t1, t2 = sorted([(p1[0] - ax) * ux + (p1[1] - ay) * uy, (p2[0] - ax) * ux + (p2[1] - ay) * uy])
    return min(s1[1], t2) - max(s1[0], t1) > TOL


def sheet_points(S: Sch):
    pts = set()
    for a, b in S.wires:
        pts |= {a, b}
    for c in S.comps.values():
        pts |= set(c["pins"].values())
    for p, *_ in S.ties:
        pts.add(p)
    return pts


def sheet_nets(S: Sch, uf: UF, key=lambda p: p):
    pts = sheet_points(S)
    for p in pts:
        uf.find(key(p))
    for a, b in S.wires:
        uf.union(key(a), key(b))
        for p in pts:
            if p != a and p != b and on_seg(p, a, b):
                uf.union(key(p), key(a))
    return pts


def check_geometry(S: Sch) -> list[str]:
    """Junction dots, crossings, wires over parts, dangling pins; returns problem lines."""
    out = []
    pts = sheet_points(S)
    deg = Counter()
    for a, b in S.wires:
        deg[a] += 1
        deg[b] += 1
        for p in pts:
            if p != a and p != b and on_seg(p, a, b):
                deg[p] += 2
    for c in S.comps.values():
        for p in c["pins"].values():
            deg[p] += 1
    for p, _, _, kind in S.ties:
        if kind != "label":
            deg[p] += 1
    need = {p for p, d in deg.items() if d >= 3}
    have = set(S.dots)
    for p in sorted(need - have):
        out.append(f"missing junction dot at {p}")
    for p in sorted(have - need):
        out.append(f"dot without a junction at {p}")
    for p, d in deg.items():
        if d >= 4:
            out.append(f"four-way junction at {p}")
    crosses = []
    for i, (a, b) in enumerate(S.wires):
        for c, d in S.wires[i + 1:]:
            x = crossing(a, b, c, d)
            if x:
                crosses.append(x)
    # wires over two-terminal parts and through transistor bodies
    for ref, c in S.comps.items():
        if c["kind"] in ("R", "C"):
            p1, p2 = c["pins"]["1"], c["pins"]["2"]
            for a, b in S.wires:
                if overlap(a, b, p1, p2):
                    out.append(f"wire {a}-{b} runs over {ref}")
        if c["kind"] in ("npn", "pnp", "nmos", "pmos"):
            cx, cy = c["center"]
            for a, b in S.wires:
                if a in c["pins"].values() or b in c["pins"].values():
                    continue
                (ax, ay), (bx, by) = a, b
                L2 = (bx - ax) ** 2 + (by - ay) ** 2
                t = max(0.0, min(1.0, ((cx - ax) * (bx - ax) + (cy - ay) * (by - ay)) / L2)) if L2 else 0
                dist = math.hypot(ax + t * (bx - ax) - cx, ay + t * (by - ay) - cy)
                if dist < 0.5:
                    out.append(f"wire {a}-{b} passes through {ref}")
    uf = UF()
    sheet_nets(S, uf)
    members = defaultdict(int)
    for c in S.comps.values():
        for p in c["pins"].values():
            members[uf.find(p)] += 1
    for p, *_ in S.ties:
        members[uf.find(p)] += 1
    for ref, c in S.comps.items():
        for pin, p in c["pins"].items():
            if members[uf.find(p)] < 2:
                out.append(f"{ref} pin {pin} at {p} is connected to nothing")
    return out, crosses


# ============================================================================== netlist side ==
SI = {"f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6, "m": 1e-3, "k": 1e3, "meg": 1e6, "g": 1e9}


def num(s: str) -> float:
    m = re.match(r"^([-+]?[0-9]*\.?[0-9]+(?:e[-+]?[0-9]+)?)(meg|[fpnumkg])?", s.strip().lower())
    return float(m.group(1)) * (SI[m.group(2)] if m.group(2) else 1.0)


def parse(path: Path):
    subckts, top, cur = {}, [], None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("*"):
            continue
        low = line.lower()
        if low.startswith(".subckt"):
            t = low.split()
            cur = dict(name=t[1], pins=t[2:], elems=[], text=[])
            subckts[t[1]] = cur
            continue
        if low.startswith(".ends"):
            cur = None
            continue
        if line.startswith("."):
            continue
        e = element(line)
        if cur is not None:
            cur["elems"].append(e)
            cur["text"].append(low)
        else:
            top.append(e)
    return subckts, top


def element(line: str) -> dict:
    t = line.split()
    low = [x.lower() for x in t]
    ref, c = low[0], low[0][0]
    if c in "rc":
        return dict(ref=ref, type=c, nodes=low[1:3], value=num(t[3]))
    if c == "q":
        return dict(ref=ref, type="q", nodes=low[1:4], model=t[4].upper())
    if c == "x":
        body = t[1:low.index("params:")] if "params:" in low else t[1:]
        return dict(ref=ref, type="x", nodes=[x.lower() for x in body[:-1]], model=body[-1].upper())
    if c == "v":
        rest = low[3:]
        dc = num(rest[1]) if rest and rest[0] == "dc" else (num(rest[0]) if rest else 0.0)
        return dict(ref=ref, type="v", nodes=low[1:3], value=dc,
                    stim=("pulse(" in line.lower() or "sin(" in line.lower()))
    if c == "e":
        return dict(ref=ref, type="e", nodes=low[1:5], value=num(t[5]))
    raise ValueError(line)


def flatten(subckts, top, inst):
    """Top level with instance `inst` of an amplifier subcircuit expanded in place."""
    x = next(e for e in top if e["ref"] == inst)
    sc = subckts[x["model"].lower()]
    pmap = dict(zip(sc["pins"], x["nodes"]))
    out = [e for e in top if e["ref"] != inst]
    for e in sc["elems"]:
        out.append(dict(e, nodes=[pmap.get(n, n) for n in e["nodes"]]))
    return out


def netlist_comps(elems):
    comps, sources, shorts = {}, [], []
    for e in elems:
        r, t = e["ref"], e["type"]
        if t in "rc":
            comps[r] = dict(kind=t.upper(), pins={"1": e["nodes"][0], "2": e["nodes"][1]}, value=e["value"])
        elif t in "qx" and e["model"] in BJT:
            comps[r] = dict(kind=BJT[e["model"]], pins=dict(zip("cbe", e["nodes"])), part=e["model"])
        elif t == "x" and e["model"] in FET:
            comps[r] = dict(kind=FET[e["model"]], pins=dict(zip("dgs", e["nodes"])), part=e["model"])
        elif t == "x" and e["model"] == "OPBEH":
            comps[r] = dict(kind="OA", pins=dict(zip(["+", "-", "out", "v+", "v-"], e["nodes"])), part="OPBEH")
        elif t == "x" and e["model"] == "THS3001":     # TI's pin order: IN+, IN-, V+, V-, OUT
            comps[r] = dict(kind="OA", pins=dict(zip(["+", "-", "v+", "v-", "out"], e["nodes"])), part="THS3001")
        elif t == "x" and e["model"].startswith("HVA"):
            comps[r] = dict(kind="X", pins=dict(zip(["inp", "inn", "outi", "vp", "vn", "vpl", "vnl"], e["nodes"])),
                            part=e["model"])
        elif t == "e":
            comps[r] = dict(kind="E", pins=dict(zip(["out", "out-", "in", "in-"], e["nodes"])), value=e["value"])
        elif t == "v":
            if e["stim"]:
                continue
            if e["value"] == 0:
                shorts.append(tuple(e["nodes"]))
            else:
                sources.append(e)
        else:
            raise ValueError(e)
    return comps, sources, shorts


def node_volts(sources) -> dict:
    v = {"0": 0.0}
    changed = True
    while changed:
        changed = False
        for s in sources:
            a, b = s["nodes"]
            if a in v and b not in v:
                v[b] = v[a] - s["value"]
                changed = True
            elif b in v and a not in v:
                v[a] = v[b] + s["value"]
                changed = True
    return v


def group_modules(comps):
    """Replace each module instance and its RF/RG by one block M(in, out) after checking that
    RF joins its output to its inverting input and RG its inverting input to ground."""
    out, problems = dict(comps), []
    for r, c in comps.items():
        if c["kind"] != "X":
            continue
        suffix = r[1:]
        rf, rg = out.pop("rf" + suffix, None), out.pop("rg" + suffix, None)
        inn, outi = c["pins"]["inn"], c["pins"]["outi"]
        if not rf or {rf["pins"]["1"], rf["pins"]["2"]} != {inn, outi} or rf["value"] != 3900:
            problems.append(f"{r}: RF{suffix} is not 3.9 kOhm from {outi} to {inn}")
        if not rg or {rg["pins"]["1"], rg["pins"]["2"]} != {inn, "0"} or rg["value"] != 100:
            problems.append(f"{r}: RG{suffix} is not 100 Ohm from {inn} to ground")
        out[r] = dict(kind="M", pins={"in": c["pins"]["inp"], "out": outi}, part=c["part"])
    return out, problems


# ======================================================================== drawing vs netlist ==
def drawn_key(ref: str) -> str:
    r = ref.lower()
    return "x" + r if re.fullmatch(r"q(5|6|7|8|9|10|11|12|13|14|15|16)b?|qs[12]|qm[1-4]", r) else r


def lvs(title, sheets, comps, sources, shorts, exclude=None, subst=None, value_over=None, only=None):
    """Compare the drawn parts and nets of `sheets` with netlist parts `comps`; returns problems."""
    subst, value_over, exclude = subst or {}, value_over or {}, exclude or {}
    probs = []
    rep = {}
    for a, b in shorts:                        # 0-V sources join their two nodes
        rep[b] = rep.get(a, a)
    norm = lambda n: rep.get(n, n)
    comps = {r: dict(c, pins={k: norm(v) for k, v in c["pins"].items()}) for r, c in comps.items()}
    volts = node_volts(sources)
    uf = UF()
    drawn, ties_by_net = {}, defaultdict(set)
    for S in sheets:                           # all unions first: geometry, then net names
        key = lambda p, S=S: (S.name, p)
        sheet_nets(S, uf, key)
        for p, net, txt, _ in S.ties:
            uf.union(key(p), ("tie", net))
    for S in sheets:
        for ref, c in S.comps.items():
            if ref in exclude.get(S.name, ()) or (only and ref not in only):
                continue
            k = ref.lower() if ref.lower() in comps else drawn_key(ref)
            if k in drawn:
                probs.append(f"{ref} drawn on two sheets")
            drawn[k] = dict(c, ref=ref, pins={pn: uf.find((S.name, p)) for pn, p in c["pins"].items()})
    for S in sheets:
        for p, net, txt, _ in S.ties:
            ties_by_net[uf.find((S.name, p))].add((net, txt))
    for root, names in ties_by_net.items():
        if len({n for n, _ in names}) > 1:
            probs.append(f"one drawn net carries several names: {sorted(names)}")
    if only:
        comps = {r: c for r, c in comps.items() if drawn_key(r) in {drawn_key(o) for o in only}
                 or r in {o.lower() for o in only}}
    nl = set(comps)
    dk = set(drawn)
    for r in sorted(nl - dk):
        probs.append(f"{r} is in the netlist but not drawn")
    for r in sorted(dk - nl):
        probs.append(f"{drawn[r]['ref']} is drawn but not in the netlist")
    # Each drawn net is assigned the netlist node that most of its labels and pins say it is
    # (labels count ten times a pin); two-terminal parts then vote for the node at their other
    # end, and the assignment is repeated until it settles.  Every label or pin that disagrees
    # with its net's assignment is reported by name.
    base_votes = defaultdict(Counter)
    claims = []
    for root, names in ties_by_net.items():
        net = sorted(names)[0][0]
        base_votes[root][norm(net)] += 10
        claims.append((root, norm(net), f"label {net}"))
    two = []
    nparts = 0
    for r in sorted(nl & dk):
        c, d = comps[r], drawn[r]
        nparts += 1
        if c["kind"] != d["kind"]:
            probs.append(f"{d['ref']}: drawn as {d['kind']}, netlist has {c['kind']}")
            continue
        part = subst.get(d["ref"], d.get("part"))
        if c["kind"] in ("npn", "pnp", "nmos", "pmos", "OA") and c.get("part") and part and part != c["part"]:
            probs.append(f"{d['ref']}: drawn part {part}, netlist {c['part']}")
        if c["kind"] in ("R", "C"):
            want = value_over.get(d["ref"], None)
            allowed = {want} if want is not None else (d.get("values") or {d["value"]})
            if not any(abs(c["value"] - a) <= 1e-6 * max(1.0, abs(a)) + 1e-18 for a in allowed):
                probs.append(f"{d['ref']}: drawn {sorted(allowed)}, netlist {c['value']:g}")
            two.append((d, c))
            continue
        if c["kind"] == "E" and abs(c["value"] + 1) > 1e-9:
            probs.append(f"{d['ref']}: gain {c['value']}, drawn as an inverter")
        for pin, node in c["pins"].items():
            if pin in d.get("implicit", set()):
                if c["kind"] == "E" and node != "0":
                    probs.append(f"{d['ref']}: implicit pin {pin} is {node}, not ground")
                continue
            if pin not in d["pins"]:
                probs.append(f"{d['ref']}: pin {pin} not drawn")
                continue
            base_votes[d["pins"][pin]][node] += 1
            claims.append((d["pins"][pin], node, f"{d['ref']}.{pin}"))
    mapping = {}
    for _ in range(len(two) + 3):
        votes = defaultdict(Counter, {k: Counter(v) for k, v in base_votes.items()})
        for d, c in two:
            da, db = d["pins"]["1"], d["pins"]["2"]
            na, nb = c["pins"]["1"], c["pins"]["2"]
            for x, y in ((da, db), (db, da)):
                m = mapping.get(x)
                if m == na:
                    votes[y][nb] += 1
                elif m == nb:
                    votes[y][na] += 1
        new = {k: v.most_common(1)[0][0] for k, v in votes.items() if v}
        if new == mapping:
            break
        mapping = new
    for d_net, node, who in claims:
        if mapping.get(d_net) != node:
            probs.append(f"{who}: drawn on the net of netlist node {mapping.get(d_net)}, netlist says {node}")
    inv = defaultdict(list)
    for d_net, node in mapping.items():
        inv[node].append(d_net)
    for node, nets in inv.items():
        if len(nets) > 1:
            probs.append(f"netlist node {node} is drawn as {len(nets)} unconnected nets")
    for d, c in two:
        da, db = d["pins"]["1"], d["pins"]["2"]
        got = {mapping.get(da), mapping.get(db)}
        want = {c["pins"]["1"], c["pins"]["2"]}
        if got != want:
            probs.append(f"{d['ref']}: drawn between {sorted(map(str, got))}, netlist {sorted(want)}")
    # bias and supply labels carry the netlist's voltages
    implicit_only = set()
    for r, d in drawn.items():
        pass
    for root, names in ties_by_net.items():
        for net, txt in names:
            m = re.fullmatch(r"([+−]?)([0-9.]+) V", txt)
            if not m:
                continue
            v = float(m.group(2)) * (-1 if m.group(1) == MINUS else 1)
            node = norm(net)
            if node not in volts:
                probs.append(f"label {txt} on node {node}, which no netlist source sets")
            elif abs(volts[node] - v) > 1e-6:
                probs.append(f"label {txt} on node {node}, netlist {volts[node]:g} V")
    return probs, nparts, len(mapping)


# ===================================================================================== main ==
def subckt_text(nl, name):
    return [re.sub(r"\s+", " ", t) for t in nl[0][name]["text"]]


def run_checks(sheets: dict) -> bool:
    ok = True
    print("--- geometry")
    for S in sheets.values():
        probs, crosses = check_geometry(S)
        print(f"{S.name}: {len(S.comps)} parts, {len(S.wires)} wire segments, {len(S.dots)} dots, "
              f"{len(crosses)} wire crossings {crosses if crosses else ''}")
        for p in probs:
            print("   PROBLEM", p)
            ok = False
    print("--- drawings against netlists")
    A = parse(NETLISTS / "designA_vfa.cir")
    A1 = parse(NETLISTS / "designA_vfa_fzt_kt.cir")
    A2 = parse(NETLISTS / "designA_vfa_allfzt.cir")
    B = parse(NETLISTS / "designB_cfa.cir")
    SV = parse(NETLISTS / "designA_vfa_servo.cir")
    X4 = parse(NETLISTS / "designA1x4_1nF.cir")
    BR2 = parse(NETLISTS / "designA1_bridge2x2_1nF.cir")
    BR4 = parse(NETLISTS / "designA1_bridge4x4_1nF.cir")
    out, fa, fb = sheets["out"], sheets["fa"], sheets["fb"]
    sub_a1 = {"Q5": "FZT458", "Q6": "FZT458", "Q7": "FZT558", "Q8": "FZT558"}
    sub_a2 = dict(sub_a1, Q11="FZT558", Q12="FZT458")
    cases = [
        ("design A", A, "x1", [out, fa], {}, {}),
        ("design A1", A1, "x1", [out, fa], {}, sub_a1),
        ("design A2", A2, "x1", [out, fa, sheets["a2"]], {out.name: {"Q13", "Q14", "RD", "CDD"}}, sub_a2),
        ("design B", B, "x1", [out, fb], {}, {}),
    ]
    for title, nl, inst, shs, excl, sub in cases:
        comps, src, sh = netlist_comps(flatten(nl[0], nl[1], inst))
        probs, n, nn = lvs(title, shs, comps, src, sh, exclude=excl, subst=sub)
        ok &= report(title, probs, n, nn)
    # design C: each front end with the shared output stage, current limiters included
    C1 = parse(NETLISTS / "designC1_opamp_mirrors.cir")
    C2 = parse(NETLISTS / "designC2_opamp_cascodes.cir")
    for title, nl, front in (("design C1", C1, sheets["c1"]), ("design C2", C2, sheets["c2"])):
        comps, src, sh = netlist_comps(flatten(nl[0], nl[1], "x1"))
        probs, n, nn = lvs(title, [out, front], comps, src, sh)
        ok &= report(title, probs, n, nn)
    # designs A and C2 with the MOSFET output stage (Section 6.2).  The drawing names the part to
    # buy, the DPAK FDD5N50NZ; the netlists use onsemi's model of the same die in TO-220, FDP5N50NZ.
    AM = parse(NETLISTS / "designA_vfa_mosfet.cir")
    C2M = parse(NETLISTS / "designC2_opamp_cascodes_mosfet.cir")
    for title, nl, front in (("design A, MOSFET outputs", AM, fa), ("design C2, MOSFET outputs", C2M, sheets["c2"])):
        comps, src, sh = netlist_comps(flatten(nl[0], nl[1], "x1"))
        probs, n, nn = lvs(title, [sheets["om"], front], comps, src, sh, subst={"Q15": "FDP5N50NZ"})
        ok &= report(title, probs, n, nn)
    # design A with the delayed fold-back limit (Section 5.13): the fold sheet replaces the output-stage sheet's
    # output transistors, emitter resistors and current limiters; RB1 is 3016 ohm in this variant
    AF = parse(NETLISTS / "designA_vfa_foldback.cir")
    comps, src, sh = netlist_comps(flatten(AF[0], AF[1], "x1"))
    probs, n, nn = lvs("design A, fold-back limit", [out, fa, sheets["fo"]], comps, src, sh,
                       exclude={out.name: {"Q15", "Q16", "RO1", "RO2", "RL1", "RL2", "QL1", "QL2"}},
                       value_over={"RB1": 3016.0})
    ok &= report("design A, fold-back limit", probs, n, nn)
    # servo: top level against the servo sheet; its amplifier is design A's subcircuit
    comps, src, sh = netlist_comps(SV[1])
    probs, n, nn = lvs("servo", [sheets["sv"]], comps, src, sh)
    if subckt_text(SV, "hva") != subckt_text(A, "hva"):
        probs.append("the servo netlist's amplifier differs from design A's")
    ok &= report("design A with servo", probs, n, nn)
    # four modules: top level; each module is design A1's subcircuit
    comps, src, sh = netlist_comps(X4[1])
    probs, n, nn = lvs("four modules", [sheets["x4"]], comps, src, sh)
    ref_text = subckt_text(A1, "hva")
    for k in range(1, 5):
        if subckt_text(X4, f"hva{k}") != ref_text:
            probs.append(f"module HVA{k} differs from design A1's subcircuit")
    ok &= report("four modules", probs, n, nn)
    # bridges: modules grouped with their RF and RG; module = A1 with RB1 for 50 mA at +-65 V
    for title, nl, n_side, rs in (("bridge, four per side", BR4, 4, 47.0), ("bridge, two per side", BR2, 2, 22.0)):
        comps, src, sh = netlist_comps(nl[1])
        comps, gp = group_modules(comps)
        only = {"RTERM", "CL", "EINV"} | {f"X{s}{k}" for s in "ab" for k in range(1, n_side + 1)} \
            | {f"RS{s}{k}" for s in "ab" for k in range(1, n_side + 1)}
        # the sheet shows the four-per-side values; the two-per-side version uses 22 ohm
        over = {f"RS{s}{k}": rs for s in "ab" for k in range(1, n_side + 1)} if n_side == 2 else {}
        probs, n, nn = lvs(title, [sheets["br"]], comps, src, sh, value_over=over, only=only)
        probs += gp
        mod = [re.sub(r"rb1 bp bb \S+", "rb1 bp bb *", t) for t in subckt_text(nl, "hva")]
        ref = [re.sub(r"rb1 bp bb \S+", "rb1 bp bb *", t) for t in ref_text]
        if mod != ref:
            probs.append("the bridge module differs from design A1's subcircuit beyond RB1")
        ok &= report(title, probs, n, nn)
    return ok


def report(title, probs, n, nn) -> bool:
    print(f"{title}: {n} parts compared, {nn} nets matched, {len(probs)} problems")
    for p in probs:
        print("   PROBLEM", p)
    return not probs


def build() -> dict:
    ss.configure()
    return {"out": sheet_output(), "fa": sheet_front_a(), "fb": sheet_front_b(), "a2": sheet_a2_drivers(),
            "sv": sheet_servo(), "x4": sheet_four_modules(), "br": sheet_bridge(),
            "c1": sheet_front_c1(), "c2": sheet_front_c2(), "om": sheet_output(mos=True), "fo": sheet_foldback()}


STEMS = {"out": "schematic_output_stage", "fa": "schematic_designA_front_end",
         "fb": "schematic_designB_front_end", "a2": "schematic_designA2_drivers", "sv": "schematic_servo",
         "x4": "schematic_four_modules", "br": "schematic_bridge",
         "c1": "schematic_designC1_front_end", "c2": "schematic_designC2_front_end",
         "om": "schematic_output_stage_mosfet", "fo": "schematic_foldback"}


def main():
    outdir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "figures"
    sheets = build()
    ok = run_checks(sheets)
    for k, S in sheets.items():
        w, h = S.save(outdir / STEMS[k])
        print(f"saved {STEMS[k]}: drawing {w:.2f} in wide, canvas height {h:.2f} in")
    print("all checks passed" if ok else "CHECKS FAILED")


if __name__ == "__main__":
    main()
