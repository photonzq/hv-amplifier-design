"""One-off edit of the note: Section 5.13's part on the delayed fold-back limit gains the network as simulated
(Figure Q1, the schematic), the simulated specified operation, shorts and steps into 1 uF (Table Q1, Figure Q2), the
ringing of the fold loop and of the current limiter, the fold loop's gain at the fold transistor's base against a
resistor RZ in series with CF (Table Q2, Figure Q3), and an updated verdict; Figure 29 moves to follow the part's
estimates.  Pointers in Section 5.13's introduction, Section 2.1, Section 7 (items 10 and 13) and Section 8, and
three entries in the appendix of ngspice pitfalls.  Tables Q1 and Q2 are written from the stored results.  Written
with placeholder numbers (Figures Q1-Q3, Tables Q1-Q2); renumber_for_foldback_sim.py numbers them.

Usage: python add_foldback_sim_part.py <note.md> <sim/results folder>
"""
import json
import sys
from pathlib import Path

P1_END = "while QL1 keeps capping the instantaneous current at 0.9–1.2 A (`scripts/foldback_numbers.py`)."
P1_ADD = (" Figure Q1 shows the network on both halves of design A's output stage, with the values simulated below and "
          "the resistor $R_Z$ that the simulations add against ringing.")
SCHEMATIC = r"""

![Figure Q1](figures/schematic_foldback.png)

*Figure Q1. The delayed fold-back limit on design A's output stage, as simulated with $R_Z$ = 10 Ω (`scripts/make_schematics.py`; netlist `netlists/designA_vfa_foldback.cir`). Each half gains a sense resistor RF in series with its emitter resistor RO, a fold transistor QF whose collector takes current from the node that drives its half (bp or bn), as the limiter QL does, and QF's base network: RFA from the output transistor's emitter, RFC from the rail, RFB to outi, and CF with RZ in series to outi. QL1 and QL2 sense RO alone, from the node between RO and RF. The rest of the stage is as in Figure 2, with RB1 = 3016 Ω, re-trimmed for 50 mA of idle current.*"""

CANNOT_END = "and in an overload the fold distorts the output instead of switching it off."
FIG29_START = "![Figure 29](figures/fig41_foldback.png)"
BALANCE_START = "On balance, the delayed fold-back is possible and worth building as an analog backstop beside the supervisor."
BALANCE_END = "because it cannot hold a short below the DC line with a warm case."
BALANCE_NEW = r"""On balance, the delayed fold-back works as an analog backstop beside the supervisor once its loop carries the zero. With $R_Z$ = 10 Ω it holds a short behind 47 Ω at 19–25 W and one behind 10 Ω at 22–26 W, where design A reaches 62.6 W and 85.1 W, and it pulls a full-scale step into 1 µF down to 0.12–0.23 A within about a microsecond. It does so without ringing and without a measurable cost in specified operation, apart from the rise in distortion at 2 MHz into 300 pF from 0.48 % to 0.68 % that comes with its sense resistors. It still needs a diode in each fold transistor's collector against the 4.5 % overshoot of the falling edge into 300 pF, and a threshold kept within its 8 % window over temperature. It does not replace the supervisor or the thermostat, because it cannot hold a short below the DC line with a warm case."""

