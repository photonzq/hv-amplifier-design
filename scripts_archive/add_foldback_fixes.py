"""One-off edit of the note after the fold-back's second round of simulation (Section 5.13): the full network (RZ, a
diode in each fold transistor's collector, 220 pF across each current limiter's base resistor) replaces the RZ-only
network in Figure 29's caption, Table 22 and Figure 31's caption; the diodes' effect on the falling edge into 300 pF;
the limiter's own ringing traced to its loop (measured at its base, Table Q3) and its fix by a capacitor across the
base resistor; a new paragraph on a sustained overload into 1 nF, where the full network settles at a large output
offset; an updated verdict; Section 7's items 10 and 13, Section 2.1's sentence and Section 8's rows.  Table 22 and
Table Q3 are written from ../sim/results/foldback_sim.json and foldback_loop.json.  Written with the placeholder
Table Q3; renumber_for_foldback_fixes.py numbers it.

Usage: python add_foldback_fixes.py <note.md> <sim/results folder>
"""
import json
import re
import sys
from pathlib import Path

P1_OLD = (" Figure 29 shows the network on both halves of design A's output stage, with the values simulated below and the "
          "resistor $R_Z$ that the simulations add against ringing.")
P1_NEW = (" Figure 29 shows the network on both halves of design A's output stage with the values simulated below, including "
          "the three parts that the simulations add: a resistor $R_Z$ against the fold's own ringing, a diode in each fold "
          "transistor's collector, and a capacitor across each current limiter's base resistor.")
CAP29_START = "*Figure 29. The delayed fold-back limit on design A's output stage, as simulated with $R_Z$ = 10 Ω"
CAP29_NEW = ("*Figure 29. The delayed fold-back limit on design A's output stage, as simulated in its full form "
             "(`scripts/make_schematics.py`; netlist `netlists/designA_vfa_foldback.cir`). Each half gains a sense resistor "
             "RF in series with its emitter resistor RO, a fold transistor QF whose collector takes current from the node "
             "that drives its half (bp or bn) through a diode QD, and QF's base network: RFA from the output transistor's "
             "emitter, RFC from the rail, RFB to outi, and CF with RZ in series to outi. The diodes are drawn as simulated, as "
             "diode-connected 2N3904, because the model library holds no small-signal diode; any small-signal diode serves in "
             "a build. The current limiters QL1 and QL2 sense RO alone, from the node between RO and RF, and CLD1 and CLD2 "
             "across their base resistors RL1 and RL2 steady the limiters' own loop. The rest of the stage is as in Figure 2, "
             "with RB1 = 3016 Ω, re-trimmed for 50 mA of idle current.*")
JOB_OLD = ("Table 22 lists the results behind 47 Ω and behind the 10 Ω of Section 2.1, first for the network as first "
           "simulated, without $R_Z$, and then with $R_Z$ = 10 Ω, and Figure 31 shows the currents in the faults.")
JOB_NEW = ("Table 22 lists the results behind 47 Ω and behind the 10 Ω of Section 2.1, for the network as first simulated, "
           "without the three added parts, and for the full network of Figure 29, and Figure 31 shows the currents in the "
           "faults.")
TAB22_START = "*Table 22. The delayed fold-back limit simulated on design A"
FIG31_OLD = ("each for design A without the fold, with the fold as first simulated, and with the fold and $R_Z$ = 10 Ω in "
             "series with each CF.")
FIG31_NEW = "each for design A without the fold, with the fold as first simulated, and with the full network of Figure 29."
DIODE_OLD = ("A diode in series with each fold transistor's collector, conducting only towards QF, would block this current. "
             "It has not been simulated, because the model library holds no small-signal diode.")
DIODE_NEW = ("A diode in series with each fold transistor's collector, conducting only towards QF, blocks this current. "
             "Simulated as a diode-connected 2N3904, since the model library holds no small-signal diode, it restores the "
             "falling edge to 2246 V/µs with 0.8 % overshoot, and it leaves the distortion at 0.678 % and the faults' settled "
             "values as they were.")
TRANS_OLD = "In the transient runs, 4.7 Ω and 10 Ω both remove every ringing."
TRANS_NEW = "In the transient runs, 4.7 Ω and 10 Ω both remove the fold's ringing."
TRANS_END = "With 22 Ω, 6.7 % of the instantaneous current would reach QF's base, and its cost in specified operation has not been simulated."
TRANS_ADD = (" In the full network, with the diodes and the limiters' capacitors as well, the fold loop keeps 70–112° of margin "
             "in the shorts and 54–61° in the held state.")
