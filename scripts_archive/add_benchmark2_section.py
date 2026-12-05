"""One-off edit of the note: the commercial amplifier of Section 2 becomes
benchmark 1 throughout the note, Section 2 opens with a list of the basic specifications of benchmarks 1 and 2, and the
new Section 2.1 compares benchmark 2 (a commercial two-channel 0-200 V piezo driver for laser locking, named only by
class, its documents cited without page numbers) with benchmark 1 and design A: its specification, its two modes, the
output resistance behind its measured bandwidths, its 20 Vpp and full-range limits, design A and benchmark 1 under the
same conditions, Table Q1, Figure Q1 and what the comparison shows.  Also a sentence in the introduction, a paragraph
in the opening summary, two rows in Section 8 and a group in the references.  Written with placeholder numbers
(Table Q1, Figure Q1); renumber_for_benchmark2.py numbers them.

Usage: python add_benchmark2_section.py <note.md>
"""
import sys
from pathlib import Path

# (old, new, expected count): the commercial amplifier of Section 2 becomes benchmark 1
RENAMES = [
    ("meant to match or beat a commercial laboratory amplifier with ±130 V of output and DC–10 MHz of bandwidth.",
     "meant to match or beat a commercial laboratory amplifier with ±130 V of output and DC–10 MHz of bandwidth, called "
     "benchmark 1 in this note.", 1),
    ("Section 2 collects what the commercial amplifier's own documents reveal about its design.",
     "Section 2 collects what benchmark 1's own documents reveal about its design, and Section 2.1 compares it and "
     "design A with benchmark 2, a commercial piezo driver built for laser locking.", 1),
    ("In short, both designs reach or exceed the commercial amplifier's specification in simulation.",
     "In short, both designs reach or exceed benchmark 1's specification in simulation.", 1),
    ("for the 47 Ω of this note and the commercial amplifier's 200 Ω",
     "for the 47 Ω of this note and benchmark 1's 200 Ω", 1),
    ("| 200 Ω (commercial amplifier) |", "| 200 Ω (benchmark 1) |", 2),
    ("## 2. What the commercial amplifier's documents reveal", "## 2. What the commercial benchmarks' documents reveal", 1),
    ("**The benchmark's specification.**", "**Benchmark 1's specification.**", 1),
    ("so the commercial amplifier is not flat at 2 MHz into 300 pF", "so benchmark 1 is not flat at 2 MHz into 300 pF", 1),
    ("well below the commercial amplifier's 1400 V/µs", "well below benchmark 1's 1400 V/µs", 1),
    ("**Published discrete designs.** The commercial amplifier is not the only proof",
     "**Published discrete designs.** Benchmark 1 is not the only proof", 1),
    ("Table 4 compares the two designs with the commercial amplifier's published specification.",
     "Table 4 compares the two designs with benchmark 1's published specification.", 1),
    ("against the commercial amplifier's specification (Section 2).*",
     "against benchmark 1's specification (Section 2).*", 1),
    ("| | Commercial amplifier (specification) |", "| | Benchmark 1 (specification) |", 1),
    ("The figures in the commercial amplifier's column are taken from its manual",
     "The figures in benchmark 1's column are taken from its manual", 1),
    ("which is an upper bound for the commercial amplifier with its 200 Ω output resistance",
     "which is an upper bound for benchmark 1 with its 200 Ω output resistance", 1),
    ("outside the loop as in the commercial amplifier (Section 2)", "outside the loop as in benchmark 1 (Section 2)", 1),
    ("at or above the commercial amplifier's 10 MHz typical and 1400 V/µs",
     "at or above benchmark 1's 10 MHz typical and 1400 V/µs", 1),
    ("the benchmark amplifier's manual says that it cannot be damaged",
     "benchmark 1's manual says that it cannot be damaged", 1),
    ("A large series resistor is what the commercial amplifier uses:", "A large series resistor is what benchmark 1 uses:",
     1),
    ("with the benchmark's 10 MHz.", "with benchmark 1's 10 MHz.", 1),
    ("below the benchmark's 10 MHz (Table 4)", "below benchmark 1's 10 MHz (Table 4)", 1),
    ("| `refs/benchmark/` | the commercial amplifier's data sheet and manual and the two application notes cited in "
     "Section 2 |\n",
     "| `refs/benchmark/` | benchmark 1's data sheet and manual and the two application notes cited in Section 2 |\n"
     "| `refs/benchmark2/` | benchmark 2's manual and its maker's application note, cited in Section 2.1 |\n", 1),
    ("**The benchmark amplifier and application notes.**", "**Benchmark 1 and application notes.**", 1),
    ("- The commercial amplifier's data sheet (2 pp.), user manual (7 pp.) and product page.",
     "- Benchmark 1's data sheet (2 pp.), user manual (7 pp.) and product page.", 1),
]