SIM_PART_1 = r"""

**The fold-back simulated.** The estimates above leave three questions that only a simulation can answer: what the network costs in specified operation, whether the fold acts on the faults as the averages predict, and whether the loop that QF closes while it limits is stable. The network was therefore added to design A's netlist and simulated next to design A (`scripts/foldback_sim.py`). Each half gains $R_F$ = 1.5 Ω in series with its 1 Ω emitter resistor, so that the sense resistance is $R_O + R_F$ = 2.5 Ω, and the network takes $R_a$ = 330 Ω (RFA), $R_b$ = 4.3 kΩ (RFB), $R_c$ = 130 kΩ (RFC) and $C_f$ = 33 nF (CF). QF1 and QF2 are a 2N3904 and a 2N3906, the types of QL1 and QL2. These values give $G$ = 1/330 Ω + 1/4.3 kΩ + 1/130 kΩ = 3.271 mS, $k_I$ = 2.5 Ω/(330 Ω × 3.271 mS) = 2.32 V/A, $k_V$ = 1/(130 kΩ × 3.271 mS) = 2.35 mV/V and $\tau_f$ = 33 nF/3.271 mS = 10.1 µs. For $V_{BE}$ = 0.65 V the fold line is then $\bar I_f$ = 0.65 V/(2.32 V/A) − [(2.35 mV/V)/(2.32 V/A)] $\bar V_{CE}$ = 0.281 A − 1.02 mA/V × $\bar V_{CE}$, close to the line of Figure 29.

Each part has one job. $R_F$ supplies the sense that the 1 Ω emitter resistor cannot: the line needs 2.3 V/A, and a resistor gives at most its own value in volts per ampere. $R_a$ and $R_b$ divide the sensed voltage down to $k_I$, $R_c$ adds the collector-emitter term from the rail, and $C_f$ averages both over $\tau_f$. QL1 and QL2 move to the node between $R_O$ and $R_F$, so that they still sense $R_O$ alone and the instantaneous limit stays where Section 3.1 put it. Because each side's emitter resistance rises from 1 Ω to 2.5 Ω, the bias spreader's voltage would drive less idle current, and RB1 is re-trimmed from 2742 Ω to 3016 Ω for 50 mA. A diagnostic case with the sense resistors but without the fold transistors and their networks separates what the larger emitter resistance does from what QF does. Each case runs in its own ngspice process (Appendix). Table Q1 lists the results behind 47 Ω and behind the 10 Ω of Section 2.1, first for the network as first simulated, without $R_Z$, and then with $R_Z$ = 10 Ω, and Figure Q2 shows the currents in the faults.
"""