LIM_START = "*The limiter's own ringing.*"
BAL_START = "On balance, the delayed fold-back works as an analog backstop beside the supervisor once its loop carries the zero."
BAL_END = "because it cannot hold a short below the DC line with a warm case."

LIMITER = r"""*The limiter's own ringing.* What the runs with $R_Z$ still show in their first few tenths of a microsecond is the current limiter, not the fold (Figure 31). As QL1 takes over at the onset of a fault, it rings at 17–26 MHz with a swing that halves in every cycle, for 0.12–0.22 µs. That damping comes from QF1's base-collector junction, the same junction that spoils the falling edge into 300 pF: CF1 holds QF1's base, and the junction clamps the node bp whenever it dips below outi. With the collector diodes the clamp is gone, and the limiter keeps swinging, between 0.43 A and 0.99 A at 17.5 MHz behind 47 Ω and between 0.21 A and 1.16 A at 21 MHz behind 10 Ω, until the fold takes over after about 2 µs. Design A, which has no such clamp, swings between 0.50 A and 0.95 A at about 18 MHz for the first 13 µs of a short with a 100 V command and for the first 12 µs of the step into 1 µF. Behind 10 Ω it swings between 0.21 A and 1.04 A at about 20 MHz for the first 13 µs of a short with a 50 V command, and in the short with a 100 V command it holds 0.765 A after its first 9 µs and breaks into bursts at about 23 MHz from 169 µs to 183 µs and again from 291 µs. This answers the question of Section 7's item 13.

Measured like the fold loop, at QL1's base with its emitter node as the reference, the limiter's own loop has 21–60 dB of gain at low frequency and crosses over at 18–26 MHz, with 3° and −1° of phase margin behind 47 Ω for commands of 50 V and 100 V, and −10° and −13° behind 10 Ω (Table Q3). The sense resistors change little. The loop's gain is flat to about 2 MHz and then falls through two poles near 2–5 MHz. One of them is QL1's input capacitance with its base resistor. At about 40 mA the diffusion capacitance is $C_\pi = g_m\tau_F$ = 1.55 S × 0.35 ns = 0.54 nF, and $r_\pi \parallel R_L$ = 176 Ω ∥ 100 Ω = 64 Ω, which puts a pole at 1/(2π × 64 Ω × 0.54 nF) = 4.6 MHz. A capacitor $C_L$ across $R_L$ cancels it, because the divider of $R_L$ and $r_\pi$ becomes independent of frequency when $R_L C_L = r_\pi C_\pi = \beta\tau_F$, which takes about 1 nF. The margins peak lower, near 220 pF, at 38–43° behind 47 Ω, 32–37° behind 10 Ω and 40–44° with the sense resistors. With 470 pF and 1 nF they reach only 26–42°, because the fuller cancellation lifts the crossover into the output stage's own lag. A Miller capacitor from each limiter transistor's collector to its base helps less: 22 pF gives 23–41° for design A and only 10–23° with the sense resistors.

In the transient runs, the 220 pF capacitors remove the limiter's ringing. In design A, the onset ringing of the shorts and of the step into 1 µF dies within 0.07–0.09 µs, the peaks fall from 1.00–1.03 A to 0.89–0.90 A, and behind 10 Ω the bursts disappear. In the full network the onset ringing dies within 0.06–0.10 µs. Specified operation does not change: design A's loop margins, bandwidths, ±100 V steps and 2 MHz distortion are the same to the reading. In the 2 MHz overload into 1 nF the limiter now holds 0.80 A peak instead of 0.89 A, which gives 69.5 V at 6.5 % distortion instead of 66.7 V at 6.7 %. Figure 29 includes CLD1 and CLD2, but design A's own drawing (Figure 2) and netlist do not carry them yet.
"""