OPENING_OLD = ("The benchmark is a commercial laboratory amplifier for capacitive loads. Its maker publishes enough to "
               "reconstruct the architecture of its fast amplifiers, and that architecture explains both their strengths "
               "and the one place where a DIY design can do better.")
OPENING_NEW = (
    "Two commercial amplifiers serve as benchmarks in this note:\n\n"
    "- **Benchmark 1** is a laboratory amplifier for capacitive loads with a fixed gain of 40. It delivers ±130 V with "
    "DC–10 MHz of small-signal bandwidth (−3 dB, typical), 1400 V/µs of slew rate and 300 mA of continuous output "
    "current, through about 200 Ω of output resistance and with about 2.5 mV rms of noise. It is the target of this "
    "note's designs, and the rest of this section reads its documents.\n"
    "- **Benchmark 2** is a two-channel piezo driver for laser locking, with modulation gains of 1 and 20. It delivers "
    "0–200 V and ±200 mA with more than 1 MHz of small-signal bandwidth without load, through about 10 Ω or 45 Ω of "
    "output resistance in its two modes, and with noise below 450 µV rms from 1 Hz to 100 kHz; at the full range it is "
    "rated for 10–20 Hz. Section 2.1 compares it with benchmark 1 and design A.\n\n"
    "Benchmark 1's maker publishes enough to reconstruct the architecture of its fast amplifiers, and that architecture "
    "explains both their strengths and the one place where a DIY design can do better.")

SUMMARY_ANCHOR = "Neither result depends on wide-bandgap devices.\n\n"
SUMMARY_NEW = (
    "Benchmark 2, a commercial two-channel 0–200 V piezo driver built for laser locking, gives a different reference "
    "(Section 2.1). Its maker's measurements put about 10 Ω behind its output in its fast mode, so for small signals "
    "into 10 nF and more it is about five times faster than design A. At the full range, however, it is rated for only "
    "10–20 Hz, whereas design A's thermal limit allows a sustained ±100 V sine of 77–102 kHz into 10 nF and 1.5–2.0 kHz "
    "into 0.5 µF, between about 80 and $10^5$ times more, depending on the load.\n\n")