SIM_PART_2 = r"""
*Specified operation.* With QF off, the network costs little in specified operation. The loop's phase margin for loads of 0, 300 pF, 1 nF and 10 nF is 62.5°, 54.7°, 54.7° and 57.7°, against design A's 61.0°, 55.2°, 53.1° and 55.6°. The −3 dB frequency, interpolated between sweep points, falls from 12.66 MHz to 12.55 MHz without a load and from 10.57 MHz to 10.35 MHz with 300 pF, and the sense resistors alone give 12.55 MHz and 10.40 MHz, so the larger emitter resistance accounts for the change. At full power at 2 MHz into 300 pF, the amplitude is 98.6 V against 98.3 V, the output transistors dissipate 13.1 W and 12.3 W against 14.4 W and 12.8 W, and the distortion rises from 0.48 % to 0.66 %. The sense resistors alone already give 0.64 %, so it is the larger emitter resistance at the same idle current, not QF, that raises the distortion. Another idle current for 2.5 Ω has not been tried.

The ±100 V step into 300 pF keeps its rising edge, 2164 V/µs with 0.6 % overshoot against 2195 V/µs and 0.2 %, but its falling edge slows from 2255 V/µs to 1997 V/µs and overshoots by 4.2 %, where the sense resistors alone give 2255 V/µs and 0.6 %. The cause is QF1's base-collector junction. While the output sat at −100 V, the idle current and the collector-emitter term at 220 V charged CF1 to 0.60 V, and when the falling edge starts, 1.8 µs after the rising one, CF1 still holds QF1's base 0.55 V above outi, because it discharges with $\tau_f$. On the falling edge the PNP half drives 0.58 A and the node bp dips to 0.24 V below outi. QF1's base-collector junction is then forward-biased by about 0.8 V and passes up to 56 mA from CF1 into bp, which the VAS must sink (`scripts_archive/foldback_diagnosis.py`, which saves the transistors' collector currents). A diode in series with each fold transistor's collector, conducting only towards QF, would block this current. It has not been simulated, because the model library holds no small-signal diode.

*Shorts.* Design A itself holds a short with a 50 V or 100 V command at 0.72–0.76 A, where its limiter takes the whole current that the VAS delivers, and not at the 0.9–1.2 A that it reaches dynamically at 2 MHz (Sections 3.1 and 5.4). The short therefore dissipates 61.5–62.6 W at 83–85 V, below the 69–75 W of Table 19 but still 2.35–2.39 times the DC line. With the fold, the short with a 10 V command settles at 172 mA and 111.5 V, or 19.2 W, 1.04 times the DC line, where the estimate above gave 168 mA, 112 V and 18.8 W. Larger commands settle higher: at 216 mA and 23.4 W with 50 V, and at 231 mA and 24.8 W with 100 V, or 1.23 and 1.28 times the DC line. Two effects lift the line as the overdrive deepens. Once the input stage is fully driven, QF1 must take nearly all of the current that the VAS delivers, 44 mA at its simulated base-emitter voltage of 0.753 V by the model's $I_S$ of 10 fA, against 1.3 mA at 0.661 V with the 10 V command. QF1's base current then also drops a voltage across the network. With both, the fold line reads $\bar I_f = (V_{BE} + I_B/G - k_V \bar V_{CE})/k_I$, where $I_B$ is QF1's base current. With the 10 V command, $I_B$ ≈ 1.3 mA/300 = 4 µA, so $I_B/G$ = 1 mV and $\bar I_f$ = (0.661 V + 0.001 V − 2.35 mV/V × 111.5 V)/(2.32 V/A) = 173 mA, against the simulated 172 mA. With the 100 V command, $I_B$ ≈ 44 mA/270 = 0.16 mA at the model's current gain there, so $I_B/G$ = 49 mV and $\bar I_f$ = (0.753 V + 0.049 V − 2.35 mV/V × 107.2 V)/(2.32 V/A) = 237 mA, against the simulated 231 mA. Behind 10 Ω, design A holds 675–765 mA and 76.0–85.1 W, 4.2–4.6 times the DC line, and the fold 184–221 mA and 21.6–25.5 W, 1.25–1.49 times.

*Steps into 1 µF.* In a full-scale step from −100 V to +100 V into 1 µF, design A holds about 0.76 A for 236 µs, at 11 and 6 times the DC line averaged over 2–40 µs and 40–100 µs while its transistor's voltage falls from 220 V to about 100 V, and the load reaches 99 V after 0.38 ms. With the fold, QF1 starts the step at 0.601 V, set by the idle current and by the collector-emitter term at 220 V, so it needs only 50–150 mV more. It crosses 0.65 V after 0.33 µs, and the current falls below 0.5 A after 1.4 µs instead of after the 10 µs that the estimate above assumed. The step then runs at 127 mA and 211 V averaged over 2–40 µs, 3.2 times the DC line, and at 139–226 mA as the voltage falls, and the load reaches 99 V after 0.92 ms instead of the estimated 1.2–1.3 ms. Behind 10 Ω the figures are 122 mA at 217 V, 3.3 times the DC line, and 0.87 ms. The averaged current lies above the estimate's 73–118 mA for the two reasons found in the shorts, so the step runs at up to 3.3 times the DC line rather than 1.8. That is within the sister parts' scaling to about five times the DC value at 1 ms (Table 21) but above the MJE15034's own 100 ms line, 1.8 times its DC line at 162 V. The energy in the transistor, 18.4–20.1 mJ against 17.6–22.3 mJ without the fold, is spread over three times as long. By the same timing, full-scale steps into more than a few nanofarads, which hold the limit for longer than about a microsecond, slow down in the same way. The specified step into 300 pF lasts less than 0.1 µs and passes, as its results above show.

*The fold rings.* In two kinds of fault the fold as first simulated does not settle (Figure Q2). In a short with a 100 V command, the current behind 47 Ω swings between 0.11 A and 0.28 A at 1.25 MHz for 217 µs before it settles at 231 mA, and outi swings between −0.5 V and 19 V meanwhile. Behind 10 Ω the current swings between −0.03 A and 0.38 A at 2.0 MHz for the whole 300 µs run, and with a 50 V command it rings at 0.93 MHz until 67 µs. In the step into 1 µF the current rings between about 0 A and 0.3–0.4 A at 1.6–1.8 MHz for at least 0.6 ms of the fold phase, behind either resistor. The averaged dissipation stays near the settled values, but in every cycle the peaks reach 0.3–0.4 A at 200–230 V, 7–10 times the DC line, for a few tenths of a microsecond.

*Why it rings.* While QF limits, the main loop is saturated, the VAS delivers its full current into bp and QF takes it, so the output current follows QF's base, which the network sets from the low-passed current. QF thus closes a loop of its own. Its gain $T$ was measured at QF1's base by Middlebrook's double injection (Eq. (37)), in the operating point of each fault (`scripts/foldback_loop.py`). QF1's base-emitter port and the network's shunt elements return to outi, which moves with the loop, so the injected current returns to outi and the voltages are taken from outi. Referred to ground, the injection reads the swing of outi instead and gives $|T|$ near 1 at all frequencies. Table Q2 and Figure Q3 give the results. With a 10 V command, where the main loop still acts, the fold loop has 11 dB of gain at 100 Hz and 106° of phase margin behind 47 Ω. As the overdrive deepens, its gain rises to 34 dB with 50 V and 55 dB with 100 V, and its margin falls to 65° and 45°. With the load held at −90 V by a source and a 100 V command, which is the state of the step while the fold holds it, the margin is negative: −14° behind 47 Ω and −13° behind 10 Ω, with the phase passing −180° at 0.31–0.41 MHz, below the crossover at 0.49–0.58 MHz. That is why the step rings throughout. The 100 V short, whose operating point has 45–47° of margin, rings in a large-signal limit cycle instead, in which the current swings to zero in every cycle.
"""