OVERLOAD = r"""
*An overload that the full network turns into an offset.* The full network also changes an overload outside the specification. At full power at 2 MHz into 1 nF, design A limits at 0.89 A peak and gives 66.7 V around a mean of +3.2 V (Section 5.4). The full network's output instead settles at a mean of +75.3 V and swings only between 33.3 V and 108.3 V, with 20 % distortion. The PNP output transistor then dissipates 22.9 W at about 195 V, 2.5 times its DC line there, while the NPN dissipates 5.3 W. The fold line itself makes such an offset grow: an offset raises one transistor's collector-emitter voltage, the fold line lowers that transistor's averaged current, and the overloaded main loop, whose input stage is saturated, cannot pull the mean back. The network as first simulated, and the one with $R_Z$ alone, had not settled 45 µs into the same run, because the NPN's dissipation still changed from 80 W to 43 W and from 22 W to 1 W across the stored periods, so their final state is not known. A fold that sets both halves from one averaged signal, a flatter fold line, or the supervisor of Section 5.19 behind the fold could answer this; none of them has been simulated.
"""

BALANCE = r"""On balance, the delayed fold-back in its full form works as an analog backstop beside the supervisor, but not as a complete protection. With $R_Z$ = 10 Ω, a diode in each fold transistor's collector and 220 pF across each limiter's base resistor, it holds a short behind 47 Ω at 19–25 W and one behind 10 Ω at 22–26 W, where design A reaches 62.6 W and 85.1 W, and it pulls a full-scale step into 1 µF down to 0.12–0.23 A within about a microsecond. It does so without ringing and without a measurable cost in specified operation, apart from the rise in distortion at 2 MHz into 300 pF from 0.48 % to 0.68 % that comes with its sense resistors. In a sustained overload at 2 MHz, however, it turns the output into a large offset with one transistor at 2.5 times its DC line, so it needs a symmetric fold or the supervisor behind it, and its threshold must stay within its 8 % window over temperature. It does not replace the supervisor or the thermostat, because it cannot hold a short below the DC line with a warm case. The 220 pF capacitors across the limiters' base resistors are worth having in design A whether or not the fold is built."""

ITEM10_OLD = ("In simulation, design A's limiter holds a DC short")  # anchor check only (Section 2.1 handled below)
ITEM10_FOLD_OLD = ("A delayed fold-back limit, a passive network around a second small limiter transistor per side, adds an "
                   "analog backstop (Section 5.13). Simulated with a 1.5 Ω sense resistor in series with each emitter "
                   "resistor and 10 Ω in series with its capacitor, without which its own loop rings at 1–2 MHz, it holds a "
                   "short at 19–26 W and pulls a full-scale step into 1 µF down to 0.12–0.23 A within about a microsecond. "
                   "Open are a diode in each fold transistor's collector against the 4.5 % overshoot of the falling edge "
                   "into 300 pF, which has not been simulated, the threshold's 8 % window over temperature, and the "
                   "distortion that the sense resistors raise from 0.48 % to 0.68 %.")
ITEM10_FOLD_NEW = ("A delayed fold-back limit, a passive network around a second small limiter transistor per side, adds an "
                   "analog backstop (Section 5.13). In its full form, with a 1.5 Ω sense resistor in series with each "
                   "emitter resistor, 10 Ω in series with its capacitor (without which its own loop rings at 1–2 MHz), a "
                   "diode in each fold transistor's collector and 220 pF across each limiter's base resistor, it holds a "
                   "short at 19–26 W and pulls a full-scale step into 1 µF down to 0.12–0.23 A within about a microsecond, "
                   "without ringing. Open are its behaviour in sustained overloads, where a full-power 2 MHz run into 1 nF "
                   "settled at a +75 V output offset with the PNP output transistor at 2.5 times its DC line, the "
                   "threshold's 8 % window over temperature, and the distortion that the sense resistors raise from 0.48 % "
                   "to 0.68 %.")
ITEM13_OLD = ("Measured at QL1's base")  # placeholder, not used
ITEM13_A = ("A capacitor across each limiter transistor's base-emitter junction, forming a low-pass filter with $R_L$, would "
            "slow the limiter; it has not been simulated. The capacitor's value must still let the limiter act within an edge "
            "(Section 5.11) and leave the shutdown of Section 5.13 its millisecond.")
ITEM13_A_NEW = ("Measured at QL1's base, its loop has −13° to 3° of phase margin in sustained limiting. A capacitor of 220 pF "
                "across each limiter transistor's base resistor $R_L$, which cancels the pole of the transistor's input "
                "capacitance, raises the margin to 32–44° and removes the ringing in the simulations without changing "
                "specified operation (Section 5.13). It is part of the fold-back network of Figure 29 but not yet of design "
                "A's drawing and netlist.")