SECTION_ANCHOR = "\n---\n\n## 3. The two designs"
SECTION = r"""
### 2.1 Benchmark 2, a piezo driver built for laser locking

Benchmark 2 shows what a driver built for a narrower task gains and gives up. Benchmark 1 and design A are wideband amplifiers over their whole output range, whereas benchmark 2 pairs a quiet, adjustable DC bias with a small, fast modulation for the piezoelectric actuators of laser frequency stabilisation. Set beside the two, it shows where a laser-locking driver beats design A, in small modulations of large loads, and where design A is far ahead, at large amplitude. The sources are its manual (revision of August 2025) and an application note from its maker on capacitive loads (March 2022).

**Its specification.** Each of its two channels delivers 0–200 V and ±200 mA and takes a modulation input of ±10 V. The modulation gain is either 1, which gives ±10 V around a bias set on the touch screen or over USB, or 20, which spans the whole 0–200 V; with a modulation applied, the output can reach −10 V. The small-signal bandwidth is above 1 MHz without load, and the large-signal bandwidth is above 10 Hz for loads below 0.5 µF. The manual does not recommend the amplifier where a large-signal bandwidth above 20 Hz is needed, large meaning an amplitude above 10 V. The voltage noise is below 450 µV rms from 1 Hz to 100 kHz (the manual's overview gives below 500 µV rms), and it is lower at a gain of 1 than at 20. The accuracy is better than 1 % and the drift is 0.2 mV/°C (manual). The largest load the maker lists is 1 µF (application note).

**Two modes of the output op amp.** The output op amp can run with its current unlimited, in a full-bandwidth mode, or throttled, in a current-limited mode (manual). The first gives more bandwidth but lets the op amp shut down thermally or distort when it is driven hard or into a large load, and the second prevents both at some cost in bandwidth. The maker recommends the full-bandwidth mode at the gain of 1, that is for modulations below 20 Vpp, and the current-limited mode at the gain of 20 (manual and application note).

**The output resistance behind the measured bandwidths.** The application note tabulates the −3 dB bandwidth in both modes for loads of 10 nF to 4.75 µF. A function generator drove the front-panel input with 1 Vpp throughout, so the output was 1 Vpp at the gain of 1, which the note calls the small signal, and 20 Vpp at the gain of 20, the large signal; the −3 dB points were taken where the output fell to 0.71 Vpp and 14.2 Vpp. In small signal the bandwidth falls as $1/C_L$, as the note itself states, which is the signature of a resistance in series with the load. Solving Eq. (5) for that resistance gives $R = 1/(2\pi f_{-3\,\mathrm{dB}} C_L)$. In the full-bandwidth mode at 10 nF, where the note gives 1.65 MHz, $R = 1/(2\pi \times 1.65\ \mathrm{MHz} \times 10\ \mathrm{nF})$ = 9.6 Ω, and in the current-limited mode at 10 nF, with 360 kHz, $R$ = 44.2 Ω. Over all the loads tested, the same calculation gives 8.3–10.4 Ω and 44.2–46.5 Ω (`scripts/benchmark2_comparison.py`). For small signals benchmark 2 therefore behaves as a source with about 10 Ω or about 45 Ω behind it. The second value is within 6 % of design A's 47 Ω, which is why the current-limited points lie on design A's curve in Figure Q1a. The manual describes the front-panel input used for these measurements as meant mainly for monitoring, and as slower and noisier than the rear-panel modulation input, so the rear input may do somewhat better.

The manual itself gives about 200 kHz at 1 nF, without saying for which gain, mode or amplitude. That is below the application note's values at ten times the load, 360 kHz and 1.65 MHz at 10 nF, so the two documents cannot describe the same condition. Table Q1 and Figure Q1a list the manual's value separately and otherwise rely on the application note's measurements.

**At 20 Vpp, about 200 mA, and a collapse above 100 nF.** In the current-limited mode the 20 Vpp points from 10 nF to 95 nF repeat the small-signal ones within 2 % (358 kHz against 360 kHz at 10 nF, 35.5 kHz against 36 kHz at 95 nF), and the application note's plots mark them as plain −3 dB roll-off. Eq. (2) with the −3 dB amplitude $V_p$ = 7.1 V gives the current at those points: at 10 nF and 358 kHz, $I_p = 2\pi \times 358\ \mathrm{kHz} \times 10\ \mathrm{nF} \times 7.1\ \mathrm{V}$ = 160 mA, and over 10–95 nF it is 150–160 mA. At the corner of Eq. (5), a source with resistance $R$ delivers $V_p/(\sqrt{2}\, R)$ whatever the load, here $10\ \mathrm{V}/(\sqrt{2} \times 45\ \Omega)$ = 157 mA, which the ±200 mA rating covers. In the full-bandwidth mode, with about 9.5 Ω, the same corner would need about 0.75 A. The 20 Vpp points at 10, 20 and 50 nF (327, 178 and 76 kHz) end instead where the output op amp shut down thermally. By Eq. (2) the peak current there was 146–170 mA if the output had already fallen to 7.1 V, and 205–239 mA if it was still at 10 V, a range that brackets the rating; ±200 mA at 10 V would allow 318, 159 and 64 kHz at those loads. At 95 nF the full-bandwidth point falls to 890 Hz, which the note attributes to distortion. At 237 nF and 475 nF both modes reach only 25 Hz and 11 Hz, marked as −3 dB roll-off. Eq. (2) puts the current at those points at 0.26 mA and 0.23 mA, about a thousandth of the rating, so the current limit is not what stops them. The note gives no cause beyond saying that the circuit is not designed to modulate large loads quickly at high amplitude, and it advises against modulating with more than 20 Vpp faster than 20 Hz unless the load is very small.

**The full range is rated for 10–20 Hz.** At the full 200 Vpp, the specification promises more than 10 Hz for loads below 0.5 µF and does not recommend more than 20 Hz, the band drawn in Figure Q1b. The ±200 mA alone would allow far more: Eq. (2) with $V_p$ = 100 V gives $f = 0.2\ \mathrm{A}/(2\pi C_L \times 100\ \mathrm{V})$, which is 318 kHz at 1 nF, 31.8 kHz at 10 nF and 637 Hz at 0.5 µF, so the 20 Hz limit is not set by the output current. The documents do not show the circuit. Two statements in the manual, however, fit a ±10 V modulation stage in series with the high-voltage bias at the gain of 1: in that mode the hardware voltage limit does not cap the modulation, so the output can exceed a user-set limit by 10 V, and the output can swing to −10 V. Such an arrangement suits laser locking, where the bias is set once and the lock acts through small, fast corrections.

**Design A and benchmark 1 under the same conditions.** In Figure Q1a, design A and benchmark 1 follow Eq. (5) with their output resistances, capped at their bandwidths without load, $f_{-3\,\mathrm{dB}} \approx \min(f_0, f_{RC})$, where $f_0$ is 13.2 MHz for design A and 10 MHz for benchmark 1, as in Table 4. Into 300 pF this gives 11.3 MHz for design A, against the 11.0 MHz simulated. A 20 Vpp sine follows the same curves. At its corner design A delivers $10\ \mathrm{V}/(\sqrt{2} \times 47\ \Omega)$ = 150 mA, well inside its limit of about 0.9 A, and the supervisor's estimate of Section 5.19 for a sine about 0 V, Eq. (122) with $V_{dc}$ = 0, is $\hat P_N = V_R I_p/\pi = 120\ \mathrm{V} \times 0.150\ \mathrm{A}/\pi$ = 5.7 W, below both threshold cases of Table 44. Benchmark 1's corner current is 35 mA against its 300 mA. At the full range, inserting Eq. (2) into the same estimate gives each output transistor $\hat P_N = 2 V_R f C_L V_p$. Holding it at the threshold $P_{th}$ gives the highest frequency of a sustained full-range sine, $f_{max} = P_{th}/(2 V_R C_L V_p)$, which Eq. (1) caps at $SR/(2\pi V_p) = 2200\ \mathrm{V/\mu s}/(2\pi \times 100\ \mathrm{V})$ = 3.50 MHz. At 10 nF with $P_{th}$ = 18.5 W, $f_{max} = 18.5\ \mathrm{W}/(2 \times 120\ \mathrm{V} \times 10\ \mathrm{nF} \times 100\ \mathrm{V})$ = 77.1 kHz, and with 24.5 W it is 102 kHz. Because the estimate reads high by $(R_S + R_O)\, I_p^2/4$ (Eq. (122)), the transistors dissipate less than the threshold at these frequencies. Benchmark 1's 300 mA of continuous current gives, through Eq. (2), $f = 0.3\ \mathrm{A}/(2\pi C_L \times 130\ \mathrm{V})$ = 36.7 kHz at 10 nF, and its slew rate caps it at $1400\ \mathrm{V/\mu s}/(2\pi \times 130\ \mathrm{V})$ = 1.71 MHz.

*Table Q1. Benchmarks 1 and 2 against design A. Benchmark 1's figures come from its own documents (Section 2), benchmark 2's from its manual and its maker's application note, and design A's from Table 4 and the calculations above (`scripts/benchmark2_comparison.py`). "Full bandwidth" and "current limited" are benchmark 2's two modes. Design A's full-range figures hold the supervisor's estimate at the two threshold cases of Table 44, 18.5 W and 24.5 W.*

| | Benchmark 1 (Section 2) | Benchmark 2 (its documents) | Design A (simulated and calculated) |
|---|---|---|---|
| Built for | capacitive loads in general | piezo control in laser locking, two channels | capacitive loads in general |
| Output range | ±130 V | 0–200 V, down to −10 V with a modulation | ±100 V |
| Gain | 40 | 1 (±10 V around a set bias) or 20 (0–200 V) | 40 |
| Small-signal bandwidth, no load | DC–10 MHz typical | above 1 MHz | 13.2 MHz |
| Small-signal bandwidth into 1 nF | 0.8 MHz (data sheet's plot, 50 Vpp) | about 200 kHz (manual) | 3.39 MHz (Eq. (5)) |
| Small-signal bandwidth into 10 nF | 80 kHz | 1.65 MHz full bandwidth, 360 kHz current limited | 339 kHz |
| Small-signal bandwidth into 1 µF | 0.8 kHz | about 16 kHz full bandwidth, 3.5 kHz current limited (from 950 nF, as $1/C_L$) | 3.39 kHz |
| Output resistance seen by the load | about 200 Ω | 8.3–10.4 Ω full bandwidth, 44.2–46.5 Ω current limited (Eq. (5)) | 47 Ω |
| Output current | 300 mA continuous | ±200 mA | limited at about 0.9–1.2 A peak |
| 20 Vpp bandwidth into 10, 95 and 237 nF | 79.6 kHz, 8.4 kHz and 3.4 kHz | 358 kHz, 35.5 kHz and 25 Hz current limited; 327 kHz, 890 Hz and 25 Hz full bandwidth | 339 kHz, 35.6 kHz and 14.3 kHz |
| Sustained full-range sine | 260 Vpp: 367 kHz into 1 nF, 36.7 kHz into 10 nF, 0.37 kHz into 1 µF | 200 Vpp: above 10 Hz for loads below 0.5 µF, not recommended above 20 Hz | 200 Vpp: 0.77–1.02 MHz into 1 nF, 77–102 kHz into 10 nF, 0.77–1.02 kHz into 1 µF |
| Output noise | about 2.5 mV rms, band not stated | below 450 µV rms, 1 Hz–100 kHz | 54–91 µV rms, 1 Hz–100 kHz; 0.44 mV rms to 10 MHz |
| Accuracy, offset and drift | offset ±100 mV typical | accuracy better than 1 %, drift 0.2 mV/°C | offset 52 mV (1.6 mV with the servo) |
| Protection and control | survives a temporary short, according to its manual (Section 5.13) | user-set voltage limit, TTL input that switches the high voltage off, monitor output, internal sawtooth sweep, touch screen and USB | current limiter; the digital supervisor of Section 5.19 (dissipation and temperature), not yet built |

![Figure Q1](figures/fig40_benchmark2.png)

*Figure Q1. Benchmarks 1 and 2 against design A, as functions of the load capacitance (`scripts/benchmark2_comparison.py`). (a) The small-signal −3 dB bandwidth. Design A and benchmark 1 follow Eq. (5) with their output resistances, capped at their bandwidths without load; the circle is design A's simulated value into 300 pF, the triangles are benchmark 1's −3 dB points read off its data sheet's plot at 50 Vpp, the squares and diamonds are benchmark 2's measurements at 1 Vpp in its two modes from its maker's application note, and the cross is the single value in its manual. (b) The large-signal bandwidth. The blue band is the highest frequency of a sustained ±100 V sine that holds design A's supervisor estimate (Eq. (122)) at the two threshold cases of Table 44, capped by the slew rate; the dash-dotted line is design A at 20 Vpp, which follows its small-signal curve; the dashed line is benchmark 1 at its full 260 Vpp, limited by its 300 mA; the red band is benchmark 2's rating at 200 Vpp, more than 10 Hz and not recommended above 20 Hz for loads below 0.5 µF; and the markers are benchmark 2's 20 Vpp measurements from the application note. Of the full-bandwidth 20 Vpp points, those at 10–50 nF ended in the output op amp's thermal shutdown and the one at 95 nF in distortion; all other points are −3 dB roll-off.*

**Small modulations favour benchmark 2, large ones design A.** For small modulations into 10 nF and more, benchmark 2 in its full-bandwidth mode is the fastest of the three: 1.65 MHz into 10 nF, against 339 kHz for design A and 80 kHz for benchmark 1. Its advantage over design A, a factor of 4.8–4.9, holds to the largest loads tested, because it comes from the ratio of the resistances, about 10 Ω against 47 Ω. In its current-limited mode it matches design A within 6 %. Below a few nanofarads the order reverses: design A gives 3.39 MHz into 1 nF, whereas benchmark 2 is specified only above 1 MHz without load, and its manual gives about 200 kHz at 1 nF.

At 20 Vpp, benchmark 2 in either mode and design A stay within about 12 % of each other up to 50–95 nF (Figure Q1b). Above that benchmark 2 falls to 25 Hz at 237 nF, where design A still gives 14.3 kHz, 570 times more.

At the full range the difference grows to two to five orders of magnitude. Design A's threshold allows a sustained ±100 V sine of 0.77–1.02 MHz into 1 nF, 77–102 kHz into 10 nF and 1.5–2.0 kHz into 0.5 µF, that is $3.9 \times 10^4$ to $1.0 \times 10^5$, $3.9 \times 10^3$ to $1.0 \times 10^4$ and 77 to 204 times benchmark 2's rated 10–20 Hz (the lower threshold against 20 Hz, the higher against 10 Hz). Benchmark 1, held back by its 300 mA, stays a factor of 2.0–2.8 below design A at every load.

Benchmark 2's noise limit, below 450 µV rms from 1 Hz to 100 kHz, is the specification of a finished product. Over the same band design A's simulated noise is 54–91 µV rms, from $v_n^2 = G^2\left[S_w\,(f_2 - f_1) + A_\gamma \ln(f_2/f_1)\right]$ with the gain $G$ = 40, the input-referred white density $S_w$ = 1.25 × 10⁻¹⁷ V²/Hz (3.5 nV/√Hz, Section 5.16), $f_1$ = 1 Hz and $f_2$ = 100 kHz, and the input-referred 1/f coefficients $A_\gamma$ of Section 5.16 for the two slopes of Eq. (77), 5.07 × 10⁻¹⁴ V² and 3.44 × 10⁻¹³ V². The white part alone is $40 \times 3.53\ \mathrm{nV/\sqrt{Hz}} \times \sqrt{10^5\ \mathrm{Hz}}$ = 44.7 µV rms, and the 1/f part adds 30.6 µV or 79.6 µV in quadrature. That is five to eight times below benchmark 2's limit, but it is a simulation of the circuit alone, without the supplies, references and layout of a built amplifier (Sections 3.2 and 5.16), and benchmark 1's 2.5 mV rms comes without a stated band.

Benchmark 2 also does several things that design A, a bare amplifier, does not. It has two channels, an internal sawtooth sweep of up to 30 Hz and 200 V, a user-set voltage limit, a TTL input that switches the high voltage off, a monitor output at 0.05 times the output voltage, and control by touch screen or USB (manual). The voltage limit and the switch-off input are protections of the kind that Section 5.19 plans. Its supervisor watches the dissipation and the temperature but not the output voltage, so a limit for a piezo's rating would need either a clamp in the signal path or a voltage threshold in the supervisor's firmware.

The two benchmarks and design A are therefore built for different work. Benchmark 2 serves small, fast corrections around a quiet bias, where its low output resistance makes it faster than design A. Design A serves large, fast excursions, where it is two to five orders of magnitude faster than benchmark 2's rating and two to three times faster than benchmark 1.
"""

