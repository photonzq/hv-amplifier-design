"""Flow diagrams of Section 5.19: the recommended protection supervisor and the four designs it was compared with.

  fig33_supervisor_flow       the recommended supervisor: each output transistor's collector current, averaged by a
                              shunt with the local decoupling, and the output voltage, divided and filtered in the
                              same way, go to a slow multiplexed converter; the firmware estimates each transistor's
                              dissipation, averages and compares it, applies the second-breakdown rule and watches
                              the rails and the heat sink; an enable line with a watchdog and a heat-sink thermostat
                              switches the VAS cascodes off.
  fig35_alt_reactive_power    the load's reactive power from rectified load voltage and current (rejected).
  fig36_alt_random_instants   instantaneous output voltage and current sampled together at random instants by a slow
                              converter, mean of the products (exact, but needs wideband front ends).
  fig37_alt_multiplier        a wideband analog multiplier before a slow converter (works, but analog and wideband).
  fig38_alt_nyquist           a fast converter that resolves the drive waveform, product per sample (unnecessary).

Every diagram passes flow_style's Diagram.check() before it is saved (600-dpi PNG and PDF in ../figures).  The images
carry no numbers; the captions in the note give them.

Usage: python flow_supervisor.py
"""
from pathlib import Path

from flow_style import Diagram

FIG = Path(__file__).resolve().parent.parent / "figures"


def frac(target, block):
    """Fraction along block's left/right side at the height of target's centre."""
    return (target.y + target.h / 2 - block.y) / block.h


def recommended():
    d = Diagram(5, 4, cell_w=1.12, cell_h=0.74, gap_x=0.22, gap_y=0.40,
                verdict="Recommended: slow averaged signals and a slow converter", verdict_kind="good",
                legend_rows=4, legend_ncol=2)
    pair = d.block("pair", 0, 0, "Output pair", ["collector feeds"], role="stage")
    d.block("shunt", 1, 0, "Shunts", ["averaged by the", "decoupling"], role="sense")
    d.block("shift", 2, 0, "Level shift", ["difference", "amplifiers, high", "common mode"], role="sense")
    d.block("filt_i", 3, 0, "Filters", ["anti-alias"], role="sense")
    adc = d.block("adc", 4, 0, "ADC", ["multiplexed,", "slow"], role="adc", rowspan=3)
    outi = d.block("outi", 0, 1, "Output node", ["outi"], role="stage")
    d.block("div", 1, 1, "Divider", ["to ground"], role="sense")
    d.block("filt_v", 3, 1, "Filter", ["the same as", "for the currents"], role="sense")
    rails = d.block("rails", 0, 2, "Rails", ["and heat sink"], role="stage")
    d.block("divs", 1, 2, "Dividers", ["and thermistor"], role="sense")
    d.block("vas", 0, 3, "VAS cascodes", ["switched off"], role="stage")
    d.block("sw", 1, 3, "Switches", ["across the", "cascode zeners"], role="act")
    d.block("en", 2, 3, "Enable", ["watchdog and", "thermostat"], role="act")
    fw = d.block("fw", 3, 3, "Supervisor firmware",
                 ["estimate per transistor, average,", "compare; breakdown rule;", "rails and temperature"],
                 role="firm", colspan=2)
    d.link("pair", "shunt")
    d.link("shunt", "shift")
    d.link("shift", "filt_i")
    d.link("filt_i", "adc", fb=frac(pair, adc))
    d.link("outi", "div")
    d.link("div", "filt_v")
    d.link("filt_v", "adc", fb=frac(outi, adc))
    d.link("rails", "divs")
    d.link("divs", "adc", fb=frac(rails, adc))
    x_adc = adc.x + adc.w / 2
    d.link("adc", "fw", sa="b", sb="t", fa=0.5, fb=(x_adc - fw.x) / fw.w)
    d.link("fw", "en", sa="l", sb="r", kind="control")
    d.link("en", "sw", sa="l", sb="r", kind="control")
    d.link("sw", "vas", sa="l", sb="r", kind="control")
    return d.save(FIG / "fig33_supervisor_flow")


def alternative(stem, verdict, kind, sources, mid, end):
    """Three columns: two signal sources, one front-end block, one end block."""
    n_roles = len({sources[0][2], sources[1][2], mid[2], end[2]})
    d = Diagram(3, 2, cell_w=1.02, cell_h=0.74, gap_x=0.24, gap_y=0.40, verdict=verdict, verdict_kind=kind,
                legend_rows=n_roles + 1, legend_ncol=1)
    s0 = d.block("s0", 0, 0, *sources[0])
    s1 = d.block("s1", 0, 1, *sources[1])
    m = d.block("mid", 1, 0, mid[0], mid[1], role=mid[2], rowspan=2)
    d.block("end", 2, 0, end[0], end[1], role=end[2], rowspan=2)
    d.link("s0", "mid", fb=frac(s0, m))
    d.link("s1", "mid", fb=frac(s1, m))
    d.link("mid", "end")
    return d.save(FIG / stem)


def main():
    out = {"fig33_supervisor_flow": recommended()}
    out["fig35_alt_reactive_power"] = alternative(
        "fig35_alt_reactive_power", "Rejected: blind to a short at the load", "bad",
        [("Load voltage", ["zero in a short"], "problem"), ("Load current", ["across $R_S$"], "stage")],
        ("Rectifiers", ["and averages"], "sense"),
        ("Firmware", ["load reactive", "power against", "a threshold"], "firm"))
    out["fig36_alt_random_instants"] = alternative(
        "fig36_alt_random_instants", "Exact, but needs wideband front ends", "limited",
        [("Output node", ["outi"], "stage"), ("Load current", ["across $R_S$"], "stage")],
        ("Front ends", ["wideband,", "delay-matched,", "rejecting the", "common mode"], "problem"),
        ("Track-and-hold", ["pairs taken at", "random instants;", "mean of the", "products"], "adc"))
    out["fig37_alt_multiplier"] = alternative(
        "fig37_alt_multiplier", "Works, but analog and wideband", "limited",
        [("Output node", ["outi"], "stage"), ("Load current", ["across $R_S$"], "stage")],
        ("Front ends", ["wideband,", "delay-matched"], "problem"),
        ("Multiplier", ["analog and", "wideband; then", "average and a", "slow converter"], "analog"))
    out["fig38_alt_nyquist"] = alternative(
        "fig38_alt_nyquist", "Unnecessary: resolves the drive waveform", "bad",
        [("Output node", ["outi"], "stage"), ("Load current", ["across $R_S$"], "stage")],
        ("Front ends", ["wideband,", "delay-matched"], "sense"),
        ("Fast converter", ["product per", "sample in", "logic"], "problem"))
    for name, problems in out.items():
        print(f"{name}: {len(problems)} layout problems")


if __name__ == "__main__":
    main()