ITEM13_B = ("On the ±100 V step into 300 pF it matters only above about 10–15 nH (Section 5.14), and the same filter would "
            "suppress it.")
ITEM13_B_NEW = ("On the ±100 V step into 300 pF it matters only above about 10–15 nH (Section 5.14); the 220 pF capacitor does "
                "not filter it.")
S21_OLD = "and behind 10 Ω it breaks into bursts at about 23 MHz in a sustained short."
S21_NEW = ("and behind 10 Ω it breaks into bursts at about 23 MHz in a sustained short, which 220 pF across each limiter's "
           "base resistor removes.")
ROW_SIM_OLD = ("10 Ω, as first simulated, with the sense resistors alone, and with $R_Z$ = 4.7 Ω and 10 Ω in series with CF: "
               "operating points, loop gain, closed-loop response, steps and full-power sines, shorts with commands of 10, 50 "
               "and 100 V and a full-scale step into 1 µF,")
ROW_SIM_NEW = ("10 Ω, as first simulated, with the sense resistors alone, with $R_Z$ = 4.7 Ω and 10 Ω in series with CF, with "
               "the collector diodes, and in its full form with 220 pF across each limiter's base resistor, which also runs on "
               "design A alone: operating points, loop gain, closed-loop response, steps and full-power sines (into 1 nF as "
               "well for design A, design A with the capacitors and the full network), shorts with commands of 10, 50 and "
               "100 V and a full-scale step into 1 µF,")
ROW_LOOP_OLD = ("in shorts and with the load held at −90 V, against $R_Z$ (Table 23, Figure 32); results in "
                "`sim/results/foldback_loop.json` |")
ROW_LOOP_NEW = ("in shorts and with the load held at −90 V, against $R_Z$ and with the full network (Table 23, Figure 32), and "
                "of the loop that the current limiter closes, at its base, with Miller capacitors or capacitors across its base "
                "resistor (Table Q3); results in `sim/results/foldback_loop.json` |")