SIM_PART_3 = r"""
*A zero in the network stops the ringing.* A resistor $R_Z$ in series with each CF changes the network's transfer from the sensed voltage to QF's base into $H(s) = (R_{th}/R_a)\,(1 + s R_Z C_f)/[1 + s\,(R_{th} + R_Z)\,C_f]$, where $R_{th} = 1/G$ = 306 Ω is the network's Thevenin resistance. Without $R_Z$, the capacitor's impedance keeps falling with frequency, so far above its corner the network attenuates at 20 dB per decade and adds almost 90° of lag at the fold loop's crossover. With $R_Z$, the capacitor's branch cannot fall below $R_Z$. Above the zero at $f_z = 1/(2\pi R_Z C_f)$ the attenuation stops at $\alpha = R_Z/(R_{th} + R_Z)$ of the DC gain and the network's lag returns towards zero, which is phase lead where the loop crosses over. With 4.7 Ω ($f_z$ = 1.03 MHz, α = 1.5 %), the margin of the 100 V short rises to 85–89° and that of the held load to 11–17°. With 10 Ω ($f_z$ = 482 kHz, α = 3.2 %) they rise to 113–118° and 32–37°, and with 22 Ω to 75–77° and 49–50°, where the larger α raises the loop's gain above $f_z$ and the 100 V shorts cross over at 7.7–10.3 MHz, against 0.7–0.8 MHz without $R_Z$ and 1.7–2.1 MHz with 10 Ω.

In the transient runs, 4.7 Ω and 10 Ω both remove every ringing. All shorts settle within 7 µs, and the step into 1 µF runs smoothly at 0.12–0.23 A over 2–600 µs, behind either resistor (Figure Q2). The settled currents and the step's averages stay those of the fold without $R_Z$ (Table Q1). Specified operation does not change measurably: the margins and bandwidths are the same, the distortion at 2 MHz into 300 pF is 0.667 % with 4.7 Ω and 0.676 % with 10 Ω against 0.662 %, and the falling edge into 300 pF overshoots by 4.3 % and 4.5 %. The price is the fraction of the instantaneous current that now reaches QF's base. At 2 MHz the network passes $\sqrt{1 + (f/f_z)^2}/\sqrt{1 + (f/f_p)^2}$ of its DC gain, where $f_p = 1/[2\pi(R_{th} + R_Z)C_f]$ is 15.5 kHz with 4.7 Ω and 15.3 kHz with 10 Ω. That is 1.7 % with 4.7 Ω and 3.3 % with 10 Ω, against 0.8 % without $R_Z$. The 0.66 A pulse of the specified step adds $\alpha k_I$ × 0.66 A = 23 mV with 4.7 Ω or 48 mV with 10 Ω to QF1's base for its 0.1 µs, which leaves QF1, starting from 0.601 V, at no more than about 0.66 V. Figure Q1 and the netlist carry 10 Ω, the larger of the two values run in full, for its margin in the held state. With 22 Ω, 6.7 % of the instantaneous current would reach QF's base, and its cost in specified operation has not been simulated.

*The limiter's own ringing.* The same runs answer the question of Section 7's item 13 for design A's current limiter: it rings while it limits hard. Behind 47 Ω it swings between 0.50 A and 0.95 A at about 18 MHz for the first 13 µs of a short with a 100 V command, and for the first 12 µs of the step into 1 µF, before it holds 0.76 A steadily (Figure Q2). Behind 10 Ω it swings between 0.21 A and 1.04 A at about 20 MHz for the first 13 µs of a short with a 50 V command. In the short with a 100 V command it swings between −0.03 A and 1.23 A for the first 9 µs, holds 0.765 A, and breaks into bursts at about 23 MHz again from 169 µs to 183 µs and from 291 µs. With the sense resistors in place, the limiter's ringing at the start of a fault dies within about 0.3 µs, before the fold takes over; why the sense resistors damp it has not been traced.
"""