ROW_SCRIPT_ANCHOR = "| `scripts/idle_current_numbers.py` |"
ROW_SCRIPT = ("| `scripts/benchmark2_comparison.py` | Section 2.1, without simulation: benchmark 2's output resistance and "
              "currents from its maker's table of bandwidth against load, design A and benchmark 1 under the same "
              "conditions, design A's full-range limit at the two threshold cases and its noise from 1 Hz to 100 kHz "
              "(Table Q1, Figure Q1); results in `sim/results/benchmark2_comparison.json` |\n")

REF_ANCHOR = "\n**Papers.**\n"
REF_NEW = ("\n**Benchmark 2 (Section 2.1).**\n"
           "- Its manual (revision of August 2025) and an application note from its maker on capacitive loads and the "
           "limits of the modulation output (March 2022).\n")


def main(path):
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    assert "\r\n" not in t
    assert "Table Q1" not in t and "Figure Q1" not in t and "enchmark 2" not in t
    for old, new, n in RENAMES:
        assert t.count(old) == n, (old[:70], t.count(old), n)
        t = t.replace(old, new)
    for a in (OPENING_OLD, SUMMARY_ANCHOR, SECTION_ANCHOR, ROW_SCRIPT_ANCHOR, REF_ANCHOR):
        assert t.count(a) == 1, (a[:60], t.count(a))
    t = t.replace(OPENING_OLD, OPENING_NEW)
    t = t.replace(SUMMARY_ANCHOR, SUMMARY_ANCHOR + SUMMARY_NEW)
    t = t.replace(SECTION_ANCHOR, SECTION + SECTION_ANCHOR)
    i = t.index(ROW_SCRIPT_ANCHOR)
    j = t.index("\n", i) + 1
    t = t[:j] + ROW_SCRIPT + t[j:]
    t = t.replace(REF_ANCHOR, REF_NEW + REF_ANCHOR)
    p.write_text(t, encoding="utf-8", newline="\n")
    print("done; Table Q1 x", t.count("Table Q1"), "Figure Q1 x", t.count("Figure Q1"))
    left = [ln for ln in t.split("\n") if "commercial amplifier" in ln.lower() and "commercial amplifiers" not in ln.lower()]
    print("lines still saying 'commercial amplifier' (singular):", len(left))
    for ln in left:
        k = ln.lower().index("commercial amplifier")
        print("   ...", ln[max(0, k - 80):k + 60])
    print("lines saying 'the benchmark':", [ln[:80] for ln in t.split("\n") if "the benchmark" in ln.lower()])


if __name__ == "__main__":
    main(sys.argv[1])