def table_q1(sim, lowrs):
    keys = ("A", "A_fold", "A_foldzdl", "A10", "A10_fold", "A10_foldzdl")
    head = ("| | Design A, 47 Ω | With the fold as first simulated, 47 Ω | With the full network, 47 Ω | Design A, 10 Ω | "
            "With the fold as first simulated, 10 Ω | With the full network, 10 Ω |\n|---|---|---|---|---|---|---|\n")

    def spec(k):
        if k == "A10":
            c = lowrs
            f3 = f"{c['ac']['0pF']['f3_Hz'] / 1e6:.2f} MHz / not run"
        else:
            c = sim[k]
            f3 = f"{c['f3_interp_Hz']['0pF'] / 1e6:.2f} / {c['f3_interp_Hz']['300pF'] / 1e6:.2f} MHz"
        pm = " / ".join(f"{c['loop'][x]['pm_deg']:.1f}°" for x in ("0pF", "300pF", "1000pF", "10000pF"))
        st, s = c["step"]["300pF"], c["sine2M"]["300pF"]
        return dict(pm=pm, f3=f3,
                    slew=f"{st['rise']['slew_V_per_us']:.0f} / {st['fall']['slew_V_per_us']:.0f} V/µs",
                    os=f"{st['rise']['overshoot_pct']:.1f} % / {st['fall']['overshoot_pct']:.1f} %",
                    sine=f"{s['amp_out_V']:.1f} V, {s['thd_pct']:.2f} %",
                    diss=f"{s['p_out_npn_W']:.1f} / {s['p_out_pnp_W']:.1f} W")

    def short(k, v):
        r = sim[k]["short"][v]
        s = r["plateau_60_160us"] if (k == "A10" and v == "100V") else r["settled"]
        return f"{s['i'] * 1e3:.0f} mA, {s['vce']:.1f} V, {s['p']:.1f} W, {s['dc_ratio']:.2f} × DC"

    def step(k):
        b = sim[k]["bigstep_1uF"]
        w = b["windows"]["2-40 us"]
        return dict(hi=f"{b['t_above_0p5A_us']:.1f} µs" if b["t_above_0p5A_us"] < 10 else f"{b['t_above_0p5A_us']:.0f} µs",
                    avg=f"{w['i'] * 1e3:.0f} mA at {w['vce']:.0f} V, {w['dc_ratio']:.1f} × DC",
                    t99=f"{b['t_to_99V_ms']:.2f} ms", e=f"{b['energy_mJ']:.1f} mJ")
    sp = {k: spec(k) for k in keys}
    stp = {k: step(k) for k in keys}
    rows = [("Phase margin, 0 pF / 300 pF / 1 nF / 10 nF", [sp[k]["pm"] for k in keys]),
            ("−3 dB frequency, 0 pF / 300 pF", [sp[k]["f3"] for k in keys]),
            ("±100 V step into 300 pF: slew rate, rise / fall", [sp[k]["slew"] for k in keys]),
            ("The same: overshoot, rise / fall", [sp[k]["os"] for k in keys]),
            ("Full power at 2 MHz into 300 pF: amplitude, THD", [sp[k]["sine"] for k in keys]),
            ("The same: dissipation of the NPN / PNP output transistor", [sp[k]["diss"] for k in keys])]
    ov = sim["A"]["sine2M"]["1000pF"], sim["A_foldzdl"]["sine2M"]["1000pF"]
    rows.append(("Full power at 2 MHz into 1 nF (an overload): amplitude, THD, mean of the output",
                 [f"{ov[0]['amp_out_V']:.1f} V, {ov[0]['thd_pct']:.1f} %, +3.2 V", "not settled after 45 µs",
                  f"{ov[1]['amp_out_V']:.1f} V, {ov[1]['thd_pct']:.0f} %, +75.3 V", "not run", "not run", "not run"]))
    notes = {("A_fold", "100V"): "; first rings for 217 µs", ("A10_fold", "50V"): "; first rings for 67 µs",
             ("A10_fold", "100V"): "; average of a ringing current", ("A10", "100V"): "; bursts from 169 µs"}
    for v, lab in (("10V", "Short, 10 V command: current, $V_{CE}$, dissipation, ratio to the DC line"),
                   ("50V", "Short, 50 V command"), ("100V", "Short, 100 V command")):
        rows.append((lab, [short(k, v) + notes.get((k, v), "") for k in keys]))
    rows += [("Step into 1 µF: time above 0.5 A", [stp[k]["hi"] for k in keys]),
             ("The same: average over 2–40 µs after the step", [stp[k]["avg"] for k in keys]),
             ("The same: load at 99 V after", [stp[k]["t99"] for k in keys]),
             ("The same: energy in the NPN output transistor", [stp[k]["e"] for k in keys]),
             ("Ringing", ["limiter at about 18 MHz for the first 13 µs of the 100 V short and of the step",
                          "1.25 MHz in the 100 V short, 1.6 MHz through the step",
                          "limiter's onset ringing for 0.1 µs",
                          "limiter at 20–23 MHz for the first 9–13 µs of the 50 V and 100 V shorts and of the step, "
                          "and in bursts in the 100 V short", "0.93 MHz in the 50 V short, 2.0 MHz throughout the 100 V "
                          "short, 1.8 MHz through the step", "limiter's onset ringing for 0.07 µs"])]
    body = "".join(f"| {lab} | " + " | ".join(cells) + " |\n" for lab, cells in rows)
    cap = ("*Table 22. The delayed fold-back limit simulated on design A behind 47 Ω and behind 10 Ω (CC1 = CC2 = 5.6 pF), "
           "as first simulated and in its full form, with $R_Z$ = 10 Ω in series with each CF, a diode in each fold "
           "transistor's collector and 220 pF across each current limiter's base resistor (Figure 29; "
           "`scripts/foldback_sim.py`; design A with 10 Ω in specified operation from `scripts/low_rs_sim.py`, as in "
           "Table 3). The −3 dB frequencies are interpolated between sweep points. The shorts' figures are time averages "
           "over the last 20 µs of 300 µs, for design A behind 10 Ω with a 100 V command over 60–160 µs, before its "
           "bursts. \"× DC\" is the ratio of the averaged current to the MJE15034's DC line at the averaged "
           "collector-emitter voltage (data sheet, Fig. 2, case at 25 °C).*\n\n")
    return cap + head + body