S513_INTRO_OLD = ("The analysis rests on closed-form estimates and on data-sheet curves read by eye "
                  "(`scripts/short_circuit_numbers.py`), not on simulations.")
S513_INTRO_NEW = ("The analysis rests on closed-form estimates and on data-sheet curves read by eye "
                  "(`scripts/short_circuit_numbers.py`); only the delayed fold-back limit at the end of the section is "
                  "simulated.")
S21_OLD = "A delayed fold-back limit (Section 5.13) would hold a short behind either resistor at about 19 W."
S21_NEW = ("In simulation, design A's limiter holds a DC short at 0.68–0.77 A rather than 0.9–1.2 A, which lowers these "
           "figures to 76–85 W behind 10 Ω and 61.5–62.6 W behind 47 Ω, and behind 10 Ω it breaks into bursts at about "
           "23 MHz in a sustained short. A delayed fold-back limit holds the short at 22–26 W behind 10 Ω and at "
           "19–25 W behind 47 Ω (Section 5.13).")
ITEM10_OLD = ("A delayed fold-back limit, a passive network around a second small limiter transistor per side, would add "
              "an analog backstop that holds a short at about 19 W and limits full-scale steps into large capacitors to "
              "about 10 µs at high voltage (Section 5.13). It needs a sense resistor of about 2.3 Ω, a threshold kept "
              "within 8 % over temperature and a check of its loop's stability, and it has not been simulated.")
ITEM10_NEW = ("A delayed fold-back limit, a passive network around a second small limiter transistor per side, adds an "
              "analog backstop (Section 5.13). Simulated with a 1.5 Ω sense resistor in series with each emitter "
              "resistor and 10 Ω in series with its capacitor, without which its own loop rings at 1–2 MHz, it holds a "
              "short at 19–26 W and pulls a full-scale step into 1 µF down to 0.12–0.23 A within about a microsecond. "
              "Open are a diode in each fold transistor's collector against the 4.5 % overshoot of the falling edge "
              "into 300 pF, which has not been simulated, the threshold's 8 % window over temperature, and the "
              "distortion that the sense resistors raise from 0.48 % to 0.68 %.")
ITEM13_OLD = ("Sustained limiting into a short, which is the state of Section 5.13 for commands above 33 V, has not been "
              "simulated, and neither has limiting with the MOSFET pair beyond the tests of Table 52. A transient run "
              "into a short and into 0.1–1 µF, and the same test on the bench with the output shorted through a few "
              "ohms, would show whether the limiter oscillates while it acts. If it does, a capacitor across each "
              "limiter transistor's base-emitter junction, forming a low-pass filter with $R_L$, would slow it.")
ITEM13_NEW = ("Transient runs into a short and into 1 µF show that the limiter does oscillate while it limits hard "
              "(Section 5.13): behind 47 Ω at about 18 MHz for the first 13 µs of a short with a 100 V command and of a "
              "full-scale step into 1 µF, and behind 10 Ω at 20–23 MHz for the first 9–13 µs and in later bursts. "
              "Limiting with the MOSFET pair has not been run beyond the tests of Table 52, and the bench test with the "
              "output shorted through a few ohms remains to be done. A capacitor across each limiter transistor's "
              "base-emitter junction, forming a low-pass filter with $R_L$, would slow the limiter; it has not been "
              "simulated.")
ROW_ANCHOR = "| `scripts/foldback_numbers.py` |"
ROWS = ("| `scripts/foldback_sim.py` | Section 5.13: the delayed fold-back limit simulated on design A behind 47 Ω and "
        "10 Ω, as first simulated, with the sense resistors alone, and with $R_Z$ = 4.7 Ω and 10 Ω in series with CF: "
        "operating points, loop gain, closed-loop response, steps and full-power sines, shorts with commands of 10, "
        "50 and 100 V and a full-scale step into 1 µF, each case in its own ngspice process (Table Q1, Figure Q2); "
        "results in `sim/results/foldback_sim.json` and `sim/results/foldback_sim_curves.json` |\n"
        "| `scripts/foldback_loop.py` | Section 5.13: the gain of the loop that the fold transistor closes while it "
        "limits, by double injection at its base, in shorts and with the load held at −90 V, against $R_Z$ "
        "(Table Q2, Figure Q3); results in `sim/results/foldback_loop.json` |\n"
        "| `scripts/make_foldback_figures.py` | Figures Q2 and Q3, from the results of the two scripts above |\n")
SCH_OLD = "the schematics of Figures 2–5, 13, 15, 17, 19, 20 and 51,"
SCH_NEW = "the schematics of Figures 2–5, 13, 15, 17, 19, 20, Q1 and 51,"
NET_OLD = "and designs A and C2 with the MOSFET output pair of Section 6.2"
NET_NEW = ("design A with the delayed fold-back limit of Section 5.13 (`designA_vfa_foldback.cir`), "
           "and designs A and C2 with the MOSFET output pair of Section 6.2")
APP_RUN_ANCHOR = "- *Quantities inside devices.*"
APP_RUN = ("- *Options that outlive their deck.* In one shared-library session, `.options interp` from a sine deck "
           "stays in force for every later deck, and a later deck whose internal step is longer than its output step "
           "then comes out with corrupted interpolated samples: a short-circuit run of design A peaked at 18 A and "
           "1052 V instead of 1.0 A and 52 V. The command `unset interp` does not clear it. Runs whose internal and "
           "output steps are equal, such as the steps, are not affected, and a sine run that follows another gives "
           "identical numbers (`scripts_archive/interp_persistence_check.py`, "
           "`scripts_archive/interp_order_check.py`). `scripts/foldback_sim.py` therefore runs each case in a process "
           "of its own, with the sine runs last.\n")
APP_CONV_ANCHOR = "- *No latch-up state.*"
APP_CONV = ("- *Long fault runs.* The fold-back's fault runs last up to 1.2 ms with a largest step of 5–10 ns. They model "
            "the short as 1 mΩ after $R_S$ and use Gear integration (`.options method=gear`). The first attempts, with "
            "a 1 F capacitor as the short and the trapezoidal method, gave runaway values, but they ran after sine "
            "decks in the same session and were spoiled by the option above, so whether either choice fails on its "
            "own is not known.\n")
APP_MEAS_ANCHOR = "- *A node's impedance with the loop open for AC only.*"
APP_MEAS = ("- *A local loop whose port floats.* The loop that a fold transistor closes is broken in its base lead. The "
            "transistor's base-emitter port and the network's shunt elements return to outi, which moves with the "
            "loop, so the injected current returns to outi and the voltages are taken from outi. Referred to ground, "
            "the voltage injection reads the swing of outi and gives $|T|$ near 1 at all frequencies "
            "(`scripts/foldback_loop.py`).\n")