def table_q3(loop):
    s = loop["summary"]
    rows = (("none", ""), ("Miller capacitor, 4.7 pF", "_cml4.7"), ("Miller capacitor, 10 pF", "_cml10"),
            ("Miller capacitor, 22 pF", "_cml22"), ("220 pF across $R_L$", "_clead220"),
            ("470 pF across $R_L$", "_clead470"), ("1 nF across $R_L$", "_clead1000"))
    cols = (("47", "short50V"), ("47", "short100V"), ("10", "short50V"), ("10", "short100V"))
    head = ("| Compensation | 47 Ω, 50 V | 47 Ω, 100 V | 10 Ω, 50 V | 10 Ω, 100 V |\n|---|---|---|---|---|\n")
    body = ""
    for lab, suf in rows:
        cells = []
        for d, pnt in cols:
            a = s[f"LA{d}_{pnt}{suf}"]["pm_deg"]
            b = s[f"LA{d}rf_{pnt}{suf}"]["pm_deg"]
            cells.append(f"{int(round(a))}° / {int(round(b))}°".replace("-", "−"))
        body += f"| {lab} | " + " | ".join(cells) + " |\n"
    cap = ("*Table Q3. The loop that the current limiter QL1 closes while it limits, measured at its base by double "
           "injection (Eq. (37)) with its emitter node as the reference, in shorts with commands of 50 V and 100 V "
           "(`scripts/foldback_loop.py`): the phase margin of design A and, after the slash, of design A with the fold's "
           "sense resistors, against the compensation, a Miller capacitor from each limiter transistor's collector to its "
           "base or a capacitor across its base resistor $R_L$. The crossover lies at 14–47 MHz. A negative margin means "
           "that the loop is unstable in that state.*\n\n")
    return cap + head + body


def main(note, results):
    p = Path(note)
    t = p.read_text(encoding="utf-8")
    assert "\r\n" not in t and "Table Q3" not in t
    res = Path(results)
    sim = json.loads((res / "foldback_sim.json").read_text(encoding="utf-8"))
    loop = json.loads((res / "foldback_loop.json").read_text(encoding="utf-8"))
    lowrs = json.loads((res / "low_rs_sim.json").read_text(encoding="utf-8"))["rs10_cc"]
    for a in (P1_OLD, CAP29_START, JOB_OLD, TAB22_START, FIG31_OLD, DIODE_OLD, TRANS_OLD, TRANS_END, LIM_START,
              BAL_START, BAL_END, ITEM10_FOLD_OLD, ITEM13_A, ITEM13_B, S21_OLD, ROW_SIM_OLD, ROW_LOOP_OLD):
        assert t.count(a) == 1, (a[:60], t.count(a))
    t = t.replace(P1_OLD, P1_NEW)
    i = t.index(CAP29_START)
    j = t.index("\n", i)
    t = t[:i] + CAP29_NEW + t[j:]
    t = t.replace(JOB_OLD, JOB_NEW)
    # Table 22: from its caption to the blank line after its last row
    i = t.index(TAB22_START)
    j = t.index("\n\n", t.index("\n|", i) + 1)
    t = t[:i] + table_q1(sim, lowrs).rstrip("\n") + t[j:]
    t = t.replace(FIG31_OLD, FIG31_NEW)
    t = t.replace(DIODE_OLD, DIODE_NEW)
    t = t.replace(TRANS_OLD, TRANS_NEW)
    t = t.replace(TRANS_END, TRANS_END + TRANS_ADD)
    # the limiter paragraph up to the verdict: replaced by the new limiter part, Table Q3 and the overload paragraph
    i = t.index(LIM_START)
    j = t.index(BAL_START)
    new = LIMITER.rstrip("\n").split("\n\n")
    block = new[0] + "\n\n" + new[1] + "\n\n" + table_q3(loop) + "\n" + new[2] + "\n" + OVERLOAD + "\n"
    t = t[:i] + block + t[j:]
    i = t.index(BAL_START)
    j = t.index(BAL_END, i) + len(BAL_END)
    t = t[:i] + BALANCE + t[j:]
    t = t.replace(ITEM10_FOLD_OLD, ITEM10_FOLD_NEW)
    t = t.replace(ITEM13_A, ITEM13_A_NEW)
    t = t.replace(ITEM13_B, ITEM13_B_NEW)
    t = t.replace(S21_OLD, S21_NEW)
    t = t.replace(ROW_SIM_OLD, ROW_SIM_NEW)
    t = t.replace(ROW_LOOP_OLD, ROW_LOOP_NEW)
    assert "\n\n\n" not in t[t.index("**A delayed fold-back limit.**"):t.index("### 5.14")]
    p.write_text(t, encoding="utf-8", newline="\n")
    print("done; Table Q3 x", t.count("Table Q3"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