def pct(x, d=1):
    return f"{x:.{d}f} %"


def table_q1(sim, lowrs):
    keys = ("A", "A_fold", "A_foldz10", "A10", "A10_fold", "A10_foldz10")
    head = ("| | Design A, 47 Ω | With the fold, 47 Ω | With the fold and $R_Z$, 47 Ω | Design A, 10 Ω | "
            "With the fold, 10 Ω | With the fold and $R_Z$, 10 Ω |\n|---|---|---|---|---|---|---|\n")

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
                          "1.25 MHz in the 100 V short, 1.6 MHz through the step", "none after 7 µs",
                          "limiter at 20–23 MHz for the first 9–13 µs of the 50 V and 100 V shorts and of the step, "
                          "and in bursts in the 100 V short", "0.93 MHz in the 50 V short, 2.0 MHz throughout the 100 V "
                          "short, 1.8 MHz through the step", "none after 7 µs"])]
    body = "".join(f"| {lab} | " + " | ".join(cells) + " |\n" for lab, cells in rows)
    cap = ("*Table Q1. The delayed fold-back limit simulated on design A behind 47 Ω and behind 10 Ω (CC1 = CC2 = 5.6 pF), "
           "as first simulated and with $R_Z$ = 10 Ω in series with each CF (`scripts/foldback_sim.py`; design A with "
           "10 Ω in specified operation from `scripts/low_rs_sim.py`, as in Table 3). The −3 dB frequencies are "
           "interpolated between sweep points. The shorts' figures are time averages over the last 20 µs of 300 µs, "
           "for design A behind 10 Ω with a 100 V command over 60–160 µs, before its bursts. \"× DC\" is the ratio of "
           "the averaged current to the MJE15034's DC line at the averaged collector-emitter voltage (data sheet, "
           "Fig. 2, case at 25 °C).*\n\n")
    return cap + head + body


def table_q2(loop):
    s = loop["summary"]
    cols = (("47", "short10V"), ("47", "short100V"), ("47", "hold-90V"), ("10", "short10V"), ("10", "short100V"),
            ("10", "hold-90V"))
    head = ("| $R_Z$ | Short, 10 V, 47 Ω | Short, 100 V, 47 Ω | Held at −90 V, 47 Ω | Short, 10 V, 10 Ω | "
            "Short, 100 V, 10 Ω | Held at −90 V, 10 Ω |\n|---|---|---|---|---|---|---|\n")
    body = ""
    for rz in (0.0, 1.0, 2.2, 4.7, 10.0, 22.0):
        cells = []
        for d, pnt in cols:
            r = s[f"R{d}_{pnt}_rz{rz:g}"]
            cells.append(f"{r['pm_deg']:.0f}° at {r['f_c_MHz']:.2f} MHz".replace("-", "−"))
        body += f"| {'none' if rz == 0 else f'{rz:g} Ω'} | " + " | ".join(cells) + " |\n"
    cap = ("*Table Q2. The loop that the fold transistor closes while it limits, measured at QF1's base by double "
           "injection (Eq. (37)) in the operating point of each fault (`scripts/foldback_loop.py`): phase margin and "
           "crossover frequency against the resistor $R_Z$ in series with each CF, behind 47 Ω and 10 Ω. \"Held at "
           "−90 V\" is the load held there by a source with a 100 V command, the state of a full-scale step into a "
           "large capacitor while the fold holds it. A negative margin means that the loop is unstable in that state. "
           "Figure Q3 also shows shorts with a 50 V command.*\n\n")
    return cap + head + body


FIG_Q2 = r"""

![Figure Q2](figures/fig42_foldback_faults.png)

*Figure Q2. The NPN output transistor's current after a fault, on a logarithmic time axis (`scripts/make_foldback_figures.py`, from `scripts/foldback_sim.py`): (a) a short behind 47 Ω with a 100 V command, (b) the same behind 10 Ω, (c) a full-scale step from −100 V to +100 V into 1 µF behind 47 Ω; each for design A without the fold, with the fold as first simulated, and with the fold and $R_Z$ = 10 Ω in series with each CF. The bands span the minimum to the maximum in each time bin, so that ringing shows as a band, and the lines are each bin's time average.*"""

FIG_Q3 = r"""

![Figure Q3](figures/fig43_foldback_loop.png)

*Figure Q3. The loop that the fold transistor closes while it limits (`scripts/make_foldback_figures.py`, from `scripts/foldback_loop.py`): (a) its phase margin and (b) its crossover frequency against the resistor $R_Z$ in series with each CF, for shorts with commands of 10, 50 and 100 V and for the load held at −90 V with a 100 V command, behind 47 Ω (solid) and 10 Ω (dashed). Table Q2 lists the values.*"""


def main(note, results):
    p = Path(note)
    t = p.read_text(encoding="utf-8")
    assert "\r\n" not in t and "Figure Q1" not in t and "Table Q1" not in t
    res = Path(results)
    sim = json.loads((res / "foldback_sim.json").read_text(encoding="utf-8"))
    loop = json.loads((res / "foldback_loop.json").read_text(encoding="utf-8"))
    lowrs = json.loads((res / "low_rs_sim.json").read_text(encoding="utf-8"))["rs10_cc"]
    for a in (P1_END, CANNOT_END, FIG29_START, BALANCE_START, BALANCE_END, S513_INTRO_OLD, S21_OLD, ITEM10_OLD,
              ITEM13_OLD, ROW_ANCHOR, SCH_OLD, NET_OLD, APP_RUN_ANCHOR, APP_CONV_ANCHOR, APP_MEAS_ANCHOR):
        assert t.count(a) == 1, (a[:60], t.count(a))
    # cut Figure 29 (image and caption) from its place after the verdict
    i = t.index(FIG29_START)
    j = t.index("\n", t.index("*Figure 29.", i))
    fig29 = t[i:j]
    t = t[:i].rstrip("\n") + t[j:]
    # the verdict
    i = t.index(BALANCE_START)
    j = t.index(BALANCE_END, i) + len(BALANCE_END)
    t = t[:i] + BALANCE_NEW + t[j:]
    # the schematic after the part's first paragraph
    t = t.replace(P1_END, P1_END + P1_ADD + SCHEMATIC)
    # Figure 29 after the estimates, then the simulated part
    sim_part = ("\n\n" + fig29 + SIM_PART_1 + "\n" + table_q1(sim, lowrs) + FIG_Q2.lstrip("\n").join(["\n", "\n"])
                + SIM_PART_2 + "\n" + table_q2(loop) + FIG_Q3.lstrip("\n").join(["\n", "\n"]) + SIM_PART_3)
    t = t.replace(CANNOT_END, CANNOT_END + sim_part.rstrip("\n"))
    t = t.replace(S513_INTRO_OLD, S513_INTRO_NEW)
    t = t.replace(S21_OLD, S21_NEW)
    t = t.replace(ITEM10_OLD, ITEM10_NEW)
    t = t.replace(ITEM13_OLD, ITEM13_NEW)
    i = t.index(ROW_ANCHOR)
    j = t.index("\n", i) + 1
    t = t[:j] + ROWS + t[j:]
    t = t.replace(SCH_OLD, SCH_NEW)
    t = t.replace(NET_OLD, NET_NEW)
    t = t.replace(APP_RUN_ANCHOR, APP_RUN + APP_RUN_ANCHOR)
    t = t.replace(APP_CONV_ANCHOR, APP_CONV + APP_CONV_ANCHOR)
    t = t.replace(APP_MEAS_ANCHOR, APP_MEAS + APP_MEAS_ANCHOR)
    p.write_text(t, encoding="utf-8", newline="\n")
    print("done; Figure Q1-Q3:", [t.count(f"Figure Q{k}") for k in (1, 2, 3)],
          "Table Q1-Q2:", [t.count(f"Table Q{k}") for k in (1, 2)])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
