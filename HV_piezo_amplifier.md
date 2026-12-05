# A discrete ±100 V, DC–10 MHz amplifier for piezo and other capacitive loads

Design study and ngspice simulations of two discrete linear amplifiers.

> This note was created with significant AI assistance. It may contain errors, so check the cited datasheet pages, tables and scripts before relying on a figure. None of the circuits has been built yet: every result here is verified only in simulation. The note itself is dedicated to the public domain under CC0 1.0; no copyright is reserved. The manufacturers' SPICE models are not covered and not included: each remains under its vendor's terms, and each must be downloaded from its vendor to reproduce the simulations (`sim/models/README.md`).

This note works out, and checks in ngspice, two do-it-yourself linear amplifiers meant to match or beat a commercial laboratory amplifier with ±130 V of output and DC–10 MHz of bandwidth, called benchmark 1 in this note. The targets are ±100 V of output on ±120 V rails, a gain of 40 with a 50 Ω input, full swing at 2 MHz into 300 pF, and stability with any capacitive load. Both designs use ordinary silicon bipolar transistors, and one adds an op-amp DC servo.

Section 1 sets out what a capacitive load demands, because the load, not the semiconductor technology, decides the current, the heat and the stability problem. Section 2 collects what benchmark 1's own documents reveal about its design, and Section 2.1 compares it and design A with benchmark 2, a commercial piezo driver built for laser locking. Section 3 describes the two designs part by part, including the type and rating that each part needs and what must be adjusted in a built amplifier. Section 4 describes the simulation method, and Section 5 presents the results and the problems that the simulations exposed. Section 6 explains how the output transistors were chosen among bipolar and MOSFET pairs, simulates the best MOSFET pair, and asks whether GaN, SiC or a switched-mode stage would help. Section 7 lists what is not yet verified, and the Appendix collects the pitfalls of ngspice and of vendor models encountered in this work, together with the simulation techniques.

In short, both designs reach or exceed benchmark 1's specification in simulation. Design A, a symmetric voltage-feedback amplifier, gives 13 MHz of small-signal bandwidth, about 2200 V/µs of slew rate, 98 V of amplitude at 2 MHz into 300 pF with 0.5 % total harmonic distortion, and 0.44 mV rms of output noise. Design B, a discrete current-feedback amplifier, is faster (about 4000 V/µs into 300 pF) but has 1.3 % distortion at 2 MHz. Neither result depends on wide-bandgap devices.

Benchmark 2, a commercial two-channel 0–200 V piezo driver built for laser locking, gives a different reference (Section 2.1). Its maker's measurements put about 10 Ω behind its output in its fast mode, so for small signals into 10 nF and more it is about five times faster than design A. At the full range, however, it is rated for only 10–20 Hz, whereas design A's thermal limit allows a sustained ±100 V sine of 77–102 kHz into 10 nF and 1.5–2.0 kHz into 0.5 µF, between about 80 and $10^5$ times more, depending on the load. The small-signal difference is design A's deliberate 47 Ω, which its loop needs. Simulated with 10 Ω and compensation capacitors of 5.6 pF instead of 3 pF, design A matches benchmark 2 into large loads with at least 53° of margin up to 1 µF, but its full-power 2 MHz sine into 300 pF drops to 94.9 V with 1.9 % distortion, and a short or a full-scale step into a large capacitor stresses its output transistors more (Sections 2.1 and 5.13).

At full swing and 2 MHz, the link between the drivers' emitters must carry the output transistors' collector-base charge, 30 mA on average. A resistor alone in that link lets the bias drift until each output transistor dissipates three times its class-AB value. A $V_{BE}$-multiplier clamp across the link prevents this drift (Section 5.2).

The 300 V small-signal transistors first used, KSC3503 and KSA1381, are discontinued. With Diodes' FZT458/FZT558 in the fixed-voltage positions and a KSC3503/KSA1381-class pair in the four positions that swing with the output, design A performs as it does with the original pair. With FZT parts alone and the drivers doubled, it gives 9.6 MHz of bandwidth, about 1800 V/µs of slew rate and 1.3 % distortion at 2 MHz (Section 5.7).

For 1 nF at full swing, four complete copies of the amplifier in parallel, each behind its own 47 Ω resistor, share the 1.26 A peak current. Together they deliver 99 V at 2 MHz with 0.46 % distortion, slew at 2240–2320 V/µs, keep 54–56° of phase margin and draw 171 W (Section 5.8). If the piezo can float, a bridge drive with four modules per side on ±65 V rails keeps every output transistor inside its DC safe operating area at full swing and 2 MHz, while also drawing 171 W (Section 5.9).

An op amp can replace design A's discrete input stage. A THS3001 current-feedback op amp at a gain of 5, driving design A's input cascodes, matches design A in phase margin (56–63°) and in distortion (0.53 % at 2 MHz into 300 pF), and it slews at 2490–2750 V/µs (design C2, Section 5.10). In both amplifiers, the 0.5 % distortion relies on a partial cancellation between the voltage amplifier's compression and the node's voltage-dependent capacitance. This cancellation is sensitive to bias, and without it the distortion would be about 0.9 % (Section 5.10).

Below 1 MHz, the distortion falls in proportion to the frequency, to about 0.05 % at 100 kHz, and at reduced amplitude it falls with the square of the amplitude. Into a capacitive load, a second harmonic adds to this distortion. This harmonic comes from the base resistance in the MJE15035's model, a figure that the data sheet does not give (Section 5.12).

A planar 500 V MOSFET output pair, the FQP3P50 with the die of the FDD5N50NZ, adds 6–9° of phase margin to designs A and C2, as Section 6.1 estimated. Its own output capacitance, however, adds about 4.7 W at full power, and this capacitance lets the current limiter cap the slew rate into 300 pF unless the source resistors are lowered from 1 Ω to 0.82 Ω. The gain margin with this pair is also lower, and its source followers show a resonance near 0.8 GHz that only a bench test can settle. On balance, the comparison favours the bipolar pair (Section 6.2).

As designed, neither the bipolar nor the MOSFET output stage survives a sustained short at the output. Behind the 47 Ω resistor, a short puts up to 75 W into one output transistor, beyond the MJE15034's DC safe operating area. The amplifier therefore needs an additional shutdown that acts within about 1 ms, or a series resistor of about 200 Ω, which trades bandwidth into the load for safety. Full-scale steps into capacitors of several microfarads would risk second breakdown. The MOSFET gates need only a small pulse-rated zener pair (Sections 5.13 and 6.2). Two risks remain. The first is the output transistors' safe operating area at full drive, which the data sheet does not cover for the short pulses involved; only the bridge with four modules per side stays inside the DC limit. The second is everything a simulation leaves out, chiefly layout capacitance and heat.

Lead and trace inductance, which the simulations leave out, matters most in the drivers' base circuits (Section 5.14). With the cards' base resistances, 6–12 nH there meets the condition for a local oscillation of the KSC3503 driver, although at frequencies where its model is least reliable, whereas the output transistors' own collector-base capacitance shunts the negative resistance that an open output gives them. A resistor of a few tens of ohms at each driver's base would remove the risk for about 0.2° of phase margin. The current limiter tolerates about 10 nH in its sense loop, but to keep the layout's second harmonic 20 dB below the simulated one, the input and feedback returns may share at most about 0.3 nH with the rails' returns.

A reference two-layer layout for a field-solver study (Section 5.15) keeps all four transistors of the output stage on one face of the heat sink, so the PNP half can only be a shifted copy of the NPN half. The layout therefore makes the joins between the halves symmetric: the emitter resistors meet at a star midway between them, with $R_S$ and the feedback taken from there, $C_B$ joins the node at the VAS taps, and the drivers' links are equally long. Computed in closed form from its geometry, each driver's base circuit holds 23 nH from the VAS tap, of which 8.5 nH lie in the TO-126 and its lead, more than the KSC3503's threshold, so the base stopper is needed whatever the layout. The two halves' branches agree within 0.2 nH, except the output transistors' emitter paths to the star, 32 nH and 42 nH, which differ through mutual inductance alone.

Design A's output noise, 443 µV rms to 10 MHz or 3.5 nV/√Hz at the input, comes mainly from the collector loads (28 %), the voltage amplifier (19 %), the tail sources (15 %), the emitter resistors (13 %) and the feedback network (12 %), and the analytical budget agrees with ngspice within 2 % in every group (Section 5.16). The input stage's 1/f noise, extrapolated from the data sheets, puts the corner at 4–28 kHz; it adds only 0.3–1.9 % to the wideband noise but dominates below 1 kHz. With the metal-film resistors specified, the resistors' excess noise matters only below about 30 Hz, even with the output held at 100 V DC.

On a four-layer board with ground planes on layers 2 and 3 and the same placement (Section 5.17), every critical inductance falls by 28–66 % and the halves' output branches become equal, provided each loop's return flows in the planes beneath it, which the ground connections at the ends of the branches must ensure. The packages' 9.5 nH in each driver's base circuit remains, and so does the need for the base stopper. JLCPCB's standard stack-up, with 0.21 mm of 7628 prepreg, suits the stage best: thinner prepregs lower the branches by at most 3.7 nH more and raise every capacitance by 1.5–2.2 times. The planes' capacitance is the price. Beneath the high-impedance node they would add 30.6 pF and push the slew rate below what a full-power 2 MHz sine needs, so the planes must be cut out beneath the node, which leaves the drivers' base circuits at 20 nH against 23 nH on two layers. Even the two-layer layout's node copper, estimated at up to 9.4 pF, exceeds the 6 pF of the compensation capacitors, which therefore become trims, to be fitted only if the built board's margin calls for them. Simulated with the boards' capacitances and without the compensation capacitors, design A keeps a phase margin of at least 61.6° for every load, but its slew rate, small-signal bandwidth and distortion at full power at 2 MHz become 1830–1840 V/µs, 9.6 MHz and 1.45 % on two layers and 1550 V/µs, 7.6 MHz and 1.97 % on the 7628 board with the cut-out, against 2250–2270 V/µs, 13.2 MHz and 0.48 % without board. The copper over-compensates the loop: it lowers the crossover in proportion to $1/C_{\mathrm{node}}$ but raises the output stage's pole in proportion to $C_{\mathrm{node}}$, and it raises the distortion because the VAS must deliver more current while the copper dilutes the junction capacitance whose distortion the VAS used to cancel. Raising the input pairs' transconductance alone, which a trimmer between each pair's emitters can set on a prototype, restores the 13.2 MHz bandwidth at no cost in power; scaling the whole front end and trimming its tail current also restores the slew rate, to 2430–2480 V/µs, and lowers the distortion to 0.27–0.29 %, for 2.4–4.0 W more at idle. Removing the ground beneath the node's traces roughly halves their capacitance on two layers with a cut-out 10 mm wide, and cuts it to 35–43 % on the 7628 board with L2 cut out over 3 mm. FastHenry confirms the closed form within 4–10 % on whole loops closed through the planes, and shows that a branch whose return does not flow in the planes beneath it keeps up to twice the closed form's value.

The cable to the load is part of the load (Section 5.18). Behind the 47 Ω series resistor, a cable of higher impedance has less capacitance per metre but more inductance, which resonates with a 300 pF load: a 93 Ω cable such as RG-62 does not peak up to about 1 m and has less than half the capacitance of RG-58, whereas 125 Ω and 185 Ω cables peak beyond 0.7 m and 0.5 m. Left unterminated, no cable of any length or impedance can make the amplifier oscillate, because its closed-loop output impedance plus the 47 Ω keeps a real part of at least 43.7 Ω at every frequency. A long cable instead overloads the amplifier where its input looks like a short (for RG-58 with 300 pF at full power and 2 MHz, between 4.3 m and 39 m), and a cable of higher impedance than 47 Ω rings with the load unless the series resistor is raised to match it, which then leaves the load only $1/(2\pi Z_0 C_L)$. The same holds for any passive load, a piezo's resonances and a series resistor at the load included; such a resistor removes the ringing but neither the overload at full power nor its own dissipation, and a piezo near its series resonance draws a current set by its motional resistance. Open balanced lines radiate only nanowatts to microwatts but peak beyond 0.17–0.34 m, a 100 Ω twinax charges about 100 pF/m per side in a bridge, and a driven triax guard hands the cable's charging current to a larger driver instead of removing it. The commercial amplifiers' documents count the cable as part of the load and ask for it to be short.

---

## 1. What a capacitive load demands

A capacitive load draws a current proportional to the rate of change of its voltage. That current sets the output transistors' size, the dissipation and, through the output stage's impedance, the stability of the feedback loop. The numbers below are the yardstick for everything that follows.

**Slew rate.** A sine wave of amplitude $V_p$ and frequency $f$ changes fastest at its zero crossings, where its rate of change is

$$
SR = 2\pi f V_p .
\tag{1}
$$

For $V_p$ = 100 V and $f$ = 2 MHz, this is $2\pi \times 2\times10^{6}\ \mathrm{Hz} \times 100\ \mathrm{V}$ = 1257 V/µs. An amplifier needs some headroom above this rate, because its distortion rises steeply as the signal approaches its slew limit (Section 5.3).

**Load current.** The current into a load capacitance $C_L$ is $C_L\,\mathrm{d}v/\mathrm{d}t$, and its peak value is

$$
I_p = 2\pi f C_L V_p .
\tag{2}
$$

For 300 pF, this is $2\pi \times 2\times10^{6} \times 300\times10^{-12} \times 100$ = 0.377 A, and the rms value is $I_p/\sqrt{2}$ = 0.267 A.

**Dissipation.** A capacitor absorbs no average power, so everything the supplies deliver is dissipated in the amplifier. In a class-B output stage on rails $\pm V_S$, each rail delivers current during the half cycle in which its transistor conducts, with an average value of $I_p/\pi$. The total dissipation is then

$$
P_{\mathrm{B}} = \frac{2}{\pi} V_S I_p ,
\tag{3}
$$

which for $V_S$ = 120 V and 300 pF is $0.637 \times 120\ \mathrm{V} \times 0.377\ \mathrm{A}$ = 28.8 W. The quiescent current of a class-AB stage adds to this, and the simulated designs draw 45.2–46.6 W in total under this condition (Table 5).

**Peak stress in one output transistor.** The current peaks at the zero crossing of the voltage, where the conducting transistor also has a large voltage across it. With the output at $V_p \sin\theta$ and the current at $I_p \cos\theta$, the upper transistor dissipates $(V_S - V_p\sin\theta)\,I_p\cos\theta$. Its maximum over the conducting half cycle is

$$
p_{\max} = I_p \max_\theta\left[(V_S - V_p \sin\theta)\cos\theta\right] = 1.228\, V_S I_p \quad (V_p/V_S = 100/120),
\tag{4}
$$

which a numerical search locates at $V_p\sin\theta$ = −46.8 V. At that instant, the transistor sees 166.8 V and carries 0.333 A, so $p_{\max}$ = 55.6 W for 300 pF. This is the number that matters for the safe operating area in Section 5.5.

*Table 1. Load current and class-B dissipation at ±100 V and 2 MHz on ±120 V rails, from Eqs. (2) and (3).*

| Load capacitance | Peak current $I_p$ | rms current | Class-B dissipation $P_\mathrm{B}$ |
|---|---|---|---|
| 100 pF (about 1 m of RG-58) | 0.126 A | 0.089 A | 9.6 W |
| 300 pF (the design load) | 0.377 A | 0.267 A | 28.8 W |
| 1 nF | 1.26 A | 0.89 A | 96 W |
| 10 nF | 12.6 A | 8.9 A | 960 W |

*How the numbers are derived.* For 1 nF, Eq. (2) gives $2\pi \times 2\times10^{6} \times 10^{-9} \times 100$ = 1.26 A, and Eq. (3) gives $0.637 \times 120 \times 1.26$ = 96 W. The coaxial cable counts as part of the load. Van Spengen's application note gives about 100 pF per metre for RG-58 ("High voltage amplifiers: how fast are they really?", v2.0, p. 3), and Fleming gives an inductance of 250 nH per metre for RG-58 (Rev. Sci. Instrum. 80, 104701 (2009), p. 104701-1). Section 5.18 works out what the cable's capacitance and inductance do behind the series resistor.

Table 1 shows why a linear amplifier is practical for loads of a few hundred picofarads at full swing and 2 MHz, but not for nanofarad loads. At 10 nF, a linear stage would turn about a kilowatt into heat, and only a switched-mode or resonant drive could do the job (Section 6.4).

**Series output resistor.** A resistor $R_S$ between the amplifier and the load keeps the load capacitance from destabilising the feedback loop (Section 5.1), but it forms a low-pass filter with the load:

$$
f_{RC} = \frac{1}{2\pi R_S C_L}, \qquad \frac{V_L}{V_{\mathrm{amp}}} = \frac{1}{\sqrt{1 + (f/f_{RC})^2}} .
\tag{5}
$$

Table 2 evaluates Eq. (5) for the 47 Ω of this note and benchmark 1's 200 Ω, each with 300 pF and with 1 nF.

*Table 2. The filter formed by the series resistor and the load, from Eq. (5).*

| Series resistor | Load | $f_{RC}$ | Loss at 2 MHz | Phase at 2 MHz |
|---|---|---|---|---|
| 200 Ω (benchmark 1) | 300 pF | 2.65 MHz | −1.95 dB | −37° |
| 200 Ω (benchmark 1) | 1 nF | 0.80 MHz | −8.6 dB | −68° |
| 47 Ω (this note) | 300 pF | 11.3 MHz | −0.13 dB | −10° |
| 47 Ω (this note) | 1 nF | 3.4 MHz | −1.3 dB | −31° |

*How the numbers are derived.* For 47 Ω and 300 pF, $f_{RC} = 1/(2\pi \times 47 \times 300\times10^{-12})$ = 11.3 MHz. At 2 MHz, $f/f_{RC}$ = 0.177, so the loss is $20\log_{10}(1/\sqrt{1.031})$ = −0.13 dB and the phase is $-\arctan(0.177)$ = −10°. The resistor also dissipates $I_{\mathrm{rms}}^2 R_S$ = $0.267^2 \times 47$ = 3.3 W at full drive into 300 pF.

---

## 2. What the commercial benchmarks' documents reveal

Two commercial amplifiers serve as benchmarks in this note:

- **Benchmark 1** is a laboratory amplifier for capacitive loads with a fixed gain of 40. It delivers ±130 V with DC–10 MHz of small-signal bandwidth (−3 dB, typical), 1400 V/µs of slew rate and 300 mA of continuous output current, through about 200 Ω of output resistance and with about 2.5 mV rms of noise. It is the target of this note's designs, and the rest of this section reads its documents.
- **Benchmark 2** is a two-channel piezo driver for laser locking, with modulation gains of 1 and 20. It delivers 0–200 V and ±200 mA with more than 1 MHz of small-signal bandwidth without load, through about 10 Ω or 45 Ω of output resistance in its two modes, and with noise below 450 µV rms from 1 Hz to 100 kHz; at the full range it is rated for 10–20 Hz. Section 2.1 compares it with benchmark 1 and design A.

Benchmark 1's maker publishes enough to reconstruct the architecture of its fast amplifiers, and that architecture explains both their strengths and the one place where a DIY design can do better.

**Benchmark 1's specification.** The amplifier delivers −130 V to +130 V with a fixed gain of 40. Its small-signal bandwidth is DC–10 MHz (−3 dB, typical), its slew rate is 1400 V/µs, and its continuous output current is 300 mA. The noise is about 2.5 mV rms, and the typical offset is ±100 mV. The input impedance is 50 Ω, and the output impedance is "approximately 200 Ω" (user manual, technical specifications, p. 6; data-sheet table, p. 2). The manual says that the output "has a series resistance of approximately 200 Ω" (p. 2) and that "the bandwidth of the amplifier is automatically reduced to ensure stability" with capacitive loads (p. 2).

**The 200 Ω explains the capacitive-load curves.** The data sheet's plot of gain against frequency for loads from 0 pF to 10 µF at 50 Vpp (p. 2, "Frequency response for different capacitive loads") shows the gain falling by 3 dB at about 0.8 MHz for 1 nF, 80 kHz for 10 nF, 8 kHz for 100 nF, 0.8 kHz for 1 µF and 80 Hz for 10 µF (values read off the plot). These are the corner frequencies that Eq. (5) gives with $R_S$ = 200 Ω: 796 kHz, 79.6 kHz, 7.96 kHz, 796 Hz and 80 Hz. Into 300 pF, the same resistor costs 1.95 dB in amplitude and 37° in phase at 2 MHz (Table 2), so benchmark 1 is not flat at 2 MHz into 300 pF even though its own bandwidth is 10 MHz.

**The output stage sits outside the loop.** Van Spengen's application note argues that capacitive loads destabilise amplifiers built like op amps, and that "only by placing the output stage outside the feedback loop (Fig. 8) in a high voltage amplifier design, this effect is circumvented" (p. 4). The note states that the maker's amplifier uses this configuration (p. 5). It also gives the figures for an earlier model: an output of 300 Vpp with a large-signal bandwidth of DC–5 MHz, a 300 mA current limit, and a slew of 240 V in 125 ns, or 1920 V/µs (Figs. 10 and 11, p. 6).

**An op amp in the signal path.** A low-noise precision op amp is the obvious choice for the input of such an amplifier, but when it sits in series with the signal, ahead of a stage with gain $G$, it limits the output slew rate to

$$
SR_{\mathrm{out}} \le G \cdot SR_{\mathrm{op}} .
\tag{6}
$$

The LT1028, a typical part of that kind, slews at 11 V/µs minimum and 15 V/µs typical, has a typical gain-bandwidth product of 75 MHz, and is specified as stable at a gain of −1, not as a unity-gain follower (Linear Technology LT1028/LT1128 data sheet, Rev. D, pp. 1 and 3). With $G$ = 40, Eq. (6) gives 440–600 V/µs. That slew rate supports full swing at 100 V only up to $440\text{–}600\ \mathrm{V/\mu s}/(2\pi \times 100\ \mathrm{V})$ = 0.70–0.95 MHz, and it lies well below benchmark 1's 1400 V/µs and the earlier model's 1920 V/µs. An op amp of that class can therefore serve a fast amplifier only at low frequency or DC, for example as a servo, not in series with the fast signal path. Section 5.6 confirms Eq. (6) in simulation.

**Published discrete designs.** Benchmark 1 is not the only proof that such amplifiers can be built from discrete silicon. Müller's electro-optic-modulator driver uses BF759/BF761 transistors (350 V, $f_T$ = 45 MHz, about 3.5 pF output capacitance) and has cascoded gain stages and complementary emitter-follower outputs. It reaches 2.0 MHz at 200 Vpp and 1.3 MHz at 500 Vpp into 100 pF (Rev. Sci. Instrum. 76, 084701 (2005), https://doi.org/10.1063/1.1988272; arXiv:physics/0506050, Fig. 1, Table I, pp. 2–3). Those transistors are out of production. The open ultrasound research scanners SARUS and ULA-OP 256 use linear transmitters, built from integrated amplifiers, that deliver up to 200 Vpp at 1–20 MHz and drive transducers rather than nanofarad stacks (Boni et al., IEEE Trans. Ultrason. Ferroelectr. Freq. Control 65, 1078 (2018), https://doi.org/10.1109/TUFFC.2018.2844560, Table I, p. 1080).

### 2.1 Benchmark 2, a piezo driver built for laser locking

Benchmark 2 shows what a driver built for a narrower task gains and gives up. Benchmark 1 and design A are wideband amplifiers over their whole output range, whereas benchmark 2 pairs a quiet, adjustable DC bias with a small, fast modulation for the piezoelectric actuators of laser frequency stabilisation. Set beside the two, it shows where a laser-locking driver beats design A, in small modulations of large loads, and where design A is far ahead, at large amplitude. The sources are its manual (revision of August 2025) and an application note from its maker on capacitive loads (March 2022).

**Its specification.** Each of its two channels delivers 0–200 V and ±200 mA and takes a modulation input of ±10 V. The modulation gain is either 1, which gives ±10 V around a bias set on the touch screen or over USB, or 20, which spans the whole 0–200 V; with a modulation applied, the output can reach −10 V. The small-signal bandwidth is above 1 MHz without load, and the large-signal bandwidth is above 10 Hz for loads below 0.5 µF. The manual does not recommend the amplifier where a large-signal bandwidth above 20 Hz is needed, large meaning an amplitude above 10 V. The voltage noise is below 450 µV rms from 1 Hz to 100 kHz (the manual's overview gives below 500 µV rms), and it is lower at a gain of 1 than at 20. The accuracy is better than 1 % and the drift is 0.2 mV/°C (manual). The largest load the maker lists is 1 µF (application note).

**Two modes of the output op amp.** The output op amp can run with its current unlimited, in a full-bandwidth mode, or throttled, in a current-limited mode (manual). The first gives more bandwidth but lets the op amp shut down thermally or distort when it is driven hard or into a large load, and the second prevents both at some cost in bandwidth. The maker recommends the full-bandwidth mode at the gain of 1, that is for modulations below 20 Vpp, and the current-limited mode at the gain of 20 (manual and application note).

**The output resistance behind the measured bandwidths.** The application note tabulates the −3 dB bandwidth in both modes for loads of 10 nF to 4.75 µF. A function generator drove the front-panel input with 1 Vpp throughout, so the output was 1 Vpp at the gain of 1, which the note calls the small signal, and 20 Vpp at the gain of 20, the large signal; the −3 dB points were taken where the output fell to 0.71 Vpp and 14.2 Vpp. In small signal the bandwidth falls as $1/C_L$, as the note itself states, which is the signature of a resistance in series with the load. Solving Eq. (5) for that resistance gives $R = 1/(2\pi f_{-3\,\mathrm{dB}} C_L)$. In the full-bandwidth mode at 10 nF, where the note gives 1.65 MHz, $R = 1/(2\pi \times 1.65\ \mathrm{MHz} \times 10\ \mathrm{nF})$ = 9.6 Ω, and in the current-limited mode at 10 nF, with 360 kHz, $R$ = 44.2 Ω. Over all the loads tested, the same calculation gives 8.3–10.4 Ω and 44.2–46.5 Ω (`scripts/benchmark2_comparison.py`). For small signals benchmark 2 therefore behaves as a source with about 10 Ω or about 45 Ω behind it. The second value is within 6 % of design A's 47 Ω, which is why the current-limited points lie on design A's curve in Figure 1a. The manual describes the front-panel input used for these measurements as meant mainly for monitoring, and as slower and noisier than the rear-panel modulation input, so the rear input may do somewhat better.

The manual itself gives about 200 kHz at 1 nF, without saying for which gain, mode or amplitude. That is below the application note's values at ten times the load, 360 kHz and 1.65 MHz at 10 nF, so the two documents cannot describe the same condition. Table 3 and Figure 1a list the manual's value separately and otherwise rely on the application note's measurements.

**At 20 Vpp, about 200 mA, and a collapse above 100 nF.** In the current-limited mode the 20 Vpp points from 10 nF to 95 nF repeat the small-signal ones within 2 % (358 kHz against 360 kHz at 10 nF, 35.5 kHz against 36 kHz at 95 nF), and the application note's plots mark them as plain −3 dB roll-off. Eq. (2) with the −3 dB amplitude $V_p$ = 7.1 V gives the current at those points: at 10 nF and 358 kHz, $I_p = 2\pi \times 358\ \mathrm{kHz} \times 10\ \mathrm{nF} \times 7.1\ \mathrm{V}$ = 160 mA, and over 10–95 nF it is 150–160 mA. At the corner of Eq. (5), a source with resistance $R$ delivers $V_p/(\sqrt{2}\, R)$ whatever the load, here $10\ \mathrm{V}/(\sqrt{2} \times 45\ \Omega)$ = 157 mA, which the ±200 mA rating covers. In the full-bandwidth mode, with about 9.5 Ω, the same corner would need about 0.75 A. The 20 Vpp points at 10, 20 and 50 nF (327, 178 and 76 kHz) end instead where the output op amp shut down thermally. The application note shows such a shutdown as a modulation that flickers, because the op amp switches off and on as it overheats; distortion, the other failure it reports, appears as clipping or as ripples on the output. By Eq. (2) the peak current at those points was 146–170 mA if the output had already fallen to 7.1 V, and 205–239 mA if it was still at 10 V, a range that brackets the rating. At 95 nF the full-bandwidth point falls to 890 Hz, which the note attributes to distortion. At 237 nF and 475 nF both modes reach only 25 Hz and 11 Hz, marked as −3 dB roll-off. Eq. (2) puts the current at those points at 0.26 mA and 0.23 mA, about a thousandth of the rating, so the current limit is not what stops them. The note gives no cause beyond saying that the circuit is not designed to modulate large loads quickly at high amplitude, and it advises against modulating with more than 20 Vpp faster than 20 Hz unless the load is very small.

**How large a modulation the full-bandwidth mode carries.** Behind a resistance $R$, a sine of amplitude $V_p$ at the amplifier drives the current $I = V_p/\sqrt{R^2 + (2\pi f C_L)^{-2}}$ into the load, which rises with frequency towards $V_p/R$. Setting $I$ equal to the rating $I_{max}$ = 0.2 A gives the frequency above which a modulation exceeds it, $f_I = 1/\left(2\pi C_L \sqrt{(V_p/I_{max})^2 - R^2}\right)$, which exists only for $V_p > R\, I_{max}$. In the full-bandwidth mode, with $R$ = 9.5 Ω, a modulation below $2 R I_{max}$ = 3.8 Vpp therefore never exceeds the rating at any frequency, one of 5.4 Vpp ($2\sqrt{2}\, R I_{max}$) reaches it at the RC corner, and a larger one reaches it below the corner. Into 100 nF, whose corner lies at 168 kHz, a 1 Vpp modulation draws at most 53 mA, whereas 10 Vpp reaches the rating at 69 kHz and 20 Vpp at 32 kHz. For the 20 Vpp tests the same formula gives 324, 162 and 65 kHz at 10, 20 and 50 nF, 1–15 % below the measured 327, 178 and 76 kHz at which the op amp shut down, so the full-bandwidth mode carries a sustained sine of about ±200 mA before it overheats (`scripts/benchmark2_comparison.py`). In the current-limited mode, with 45 Ω, the threshold $2 R I_{max}$ is 18 Vpp, so that mode carries almost the whole ±10 V range of the gain of 1 without exceeding the rating. The full-bandwidth mode is therefore a low-resistance source for small modulations of a few volts peak-to-peak, which is what a laser lock asks of it.

**The full range is rated for 10–20 Hz.** At the full 200 Vpp, the specification promises more than 10 Hz for loads below 0.5 µF and does not recommend more than 20 Hz, the band drawn in Figure 1b. The ±200 mA alone would allow far more: Eq. (2) with $V_p$ = 100 V gives $f = 0.2\ \mathrm{A}/(2\pi C_L \times 100\ \mathrm{V})$, which is 318 kHz at 1 nF, 31.8 kHz at 10 nF and 637 Hz at 0.5 µF, so the 20 Hz limit is not set by the output current. The documents do not show the circuit. Two statements in the manual, however, fit a ±10 V modulation stage in series with the high-voltage bias at the gain of 1: in that mode the hardware voltage limit does not cap the modulation, so the output can exceed a user-set limit by 10 V, and the output can swing to −10 V. Such an arrangement suits laser locking, where the bias is set once and the lock acts through small, fast corrections.

**Design A and benchmark 1 under the same conditions.** In Figure 1a, design A and benchmark 1 follow Eq. (5) with their output resistances, capped at their bandwidths without load, $f_{-3\,\mathrm{dB}} \approx \min(f_0, f_{RC})$, where $f_0$ is 13.2 MHz for design A and 10 MHz for benchmark 1, as in Table 5. Into 300 pF this gives 11.3 MHz for design A, against the 11.0 MHz simulated. A 20 Vpp sine follows the same curves. At its corner design A delivers $10\ \mathrm{V}/(\sqrt{2} \times 47\ \Omega)$ = 150 mA, well inside its limit of about 0.9 A, and the supervisor's estimate of Section 5.19 for a sine about 0 V, Eq. (122) with $V_{dc}$ = 0, is $\hat P_N = V_R I_p/\pi = 120\ \mathrm{V} \times 0.150\ \mathrm{A}/\pi$ = 5.7 W, below both threshold cases of Table 48. Benchmark 1's corner current is 35 mA against its 300 mA. At the full range, inserting Eq. (2) into the same estimate gives each output transistor $\hat P_N = 2 V_R f C_L V_p$. Holding it at the threshold $P_{th}$ gives the highest frequency of a sustained full-range sine, $f_{max} = P_{th}/(2 V_R C_L V_p)$, which Eq. (1) caps at $SR/(2\pi V_p) = 2200\ \mathrm{V/\mu s}/(2\pi \times 100\ \mathrm{V})$ = 3.50 MHz. At 10 nF with $P_{th}$ = 18.5 W, $f_{max} = 18.5\ \mathrm{W}/(2 \times 120\ \mathrm{V} \times 10\ \mathrm{nF} \times 100\ \mathrm{V})$ = 77.1 kHz, and with 24.5 W it is 102 kHz. Because the estimate reads high by $(R_S + R_O)\, I_p^2/4$ (Eq. (122)), the transistors dissipate less than the threshold at these frequencies. Benchmark 1's 300 mA of continuous current gives, through Eq. (2), $f = 0.3\ \mathrm{A}/(2\pi C_L \times 130\ \mathrm{V})$ = 36.7 kHz at 10 nF, and its slew rate caps it at $1400\ \mathrm{V/\mu s}/(2\pi \times 130\ \mathrm{V})$ = 1.71 MHz.

*Table 3. Benchmarks 1 and 2 against design A and against design A with a 10 Ω series resistor. Benchmark 1's figures come from its own documents (Section 2), benchmark 2's from its manual and its maker's application note, design A's from Table 5 and the calculations above (`scripts/benchmark2_comparison.py`), and the 10 Ω variants' from simulations with CC1 = CC2 = 3 pF and 5.6 pF (`scripts/low_rs_sim.py`), whose −3 dB frequencies are interpolated between sweep points. "Full bandwidth" and "current limited" are benchmark 2's two modes. The full-range figures, and the 10 Ω variants' 20 Vpp figures, hold the supervisor's estimate at the two threshold cases of Table 48 (18.5 W and 24.5 W).*

| | Benchmark 1 (Section 2) | Benchmark 2 (its documents) | Design A (simulated and calculated) | Design A with 10 Ω (simulated) |
|---|---|---|---|---|
| Built for | capacitive loads in general | piezo control in laser locking, two channels | capacitive loads in general | as design A |
| Output range | ±130 V | 0–200 V, down to −10 V with a modulation | ±100 V | ±100 V |
| Gain | 40 | 1 (±10 V around a set bias) or 20 (0–200 V) | 40 | 40 |
| Small-signal bandwidth, no load | DC–10 MHz typical | above 1 MHz | 13.2 MHz | as design A with 3 pF; 8.0 MHz with 5.6 pF (design A read the same way: 12.7 MHz) |
| Small-signal bandwidth into 1 nF | 0.8 MHz (data sheet's plot, 50 Vpp) | about 200 kHz (manual) | 3.39 MHz (Eq. (5)) | 11.7 MHz with 4.7 dB of peaking (3 pF); 10.4 MHz (5.6 pF) |
| Small-signal bandwidth into 10 nF | 80 kHz | 1.65 MHz full bandwidth, 360 kHz current limited | 339 kHz | 1.78 MHz (3 pF), 1.70 MHz (5.6 pF) |
| Small-signal bandwidth into 1 µF | 0.8 kHz | about 16 kHz full bandwidth, 3.5 kHz current limited (from 950 nF, as $1/C_L$) | 3.39 kHz | 15.9 kHz |
| Output resistance seen by the load | about 200 Ω | 8.3–10.4 Ω full bandwidth, 44.2–46.5 Ω current limited (Eq. (5)) | 47 Ω | 10 Ω |
| Phase margin, loads of 0 pF to 1 µF | — | — | 53.1–61.0° | 32.0–61.0°, lowest with 1 nF (3 pF); 53.2–71.5° (5.6 pF) |
| ±1 V step, largest overshoot, loads of 0 pF to 10 nF | — | — | 5.4 % | 29 % (3 pF); 8.4 % (5.6 pF) |
| Slew rate, ±100 V step, no load | 1400 V/µs | — | 2250–2270 V/µs | as design A (3 pF); 1675–1683 V/µs (5.6 pF) |
| Full-power 2 MHz sine into 300 pF | not reached: needs 0.38 A at ±100 V against its 300 mA | — | 98.3 V, 0.48 % THD | 99.8 V, 0.63 % (3 pF); 94.9 V, 1.90 % (5.6 pF) |
| Output current | 300 mA continuous | ±200 mA | limited at about 0.9–1.2 A peak | as design A |
| 20 Vpp bandwidth into 10, 95 and 237 nF | 79.6 kHz, 8.4 kHz and 3.4 kHz | 358 kHz, 35.5 kHz and 25 Hz current limited; 327 kHz, 890 Hz and 25 Hz full bandwidth | 339 kHz, 35.6 kHz and 14.3 kHz | 0.77–1.02 MHz, 81–108 kHz and 32.5–43 kHz (the supervisor's limit) |
| Sustained full-range sine | 260 Vpp: 367 kHz into 1 nF, 36.7 kHz into 10 nF, 0.37 kHz into 1 µF | 200 Vpp: above 10 Hz for loads below 0.5 µF, not recommended above 20 Hz | 200 Vpp: 0.77–1.02 MHz into 1 nF, 77–102 kHz into 10 nF, 0.77–1.02 kHz into 1 µF | as design A |
| Output noise | about 2.5 mV rms, band not stated | below 450 µV rms, 1 Hz–100 kHz | 54–91 µV rms, 1 Hz–100 kHz; 0.44 mV rms to 10 MHz | as design A (not simulated) |
| Accuracy, offset and drift | offset ±100 mV typical | accuracy better than 1 %, drift 0.2 mV/°C | offset 52 mV (1.6 mV with the servo) | as design A |
| Protection and control | survives a temporary short, according to its manual (Section 5.13) | user-set voltage limit, TTL input that switches the high voltage off, monitor output, internal sawtooth sweep, touch screen and USB | current limiter; the digital supervisor of Section 5.19 (dissipation and temperature), not yet built | as design A |

![Figure 1](figures/fig40_benchmark2.png)

*Figure 1. Benchmarks 1 and 2 against design A and against design A with a 10 Ω series resistor, as functions of the load capacitance (`scripts/benchmark2_comparison.py`, with the simulations of `scripts/low_rs_sim.py`). (a) The small-signal −3 dB bandwidth. Design A, design A with 10 Ω (purple) and benchmark 1 follow Eq. (5) with their output resistances, capped at their bandwidths without load; the circles are design A's simulated values (into 300 pF from Table 5, into 1 nF to 1 µF interpolated between sweep points), the purple triangles pointing down and the hexagons are those of design A with 10 Ω and CC1 = CC2 = 3 pF and 5.6 pF, the grey triangles are benchmark 1's −3 dB points read off its data sheet's plot at 50 Vpp, the squares and diamonds are benchmark 2's measurements at 1 Vpp in its two modes from its maker's application note, and the cross is the single value in its manual. (b) The large-signal bandwidth. The blue band is the highest frequency of a sustained ±100 V sine that holds design A's supervisor estimate (Eq. (122)) at the two threshold cases of Table 48, capped by the slew rate; the dash-dotted line is design A at 20 Vpp, which follows its small-signal curve; the purple band is design A with 10 Ω at 20 Vpp, the lower of its RC corner and the supervisor's limit for a sustained 20 Vpp sine at 18.5–24.5 W; the dashed line is benchmark 1 at its full 260 Vpp, limited by its 300 mA; the red band is benchmark 2's rating at 200 Vpp, more than 10 Hz and not recommended above 20 Hz for loads below 0.5 µF; and the markers are benchmark 2's 20 Vpp measurements from the application note. Of the full-bandwidth 20 Vpp points, those at 10–50 nF ended in the output op amp's thermal shutdown and the one at 95 nF in distortion; all other points are −3 dB roll-off.*

**Small modulations favour benchmark 2, large ones design A.** For small modulations into 10 nF and more, benchmark 2 in its full-bandwidth mode is the fastest of the three: 1.65 MHz into 10 nF, against 339 kHz for design A and 80 kHz for benchmark 1. Its advantage over design A, a factor of 4.8–4.9, holds to the largest loads tested, because it comes from the ratio of the resistances, about 10 Ω against 47 Ω. In its current-limited mode it matches design A within 6 %. Below a few nanofarads the order reverses: design A gives 3.39 MHz into 1 nF, whereas benchmark 2 is specified only above 1 MHz without load, and its manual gives about 200 kHz at 1 nF.

**Why design A is slower into large loads.** Above about 260 pF, where $1/(2\pi R_S C_L)$ falls below the 13.2 MHz of the amplifier itself, design A's small-signal bandwidth is the corner of its own 47 Ω with the load, a pole placed outside the loop on purpose. The factor of 4.8–4.9 that benchmark 2 gains in its full-bandwidth mode is the ratio of the resistances, 47 Ω against about 9.5 Ω, and not a faster amplifier: without load, design A's 13.2 MHz lies far above benchmark 2's specified 1 MHz. The resistor is there for the loop (Section 5.1). An output transistor with $R_S$ in its emitter reflects at most $1/(2\pi f_{T,\mathrm{out}} R_S)$ to the drivers, 56.0 pF for 47 Ω but 263 pF for 10 Ω with $f_{T,\mathrm{out}}$ = 60.5 MHz. With 10 nF behind 10 Ω, Eqs. (35) and (36) give $C_{\mathrm{eq}}$ = 277 pF and $f_{os}$ = 7.5 MHz instead of 116 pF and 17.8 MHz. With the rest of the loop as in Table E, the crossover then moves from 7.23 MHz to 6.06 MHz, the output stage's lag there grows from 22.1° to 39.1°, and the margin falls from 55.5° to about 40° (`scripts/benchmark2_comparison.py`; the same calculation reproduces Table E's crossovers and margins within 0.1°). For 300 pF and 1 nF, where Table E is 3–5° optimistic, Table 6 already shows peaking with 33 Ω, and the simulation below finds the worst load there. Matching benchmark 2 would therefore need faster output transistors, since the bound scales with $f_{T,\mathrm{out}} R_S$, a slower loop, or a separate low-voltage stage for small corrections, which is what benchmark 2's documents suggest it has. For the slower loop, the same pole plan finds that raising the node capacitance 1.40 times, by 5.4 pF, restores the margin of 55.5° with 10 nF; the slew rate falls with it, as $1/C_{\mathrm{node}}$ (Eq. (23)).

The resistor costs small-signal bandwidth only. At its corner design A drives $V_p/(\sqrt{2}\, R_S)$ into the load, and the supervisor's estimate $V_R I_p/\pi$ reaches the thresholds of 18.5 W and 24.5 W only at 64 Vpp and 85 Vpp (0.48 A and 0.64 A, inside the 0.9 A limit). Design A thus holds its lower corner up to 64–85 Vpp, whereas the full-bandwidth mode holds its higher corner only up to 5.4 Vpp. For a large stack, 47 Ω is also far above the damping optimum of Eq. (38): for the PC4QM of Section 5.16 ($C_0$ = 297 nF, $C_m$ = 353 nF, $f_r$ = 115 kHz), Eq. (38) gives 4.1 Ω, so benchmark 2's 10 Ω damps such a stack better, while design A's 47 Ω is close to the optimum for 1 nF piezos resonating at 2–5 MHz (80–32 Ω, Section 5.1).

**Design A with 10 Ω, simulated.** Two variants were simulated next to design A with the same settings (`scripts/low_rs_sim.py`): 10 Ω with design A's CC1 = CC2 = 3 pF, and 10 Ω with CC1 = CC2 = 5.6 pF, the E12 value nearest to the pole plan's 1.40 times (the node rises from 13.43 pF to 18.63 pF, 1.39 times). The −3 dB frequencies of these runs are interpolated between the sweep's points; read this way, the 13.2 MHz of Table 5, which is the first sweep point beyond −3 dB, becomes 12.7 MHz. With 3 pF, the simulation confirms the estimate for large loads, 41.1° with 10 nF against about 40°, but the worst load is 1 nF, where the margin falls to 32.0° and the gain margin to 8.1 dB, the response peaks by 4.7 dB, and a ±1 V step overshoots by 26–29 % (Table 3). With 5.6 pF, every load from 0 pF to 1 µF keeps at least 53.2° of margin (59.9° with 1 nF, 53.2° with 10 nF), the response no longer peaks, and the ±1 V step overshoots by at most 8.4 %. Into large loads both variants follow the 10 Ω corner: 1.70–1.78 MHz into 10 nF, 160 kHz into 100 nF and 15.9 kHz into 1 µF, against benchmark 2's 1.65 MHz at 10 nF, 161 kHz at 95 nF and 17.2 kHz at 950 nF. A 10 Ω design A therefore matches benchmark 2's full-bandwidth mode (Figure 1a).

The slower loop pays for this elsewhere. Without load, the bandwidth falls to 8.0 MHz and the slew rate to 1680 V/µs, still above the 1257 V/µs that a full-power 2 MHz sine needs (Eq. (1)). The full-power 2 MHz sine into 300 pF reaches only 94.9 V with 1.90 % distortion, against 98.3 V and 0.48 % for design A, and 99.8 V and 0.63 % for 10 Ω with 3 pF. The distortion rises as it did with the boards' copper in Section 5.17: the larger node needs more current from the VAS at the fundamental, which pushes the VAS beyond its class-A range, while the added linear capacitance dilutes the junction term that cancelled the VAS's third harmonic (Section 5.10). At 20 Vpp, a 10 Ω design A holds its corner only up to 13.7–18.1 Vpp, so the supervisor rather than the corner sets its sustained 20 Vpp sine: 0.77–1.02 MHz into 10 nF, 81–108 kHz into 95 nF and 32.5–43 kHz into 237 nF (Figure 1b), two to three times benchmark 2's best at 10 nF and more than a thousand times its 25 Hz at 237 nF. The two settings could be switched together, 47 Ω with 3 pF for the 2 MHz specification and 10 Ω with 5.6 pF for small, fast modulations of large stacks, much as benchmark 2 switches its output op amp between two modes; such a switch is not designed here (Section 7), and the 10 Ω setting would need the protection described next.

**A smaller series resistor weakens the protection.** Section 5.13 went the other way. It asked whether a larger $R_S$, 150–200 Ω, would let the output stage survive a short and full-scale steps into large capacitors without a shutdown, and it kept 47 Ω because 200 Ω breaks the 2 MHz specification, which leaves the protection to a shutdown, now the supervisor of Section 5.19. A 10 Ω resistor moves further from passive safety on every count (`scripts/benchmark2_comparison.py`, with the data of `scripts/short_circuit_numbers.py`). Behind 10 Ω, Eq. (54) puts the worst point at 5.45 A, far beyond the limiter, so the limiter rather than $R_S$ sets the stress of a short. By Eq. (53) that is 0.9–1.2 A at 107–110 V, or 99–128 W, against 69–75 W at 62–77 V behind 47 Ω: 5.3–6.6 times the MJE15034's DC line and 2.5–3.1 times even its 100 ms line, where 47 Ω stays at 0.73–0.96 times the 100 ms line. The limiter acts from a command of 7 V instead of 33 V, $R_S$ takes only 8–14 W of the fault instead of 38–68 W, and after full power the junction reaches 150 °C in 3.9–7.2 ms instead of 17–22 ms (Eq. (55)). The supervisor's first-order average trips sooner on the larger fault, after 0.05–0.09 ms with $\tau$ = 0.3 ms and 0.16–0.28 ms with $\tau$ = 1 ms (Eq. (56) with the thresholds of Table 48), so the energy per event stays at 6–8 mJ and 20–28 mJ, against 6–9 mJ and 21–30 mJ behind 47 Ω. What is lost is the margin behind it: behind 47 Ω the data sheet still covers a short for about 100 ms with a cold case, whereas behind 10 Ω it does not. Full-scale steps into large capacitors suffer most. By Eq. (57), at the 1.2 A limit the transistor now starts at 207 V and 248 W instead of 162 V and 195 W, and the limit lasts 157 µs instead of 120 µs per microfarad. At 207 V the MJE15034's lines allow 0.041 A (DC) and 0.063 A (100 ms), about half of their values at 162 V. That voltage also lies beyond the 165–200 V up to which the sister parts of Table 21 show no second-breakdown limit at 0.1 ms, so the reasoning that made steps into 100 nF very probably safe no longer covers them. Even the specified ±100 V step into 300 pF passes 0.66 A at 213 V instead of 188 V, for less than 0.1 µs. A 10 Ω setting therefore needs the supervisor fitted and its second-breakdown rule re-examined above 200 V, together with a reduced amplitude for steps into large capacitors or the MOSFET pair, which has no second breakdown (Section 6.2). In simulation, design A's limiter holds a DC short at 0.68–0.77 A rather than 0.9–1.2 A, which lowers these figures to 76–85 W behind 10 Ω and 61.5–62.6 W behind 47 Ω, and behind 10 Ω it breaks into bursts at about 23 MHz in a sustained short, which 220 pF across each limiter's base resistor removes. A delayed fold-back limit holds the short at 22–26 W behind 10 Ω and at 19–25 W behind 47 Ω (Section 5.13).

At 20 Vpp, benchmark 2 in either mode and design A stay within about 12 % of each other up to 50–95 nF (Figure 1b). Above that benchmark 2 falls to 25 Hz at 237 nF, where design A still gives 14.3 kHz, 570 times more.

At the full range the difference grows to two to five orders of magnitude. Design A's threshold allows a sustained ±100 V sine of 0.77–1.02 MHz into 1 nF, 77–102 kHz into 10 nF and 1.5–2.0 kHz into 0.5 µF, that is $3.9 \times 10^4$ to $1.0 \times 10^5$, $3.9 \times 10^3$ to $1.0 \times 10^4$ and 77 to 204 times benchmark 2's rated 10–20 Hz (the lower threshold against 20 Hz, the higher against 10 Hz). Benchmark 1, held back by its 300 mA, stays a factor of 2.0–2.8 below design A at every load.

Benchmark 2's noise limit, below 450 µV rms from 1 Hz to 100 kHz, is the specification of a finished product. Over the same band design A's simulated noise is 54–91 µV rms, from $v_n^2 = G^2\left[S_w\,(f_2 - f_1) + A_\gamma \ln(f_2/f_1)\right]$ with the gain $G$ = 40, the input-referred white density $S_w$ = 1.25 × 10⁻¹⁷ V²/Hz (3.5 nV/√Hz, Section 5.16), $f_1$ = 1 Hz and $f_2$ = 100 kHz, and the input-referred 1/f coefficients $A_\gamma$ of Section 5.16 for the two slopes of Eq. (77), 5.07 × 10⁻¹⁴ V² and 3.44 × 10⁻¹³ V². The white part alone is $40 \times 3.53\ \mathrm{nV/\sqrt{Hz}} \times \sqrt{10^5\ \mathrm{Hz}}$ = 44.7 µV rms, and the 1/f part adds 30.6 µV or 79.6 µV in quadrature. That is five to eight times below benchmark 2's limit, but it is a simulation of the circuit alone, without the supplies, references and layout of a built amplifier (Sections 3.2 and 5.16), and benchmark 1's 2.5 mV rms comes without a stated band.

Benchmark 2 also does several things that design A, a bare amplifier, does not. It has two channels, an internal sawtooth sweep of up to 30 Hz and 200 V, a user-set voltage limit, a TTL input that switches the high voltage off, a monitor output at 0.05 times the output voltage, and control by touch screen or USB (manual). The voltage limit and the switch-off input are protections of the kind that Section 5.19 plans. Its supervisor watches the dissipation and the temperature but not the output voltage, so a limit for a piezo's rating would need either a clamp in the signal path or a voltage threshold in the supervisor's firmware.

The two benchmarks and design A are therefore built for different work. Benchmark 2 serves small, fast corrections around a quiet bias, where its low output resistance makes it faster than design A. Design A serves large, fast excursions, where it is two to five orders of magnitude faster than benchmark 2's rating and two to three times faster than benchmark 1.

---

## 3. The two designs

This section explains how the amplifiers work, why each block has the form it has, and how every part value is derived. The values matter because the slew rate, the phase margin, the bias and the current limit each depend on two or three parts that cannot be chosen independently. Both designs share the rails, the output stage and the output network (Figure 2), so the comparison between them isolates the front end. Design A's front end is shown in Figure 3, and design B's in Figure 4. For every part, the section also gives the type and rating that it needs in a build, and Section 3.6 lists what must be adjusted in each built amplifier.

The netlists are in `netlists/`, each with a comment block that names every part, and every drawing is checked part by part and net by net against its netlist (`scripts/make_schematics.py`). The transistors Q5–Q16 in the figures appear as XQ5–XQ16 in the netlists, where the vendor models are wrapped as subcircuits. Off-sheet connectors labelled with the netlist's node names (bp, bn, outi, d1, d2) join the sheets. The bias references (+6 V, −6 V, +114 V, −114 V, +10 V, −10 V) are ideal sources in the simulations, as drawn, and Section 3.2 explains how a build would make them.

**Three stages and one loop.** Each design is a three-stage feedback amplifier, the arrangement used in most op amps and power amplifiers. The input stage compares the input with the output divided by 40 and turns the difference into a current. That current charges the high-impedance node (bp and bn, the two ends of the bias spreader), whose capacitance integrates it. The node therefore carries the full ±100 V swing and sets the loop's dominant pole. The output stage is a unity-gain current amplifier that copies the node voltage onto the load without loading the node. This division of labour gives the loop one dominant pole at the node and puts every other pole, those of the input and output stages, far above the crossover. That separation is what makes the stability predictable. Section 3.5 places each pole and explains where the crossover sits and why. The node's capacitance and the largest current that the input stage can push into it then set the slew rate (Eq. (23)).

**Why the front end is balanced.** Design A's front end is complementary: an NPN input pair drives a PNP voltage-amplification (VAS) transistor from the positive rail, and a mirror-image PNP pair drives an NPN VAS transistor from the negative rail. There are four reasons for this symmetry.

1. *Equal slewing in both directions at low idle current.* A full-power 2 MHz sine wave needs 1257 V/µs on both edges (Eq. (1)). In the complementary arrangement, both VAS transistors are active. On a rising edge, Q9's current rises from its idle value of 7.0 mA towards 34 mA (Eq. (19)) while Q10's current falls, and on a falling edge the roles swap. The simulated slew rate is 2250 V/µs on rising edges and 2280 V/µs on falling edges (Table 5). A single VAS transistor with a current-source load could charge the node with its full current in one direction, but in the other direction only with the source's fixed current. That fixed current would have to equal the peak charging current, about 32 mA at 2280 V/µs and 14 pF (Eq. (23)), and it would flow even at idle. Each high-voltage cascode would then dissipate about 32 mA × 114 V = 3.6 W instead of 7 mA × 114 V = 0.8 W.
2. *Cancellation.* The two halves are mirror images, so their even-order nonlinearities (the curvature of each transistor's exponential characteristic) cancel to first order.
3. *Input bias current.* The NPN pair's base currents flow into the inputs and the PNP pair's base currents flow out. The net input bias current is therefore their difference, and so is the offset that it develops across the source and $R_F \parallel R_G$.
4. *A symmetric DC point.* The output idles near 0 V without a level-shifting stage, and clipping and overload recovery are symmetric.

The cost of this symmetry is twice as many input transistors, two tail current sources and four bias references. Design B's current-feedback front end is complementary for the same reasons and achieves the symmetry through its diamond buffer and two current mirrors.

### 3.1 The output stage both designs share

![Figure 2](figures/schematic_output_stage.png)

*Figure 2. The output stage shared by designs A, B and C. It consists of the bias spreader (QB, RB1, RB2, CB), the drivers (Q13, Q14) and the link between their emitters (RD, the speed-up capacitor CDD, and the clamp QC with RCA and RCB), the output pair (Q15, Q16) with its emitter resistors, the current limiters (QL1, QL2), the series resistor RS and the 300 pF design load. Nodes bp and bn come from the front end (Figure 3, 4, 19 or 20), and outi returns to the feedback resistor RF. RB1 sets the idle current; its value is 2742 Ω in design A, 2740 Ω in A1, 2752 Ω in A2, 2827 Ω in design B, 2792 Ω in the bridges of Section 5.9, and 2782 Ω and 2746 Ω in designs C1 and C2 (Section 5.10). Design A2 replaces Q13, Q14, RD and CDD with those of Figure 13 and keeps the clamp. Figure 54 shows the version with MOSFET outputs (Section 6.2).*

The output stage of Figure 2 runs from ±120 V rails, which leave about 15 V of headroom beyond the ±100 V output and the drop in the output network. The input stages run from separate ±12 V rails. Each transistor of the output pair then sees up to 120 V + 107 V = 227 V, the span between its own rail and the far end of the swing, and this calls for 350 V parts. That rules out the 230 V 2SC5200/2SA1943 and makes the 250 V MJE15032/MJE15033 marginal. The MJE15032/MJE15033 are also slower: their models give 28–29 MHz at 0.5 A, against 43–72 MHz for the MJE15034/MJE15035 (Table 4). The MJE15034/MJE15035 are rated 350 V, 4 A and 50 W, with $f_T$ ≥ 30 MHz at 0.5 A and 10 V (onsemi data sheet, pp. 1–2). The drivers are the KSC3503/KSA1381, rated 300 V, 100 mA and 7 W in TO-126, with $f_T$ = 150 MHz typical and $C_{ob}$ = 2.6/3.1 pF typical at 30 V (onsemi data sheets, pp. 1–2 of each). Both driver types are discontinued, and Section 5.7 tests substitutes that are still in production.

**Why two followers.** Each half of the output stage has two emitter followers in cascade, a driver and an output transistor, because a single follower would load the node too heavily. The node can supply only the VAS current, a few tens of milliamperes, while the load draws up to 0.38 A into 300 pF (Eq. (2)) and 1.26 A into 1 nF. A single follower would draw the output transistor's base current from the node and would add the transistor's collector capacitance to the node's 14 pF. That capacitance is 40–60 pF at 30 V (Table 4), or 29–34 pF at the idle point (Section 3.5). The node would then hold about 72 pF instead of 13.4 pF, which by Eq. (23) would cut the slew rate by a factor of about five. A driver between the node and the output transistor divides the base current by the driver's current gain and keeps the output transistors' capacitance off the node. What still reaches the node through the drivers is a phase lag, which Section 3.5 accounts for (Eq. (36)).

**The bias spreader.** QB with RB1 and RB2 is a $V_{BE}$ multiplier. It holds bp and bn apart by

$$
V_{BB} = \left(1 + \frac{R_{B1}}{R_{B2}}\right) V_{BE,\mathrm{QB}} ,
\tag{7}
$$

which covers the four base-emitter junctions of the drivers and the output pair, plus the drop across the two emitter resistors. With $R_{B1}$ = 2742 Ω, $R_{B2}$ = 1 kΩ and the simulated $V_{BE,\mathrm{QB}}$ = 0.703 V, Eq. (7) gives $3.742 \times 0.703\ \mathrm{V}$ = 2.63 V, against the simulated 2.68 V. The difference comes from QB's base current, which flows in $R_{B1}$ on top of the chain current. $R_{B1}$ carries 0.723 mA and $R_{B2}$ carries 0.703 mA, and the 0.020 mA difference drops 55 mV across 2742 Ω.

The spreader voltage sets the output pair's idle current of 50 mA, which keeps both output transistors conducting while the load current passes through zero. This avoids crossover distortion and holds their $f_T$ near its maximum (49 MHz at 50 mA, Table 4). How finely $R_{B1}$ must be set follows from the junctions' exponential law. A change $\Delta V_{BB}$ falls across the two output junctions and the two emitter resistors, so

$$
\frac{\Delta I_q}{I_q} \approx \frac{\Delta V_{BB}}{2 V_T + 2 I_q R_O} ,
\tag{8}
$$

where $I_q$ is the output pair's idle current, $V_T$ = 25.9 mV is the thermal voltage and $R_O$ = 1 Ω is the resistance of each emitter resistor. A 1 % change of $R_{B1}$ changes $V_{BB}$ by $2.742 \times 0.703\ \mathrm{V} \times 0.01$ = 19.3 mV, but the output pair does not receive all of it. A higher voltage across the link between the drivers' emitters raises the drivers' current through $R_D$ and through the clamp described below, so the drivers' two base-emitter junctions take a share. The part that reaches the link is

$$
\frac{\Delta V_{\mathrm{link}}}{\Delta V_{BB}} = \left[1 + \frac{2V_T}{I_{\mathrm{drv}}}\left(\frac{1}{R_D} + \frac{I_{C}}{n_C V_T}\right)\right]^{-1} ,
\tag{9}
$$

where $I_{\mathrm{drv}}$ = 24.5 mA is the drivers' standing current, $I_C$ = 5.0 mA is the clamp transistor's collector current and $n_C$ = 1.82 is the clamp's multiplication factor (Eq. (15)). With $1/R_D$ = 14.7 mS and $I_C/(n_C V_T)$ = 5.0 mA / 47 mV = 106 mS, Eq. (9) gives $1/(1 + 51.7\ \mathrm{mV} \times 121\ \mathrm{mS}/24.5\ \mathrm{mA})$ = 0.80. The link therefore moves by 15.4 mV, and Eq. (8) gives $15.4\ \mathrm{mV}/(51.7 + 100)\ \mathrm{mV}$ = 10.1 % of the idle current, against 10.5 % in simulation (55.3 mA with $R_{B1}$ 1 % higher). In a build, $R_{B1}$ is therefore a trimmer, set for 50 mA. In the simulations, its value was found by bisection for 50 mA in each design. Section 5.19 considers 30 mA, which keeps a DC output held at +100 V within the output transistors' DC safe operating area up to a 60 °C case.

$R_{B2}$ = 1 kΩ sets the chain current, $V_{BE}/R_{B2}$ = 0.70 mA, which is a tenth of the 7 mA that the voltage amplifier supplies. QB therefore keeps about 6 mA and with it a low incremental resistance. QB's base current, about 0.02 mA, then shifts $V_{BB}$ by the 55 mV found above, which the trim absorbs. Any value from about 470 Ω to 2.2 kΩ would do, with $R_{B1}$ scaled to keep the ratio.

**The spreader's capacitor.** CB = 10 nF holds $V_{BB}$ while the two VAS currents differ during slewing. On each edge the spreader must pass the current that charges the half of the node that the active VAS transistor does not drive. On a rising edge Q9 charges bp, and bn rises only because the spreader carries current from bp into bn's capacitance, which is about half of the 14 pF node. On a falling edge the roles reverse. At the steepest point of a full-power 2 MHz sine this current is about 7 pF × 1257 V/µs = 8.8 mA, and on a full step it is 7 pF × 2280 V/µs = 16 mA. Both exceed the spreader's standing current of 6.9 mA, which is the 7.0 mA from Q9 less the base current of the driver Q13.

QB, as an active device, takes the excess with a logarithmic rise of $V_{BB}$, $(1 + R_{B1}/R_{B2})\,V_T \ln(I/I_0)$, where $I_0$ = 6.1 mA is QB's own share at idle. If QB carried all of the excess, this rise would be about 30 mV on the sine and 90 mV on the step. CB, however, carries part of it during the edge: its impedance is 8 Ω at 2 MHz, against QB's incremental resistance of $3.742 \times 25.9\ \mathrm{mV}/6.1\ \mathrm{mA}$ = 16 Ω. These excursions fall on the edges, where one output transistor carries the load and the drop across its emitter resistor holds the other off, so they move the bias little. No average shift builds up either, because QB, unlike a resistor, carries a larger average current with a negligible rise of its voltage. CB is therefore not critical: any value from 10 nF to 100 nF will do, with any dielectric, because CB sees only the 2.7 V of $V_{BB}$ (9.8 V with the MOSFET pair of Section 6.2).

**Temperature, and where QB sits.** QB is mounted on the output transistors' heat sink, so that $V_{BB}$ falls as the heat sink warms. It falls by $(1 + R_{B1}/R_{B2}) \times 2\ \mathrm{mV/K}$ = 7.5 mV/K, close to the 8 mV/K by which the four junctions it spans fall when they share its temperature. This arrangement does not track three effects, and the simulations, which run at a uniform 27 °C, contain none of them.

- *The output transistors' junctions run above their case.* At full power into 300 pF the two output transistors dissipate 14.4 W and 12.8 W (Table A). With the MJE15034's 2.5 K/W from junction to case (data sheet, p. 2), the hotter junction runs 36 K above its case, and the estimate below takes 36 K for both. Their base-emitter voltages then fall by $2 \times 2\ \mathrm{mV/K} \times 36\ \mathrm{K}$ = 144 mV more than QB compensates, and the current that flows while both conduct roughly doubles, from 50 mA to about 100 mA, until the junctions cool.
- *The drivers heat themselves.* The KSC3503 is rated 7 W at a 25 °C case and a 150 °C junction (data sheet, p. 1), which corresponds to 17.9 K/W from junction to case. Its 2.9 W at idle puts the junction 52 K above its case, and the 4.3 W at full drive puts it 78 K above. Going from idle to full drive therefore warms the two drivers' junctions by about 25 K and lowers their base-emitter voltages by $2 \times 2\ \mathrm{mV/K} \times 25\ \mathrm{K}$ = 100 mV. With $V_{BB}$ fixed, that voltage appears across the link. The clamp takes up about a quarter of it by drawing more current through the drivers, so the link rises by about 70 mV and the output pair's crossover current rises by about half.
- *The output pair's own thermal loop.* At idle, a rise of the output junctions above the heat sink raises the idle current, which raises their dissipation and hence their temperature further. The gain of this loop is

$$
G_{\mathrm{th}} = \frac{2\,\lvert \mathrm{d}V_{BE}/\mathrm{d}T\rvert}{2V_T/I_q + 2R_O}\, V_{CE}\, \theta_{JS} ,
\tag{10}
$$

where $V_{CE}$ ≈ 120 V is each output transistor's collector-emitter voltage at idle and $\theta_{JS}$ ≈ 3 K/W is its thermal resistance from junction to heat sink, 2.5 K/W to the case plus about 0.5 K/W for the insulating pad. With $R_O$ = 1 Ω, Eq. (10) gives $4\ \mathrm{mV/K}/(1.03 + 2)\ \Omega \times 120\ \mathrm{V} \times 3\ \mathrm{K/W}$ = 0.47, and the loop is stable. Without the emitter resistors the loop gain would be 1.4, and the idle current would run away through the rise of the junctions above the heat sink alone. Thermal stability is thus the second reason for $R_O$, besides the current limit described below.

These thermal effects, which the simulations do not contain, decide a built amplifier's bias more than anything the simulations show, and they set four rules.

- QB sits on the heat sink between the output transistors.
- The drivers sit on the same heat sink, which their TO-126 tabs allow because their collectors are at the rails.
- $R_{B1}$ is set after the amplifier has warmed up at idle.
- QB must add no capacitance to the node. Its collector and emitter are bp and bn, so a package whose metal tab faced the grounded heat sink across an insulating pad would add tens of picofarads there and cut the slew rate several-fold (Eq. (23)). A TO-92 or SOT-23 part held against the heat sink by a clip or adhesive adds well under 1 pF.

**Why both ends of the spreader are driven.** The upper half of the output stage (Q13 into Q15) is driven from bp and the lower half (Q14 into Q16) from bn. The spreader holds the two nodes $V_{BB}$ = 2.68 V apart (the simulated value; Eq. (7) gives 2.63 V), so that both halves conduct at idle. Every class-AB stage has two such drive points, and the signal on them is the same: bp and bn move together and differ only by the bias, which QB holds at DC and CB at signal frequencies. The drive is therefore push-pull, not differential, and the remaining choice is whether to drive one end and feed the other from a fixed current source, or to drive both. Design A drives both. Q9 pushes current into bp from the positive rail and Q10 pulls current out of bn towards the negative rail, each controlled by its own half of the input stage (Figure 3). Design B does the same with its two current mirrors (Figure 4), design C1 with two mirrors fed by the op amp's supply currents, and design C2 with design A's two VAS halves (Section 5.10).

Three of the reasons given in Section 3 for the balanced front end act through this choice. First, a fixed source could charge the node only with its standing current, so to slew 2280 V/µs in its direction it would have to carry about 32 mA at idle, and each 300 V cascode would then dissipate 3.6 W instead of 0.8 W. Second, the node current is the difference of two mirror-image currents, so their even-order curvature cancels to first order. This matters because at 4 MHz, the second harmonic of a 2 MHz signal, the loop gain is only about $|T| \approx f_c/f$ = $7.2\ \mathrm{MHz}/4\ \mathrm{MHz}$ = 1.8 (Section 3.5), so feedback reduces an open-loop second harmonic only about twofold. Third, both edges see the same available current and the same node, so the slew rate is the same in both directions (2250 and 2280 V/µs), and clipping and recovery are symmetric. A capacitive load needs this symmetry most, because its current reverses every half cycle and peaks at the zero crossing (Eq. (2)), so neither direction may be the weak one. The cost of driving both ends is the doubled front end listed in Section 3.

**The drivers and the link between their emitters.** The drivers Q13 and Q14 are emitter followers that divide the output transistors' base current by their own current gain and keep the output transistors' capacitance off the node, as described above. Their emitters, d1 and d2, are joined by a link of three parts in parallel: the resistor $R_D$, the capacitor CDD, and a clamp formed by QC with $R_{CA}$ and $R_{CB}$. The link sets the drivers' standing current, and it carries the charge that the output transistors' collector-base capacitance needs on every edge. Both jobs follow from one fact: each driver is a follower that can drive its node in one direction only. Q13 can only push current into d1, and Q14 can only pull current out of d2.

*$R_D$ and the standing current.* At idle the voltage across the link is the sum of the drops across the output pair's junctions and emitter resistors, so $R_D$ carries

$$
I_{R_D} = \frac{V_{BE,15} + V_{EB,16} + 2 I_q R_O}{R_D} .
\tag{11}
$$

The two junctions drop 0.559 V and 0.625 V in simulation (the PNP's drop is higher at the same current), and the two emitter resistors drop $2 \times 50\ \mathrm{mA} \times 1\ \Omega$ = 0.10 V. The link therefore holds 1.284 V, and Eq. (11) gives $1.284\ \mathrm{V}/68\ \Omega$ = 18.9 mA, which is the simulated value. The clamp adds its own 5.0 mA and the 0.70 mA of its divider, so each driver carries 24.5 mA at idle and dissipates about 24.5 mA × 120 V = 2.9 W.

*The charge the link must carry.* On a rising edge, Q16's base (d2) must rise with the output. The transistor's collector sits on the −120 V rail, so its collector-base capacitance must be charged from d2. Q14 cannot supply that current, so it must come either from d1 through the link or from Q16's own emitter-base junction, and the latter would turn Q16 on while Q15 drives the load. On a falling edge, Q15's collector-base capacitance pushes charge into d1. Q13 cannot sink it, so the link must carry it to d2, where Q14 removes it. The link therefore carries charge from d1 to d2 on both edges. Over one period it carries the charge that each of the two capacitances takes over the full swing,

$$
Q_{cb} = \int_{V_1}^{V_2} \frac{C_{JC}\,\mathrm{d}V}{\left(1 + V/V_{JC}\right)^{M_{JC}}} = \frac{C_{JC} V_{JC}}{1 - M_{JC}} \left[\left(1 + \frac{V}{V_{JC}}\right)^{1 - M_{JC}}\right]_{V_1}^{V_2} ,
\tag{12}
$$

where $C_{JC}$, $V_{JC}$ and $M_{JC}$ are the junction parameters of the transistor's model card and $V_1$ and $V_2$ are the smallest and largest collector-base voltages, 19.5 V and 219 V for ±100 V at the output on ±120 V rails. The MJE15034 card (104.5 pF, 0.442 V, 0.23) gives 6.0 nC, and the MJE15035 card (158.9 pF, 0.400 V, 0.23) gives 8.9 nC. The link's average current must therefore be at least

$$
\bar I_{\mathrm{link}} = (Q_{cb,15} + Q_{cb,16})\, f ,
\tag{13}
$$

that is, 15.0 nC × 2 MHz = 29.9 mA at full swing and 2 MHz, and 15.0 mA at 1 MHz. A capacitor carries no average current, so in steady state this current must flow through $R_D$, through the clamp, or through the output transistors' own junctions, and the last path means cross-conduction. $R_D$ alone carries 18.9 mA, and it would carry the 29.9 mA at the idle voltage only if

$$
R_D \le \frac{V_{\mathrm{link}}}{(Q_{cb,15} + Q_{cb,16})\, f} ,
\tag{14}
$$

that is, 1.284 V / 29.9 mA = 43 Ω. With 68 Ω alone, the shortfall of 11 mA charges CDD until the voltage across the link has risen far enough for $R_D$ and the output pair's base currents to carry it. In simulation the link then rises from 1.28 V to 2.05–2.10 V within about 300 µs, and both output transistors carry about 0.3 A at once (Section 5.2). A lower $R_D$ would meet Eq. (14), but at 33 Ω each driver would carry 38.9 mA and dissipate 4.6 W at idle and 4.9–5.2 W at full drive, which with 17.9 K/W puts its junction about 90 K above its case. The clamp provides the same charge transfer for a fraction of that heat.

*The clamp.* QC is a $V_{BE}$ multiplier like QB, connected across the link. It conducts

$$
I_C = I_{C0} \exp\left(\frac{V_{\mathrm{link}} - V_{\mathrm{link},0}}{n_C V_T}\right) , \qquad n_C = 1 + \frac{R_{CA}}{R_{CB}} ,
\tag{15}
$$

where $I_{C0}$ is its current at the idle voltage $V_{\mathrm{link},0}$ = 1.284 V. With $R_{CA}$ = 820 Ω and $R_{CB}$ = 1 kΩ, the multiplication factor is $n_C$ = 1.82, so QC's base-emitter voltage is $(1.284\ \mathrm{V} - 0.014\ \mathrm{V})/1.82$ = 0.698 V. The 14 mV subtracted here is the drop that its base current causes across $R_{CA}$. At that voltage the simulated QC conducts 5.0 mA. Its current grows e-fold for every $n_C V_T$ = 47 mV that the link rises.

At full power the clamp must carry the 11 mA that $R_D$ cannot. A first estimate from Eq. (15), $47\ \mathrm{mV} \times \ln(16\ \mathrm{mA}/5\ \mathrm{mA})$ = 55 mV, is close to the simulated rise of 65–71 mV, which settles within about 20 µs (Section 5.2). The two output transistors then dissipate 14.4 W and 12.8 W into 300 pF at 2 MHz, and each driver dissipates 4.3–4.4 W. The idle current of 5 mA is a compromise: a lower one would let the link rise further at full power, and a higher one adds 0.6 W of driver heat at idle for each 5 mA.

Three details make the clamp work in a build. First, QC sits on the output transistors' heat sink, so that its threshold, which falls by $n_C \times 2\ \mathrm{mV/K}$ = 3.6 mV/K, follows that of the link, which falls by about 4 mV/K at constant current. Second, $R_{CA}$ is trimmed after $R_{B1}$, because the clamp's idle current depends exponentially on QC's base-emitter voltage: a 1 % change of $R_{CA}$ moves it by 12 %, and the usual spread of a few tens of millivolts between parts moves it by a factor of two or more. The trim can be set by measuring a driver's current, 24.5 mA, through a small resistor in its collector. Third, QC can be any small-signal NPN transistor, because it sees only 1.3 V and carries at most a few tens of milliamperes. Unlike QB, it may have a metal tab, because d1 and d2 are driven by the followers, and capacitance there does not load the node.

*CDD.* The clamp and $R_D$ carry the link's average current, and CDD carries the part that changes within each period. At the zero crossing the link must deliver $C_{cb}\,\mathrm{d}v/\mathrm{d}t$. With the cards' capacitances at the idle point, this is 28.8 pF × 1257 V/µs = 36 mA for Q15 and 42.8 pF × 1257 V/µs = 54 mA for Q16. The steady paths deliver close to the 29.9 mA average, so CDD supplies the difference from its charge and takes it back later in the period. Within an edge, the charge it trades is about $0.42\,\bar C_{cb} V_p$ plus half the difference between the two transistors' charges, where $\bar C_{cb}$ = 44.7 pF is Q16's capacitance averaged over the swing and $V_p$ = 100 V is the amplitude. That gives a ripple across the link of

$$
\Delta V_{\mathrm{link,pp}} \approx \frac{0.42\,\bar C_{cb} V_p + \tfrac12 \lvert Q_{cb,16} - Q_{cb,15}\rvert}{C_{DD}} = \frac{1.9\ \mathrm{nC} + 1.5\ \mathrm{nC}}{C_{DD}} ,
\tag{16}
$$

which is 3.3 mV peak to peak with 1 µF, against the simulated 2.7–3.1 mV, and 33 mV with 100 nF. By Eq. (8) the 3.3 mV moves the idle current by ±1 %, and 33 mV would move it by ±11 %. The factor 0.42 follows from the shape of the edge. The link must deliver a current proportional to $\lvert\cos\theta\rvert$ while the steady paths deliver its average, $2/\pi$ of the peak, so the charge in between reaches $\pm(\sin\theta - 2\theta/\pi)$ = ±0.21 of $\bar C_{cb} V_p$ at the phase where $\cos\theta = 2/\pi$.

Without CDD the clamp must deliver the edge current itself, and the link swings by 0.31–0.33 V in every period. The stage still settles, but without load both output transistors then carry up to 221 mA at once. Into 300 pF one output transistor dissipates 1.7 W more, and the distortion at 2 MHz rises from 0.48 % to 0.56 % (Section 5.2). The value of 1 µF is chosen to make the ripple negligible, and any value of 0.33 µF or more keeps it at 10 mV or less. A low-voltage ceramic part suffices, because only the 1.3 V of the link appears across it (8.5 V with the MOSFET pair).

**The emitter resistors and the current limit.** $R_{O1}$ and $R_{O2}$ (1 Ω) add local negative feedback that steadies the idle current and keeps the output pair's thermal loop stable (Eq. (10)), and they also serve as the current-sense resistors of the limiters. QL1 starts to conduct when the drop across $R_{O1}$ reaches its base-emitter voltage, so the limit is

$$
I_{\mathrm{lim}} \approx \frac{V_{BE,\mathrm{QL}}}{R_O} ,
\tag{17}
$$

which is about 0.7 V / 1 Ω = 0.7 A at onset. In the simulations the limiter conducts 1 mA at 0.7–0.8 A and limits the output at 0.9–1.2 A (Sections 5.4 and 5.9). Eq. (17) sets the value of $R_O$, because the limit must clear the 0.38 A peak into 300 pF with margin and stay far below the output transistors' 4 A rating. Eq. (10) sets a lower bound, because below about 0.5 Ω the thermal loop gain approaches 1.

Each emitter resistor dissipates only 0.04 W at full power into 300 pF and 0.2 W in the overloads of Section 5.4, with peaks of 1.4 W at the 1.2 A limit, so 1 W parts suffice. They must be non-inductive, that is, metal-film or thick-film rather than wirewound. They sit in the followers' emitters, where 0.1 µH would add 6 Ω at 10 MHz, six times their resistance, and would change both the followers' output impedance and the current limit. The current limiter itself tolerates up to about 10 nH in this path on the ±100 V step into 300 pF (Section 5.14), which a film resistor with short leads meets.

$R_{L1}$ and $R_{L2}$ (100 Ω) only limit the base current of the limiter transistors during overload, and any value from 47 Ω to 220 Ω will do. QL1 and QL2 are small-signal transistors, because they see only the 1–2 V between bp or bn and outi and carry at most the VAS current, a few tens of milliamperes during limiting. Their collector-base capacitance lies between the node and a base that follows outi. Since both ends move together, this capacitance adds almost nothing to the node.

**The output network.** $R_S$ = 47 Ω between outi and the load keeps the load capacitance outside the loop. Its value comes from the phase-margin study of Section 5.1 (Table 6), and it costs 0.13 dB at 2 MHz into 300 pF (Eq. (5)). The feedback is taken from outi, before $R_S$, so the amplifier's output resistance at the load is $R_S$.

$R_S$ carries the whole load current. At full power into 300 pF it dissipates $(0.262\ \mathrm{A})^2 \times 47\ \Omega$ = 3.2 W. In the overloads of Section 5.4, where the limiter holds the current near 0.9–1.2 A, it dissipates 17.5 W into 1 nF and 18.7 W into 10 nF. It must therefore be a power resistor mounted on the heat sink and rated for the overload the amplifier is allowed to sustain. It must also be non-inductive, as thick-film power resistors in TO-220 or TO-247 packages are. Even 20 nH would add only 1.3 Ω of reactance at 10 MHz beside the 47 Ω. The voltage across it reaches 17 V at full power into 300 pF and 57 V at the 1.2 A limit.

**Supply decoupling.** The simulations use ideal rails. When the amplifier drives 300 pF at 2 MHz, each output transistor draws half-sine current pulses of 0.38 A from its rail, and with 1 nF the pulses reach 1.26 A. Each rail therefore needs a ceramic capacitor of 100 nF to 1 µF, rated for at least 250 V, next to each output transistor's and driver's collector, and a bulk electrolytic capacitor nearby, so that these pulses do not flow through the wiring's inductance. A half-sine pulse of 0.38 A peak lasting half a period, 250 ns at 2 MHz, carries $0.38\ \mathrm{A} \times (2/\pi) \times 250\ \mathrm{ns}$ ≈ 60 nC, which moves the voltage on 1 µF by 60 mV.

Table A lists every part of the output stage, what it does, how its value follows, whether the value is critical, and the type and rating it needs.

*Table A. Part values of the output stage (Figure 2).*

| Part | Value | What it does | How the value follows | Critical? | Type and rating |
|---|---|---|---|---|---|
| QB, RB1, RB2 | 2N3904, ≈ 2.7 kΩ, 1 kΩ | sets the 50 mA idle current; tracks the heat sink | Eqs. (7), (8), (9); 1 % of RB1 moves the idle current by 10.5 % | RB1 yes (a trimmer); RB2 and QB no | QB in TO-92 or SOT-23, clipped to the heat sink (a metal tab would load the node); RB1 as 2.2 kΩ plus a 1 kΩ trimmer |
| CB | 10 nF | holds the spreader voltage while the VAS currents differ | 8 Ω at 2 MHz against QB's 16 Ω | no (10–100 nF) | any ceramic, at least 10 V (2.7 V across it) |
| Q13, Q14 | KSC3503, KSA1381 | drivers: current gain, isolate the node | 300 V, low capacitance (Section 5.7) | the type, yes | TO-126 on the main heat sink (collectors at the rails); 2.9 W at idle, 4.3–4.4 W at full drive |
| RD | 68 Ω | most of the drivers' standing current, 18.9 mA | Eq. (11); the clamp carries what Eq. (14) asks beyond it | moderately | 0.25 W, any type |
| CDD | 1 µF | carries the link's current within each period | Eq. (16): 3.3 mV of ripple | yes (≥ 0.33 µF) | ceramic, at least 10 V (1.3 V across it) |
| QC, RCA, RCB | 2N3904, 820 Ω, 1 kΩ | clamp: carries the link's average current beyond RD's | Eqs. (12)–(15); 5 mA at idle | RCA yes (trimmed for 5 mA) | QC on the heat sink, near the output pair |
| Q15, Q16 | MJE15034, MJE15035 | output pair | 350 V for the 227 V span; $f_T$ (Table 4) | yes | TO-220 on the heat sink, insulated; 14.4/12.8 W at full power into 300 pF |
| RO1, RO2 | 1 Ω | ballast, thermal stability, current sense | Eqs. (17), (10): limit 0.7–1.2 A | yes | 1 W, non-inductive |
| QL1, QL2, RL1, RL2 | 2N3904, 2N3906, 100 Ω | current limiters | RL only limits base current | no | small-signal parts |
| RS | 47 Ω | keeps the load out of the loop | Table 6, Eq. (5) | yes | non-inductive power resistor on the heat sink: 3.2 W at full power into 300 pF, up to 19 W in overload |
| CL | 300 pF | the design load | — | — | — |

### 3.2 Design A, a symmetric voltage-feedback amplifier

Design A's front end (Figure 3) is built from two complementary halves, each of which drives one end of the bias spreader.

![Figure 3](figures/schematic_designA_front_end.png){.tall}

*Figure 3. Design A's input stage and voltage amplifier. Q1/Q2 and Q3/Q4 are the complementary input pairs with their tail sources QTN and QTP, Q5–Q8 are their 300 V cascodes, Q9 and Q10 are the voltage-amplification transistors, and Q11 and Q12 are their cascodes. CC1 and CC2 set the dominant pole. RF and RG form the feedback network. Since outi is the output-stage node of Figure 2, RF carries the output back to the inverting inputs rather than the signal forward. The part numbers are those of design A; designs A1 and A2 substitute parts as listed in Table 8.*

**The input pairs and their current.** One input pair uses 2N3904 transistors and the other 2N3906, with 100 Ω in each emitter. Each pair's tail current comes from a transistor whose base is held 2.0 V inside its ±12 V rail and whose emitter resistor $R_T$ = 66.5 Ω sets the current:

$$
I_t = \frac{V_{\mathrm{ref}} - V_{BE,\mathrm{QTN}}}{R_T} .
\tag{18}
$$

With $V_{\mathrm{ref}}$ = 2.0 V and the simulated $V_{BE}$ = 0.733 V, Eq. (18) gives $1.267\ \mathrm{V}/66.5\ \Omega$ = 19.05 mA, which is the simulated tail current.

Low-voltage transistors are used in the input pairs because they have the gain, speed and matching that an input pair needs, but they withstand only 40 V. Each collector therefore feeds a 300 V cascode (Q5–Q8) whose base sits at ±6 V. This holds the input transistors at a simulated $V_{CE}$ = 6.0 V, at which each dissipates 9.4 mA × 6.0 V = 56 mW, while the cascode takes the remaining 114 V. The ±6 V value is not critical: it only has to keep the input transistors out of saturation over the ±2.5 V input range, and at an input of +2.5 V, $V_{CE}$ is still about 3.5 V.

**Matching, temperature and mounting of the input stage.** Each input pair should be a matched dual transistor, or two parts bonded together thermally. The amplifier's offset is the pairs' base-emitter mismatch multiplied by the gain of 40. A mismatch of 1 mV gives 40 mV at the output, and a 0.1 K difference between the two halves of a pair, at 2 mV/K, adds another 8 mV. The servo of Section 3.4 removes both, and without it a trim is needed (Section 3.6). The tail current of Eq. (18) rises with the tail transistor's temperature by 2 mV/K over 1.27 V, that is, by 0.16 %/K, and the slew rate rises with it. The 80 % of slew headroom above a full-power 2 MHz sine absorbs that drift.

The cascodes Q5–Q8 each dissipate 9.4 mA × 114 V = 1.07 W, more than a TO-126 part sheds in free air, so they need a heat sink or copper area. Their collectors drive the voltage amplifier, and the resistance at that node is $R_C$ = 100 Ω, so any capacitance that the mounting adds there forms a pole at $1/(2\pi R_C C)$. An added 10 pF puts this pole at 160 MHz and costs 2.6° of phase margin at the 7.2 MHz crossover. An added 50 pF, of the order of a tab on an insulating pad against a grounded heat sink, puts it at 32 MHz and costs 13°. These four transistors should therefore sit on a small heat sink of their own, or on copper with no ground plane beneath it, rather than on the main heat sink.

**The level shift into the voltage amplifier.** The cascodes' collectors are loaded by $R_C$ = 100 Ω to the rails. The drop across RC1, which carries Q1's collector current, drives the PNP VAS transistor Q9, whose emitter connects to the rail through $R_{EV}$ = 33 Ω. The signal current thus moves from the ground-referenced input pair to the rail-referenced VAS transistor without a separate level shifter. On the inverting side, RC2 and RC4 carry currents that have no other use. They keep the two sides of each pair at equal collector voltage, and their value is not critical. The VAS currents follow from the loop formed by RC1, Q9's emitter junction and $R_{EV}$:

$$
I_{\mathrm{VAS,idle}} = \frac{\alpha I_t R_C/2 - V_{EB,9}}{R_{EV}}, \qquad I_{\mathrm{VAS,max}} = \frac{\alpha I_t R_C - V_{EB,9}}{R_{EV}} ,
\tag{19}
$$

where $\alpha$ is the fraction of each input transistor's emitter current that reaches $R_C$ through the cascode. The maximum applies when the input pair has switched all of its tail current to one side. In simulation, RC1 drops 0.937 V at idle and Q9's $V_{EB}$ is 0.706 V, so the idle current is $(0.937 - 0.706)\ \mathrm{V}/33\ \Omega$ = 7.0 mA, which matches the simulated value. With the tail current fully switched, the maximum is $(1.873 - 0.75)\ \mathrm{V}/33\ \Omega$ = 34 mA. During a ±100 V step into 300 pF, Q9 carries 32–33 mA through the fast part of the edge, and for a few nanoseconds right after the input edge its current peaks at 39.6 mA.

The idle current is set by the difference of two similar voltages, so it moves with $V_{EB,9}$ by 1/33 Ω = 30 mA per volt, which is 0.06 mA/K (0.9 %/K) for a junction drift of −2 mV/K. That drift is harmless, because the idle current only has to keep the stage in class A. $R_C$ and $R_{EV}$ are critical through their ratio, which makes the VAS a current amplifier of gain $R_C/(R_{EV} + r_{e9})$ = 2.7, and through Eq. (19), which fixes the current available for slewing. The idle current is chosen low, because each VAS cascode dissipates it at about 114 V.

The VAS transistors are 2N3906 and 2N3904 for the same reason as the input pairs, and each has a 300 V cascode (Q11, Q12) whose base sits 6 V inside its rail, at ±114 V. This holds Q9 and Q10 at a simulated $V_{CE}$ = 5.1 V. The cascode takes the node's full swing, and it removes the VAS transistor's own collector-base capacitance from the node. Q9 and Q10 dissipate 7 mA × 5.1 V = 36 mW at idle and about 0.17 W while slewing, which small-signal parts can handle.

The VAS cascodes Q11 and Q12 dissipate 0.8–1.1 W each (Section 5.7), and their collectors are the node itself. Each picofarad there costs about 7 % of the slew rate (Eq. (23)), so neither may face a grounded heat sink across an insulating pad. Each needs a small clip-on heat sink that floats at the node's potential and whose own capacitance to its surroundings is of the order of 1 pF (a sphere of 1 cm radius has 1.1 pF), together with a layout that keeps ground away from it. This is the one place in the design where the thermal and the electrical requirements conflict, and the simulated 14 pF node includes none of this mounting capacitance (Section 7).

**Compensation: what CC1 and CC2 do.** CC1 and CC2 deliberately limit the bandwidth. They are the dominant-pole capacitors, 3 pF from each end of the bias spreader to ground. Together with the transistor capacitances at the node, they make the node an integrator, so the loop gain falls at 20 dB per decade, and it must cross unity before the drivers and output transistors add their phase lag. The crossover follows from the transconductance that drives the node. Each degenerated input pair delivers

$$
g_{m1} = \frac{1}{2(r_e + R_E)}, \qquad r_e = \frac{V_T}{I_{C1}} ,
\tag{20}
$$

where $I_{C1}$ = 9.37 mA is each input transistor's collector current, so $r_e$ = 2.76 Ω and $g_{m1}$ = $1/(2 \times 102.8\ \Omega)$ = 4.87 mS. The VAS multiplies that current by $R_C/(R_{EV} + r_{e9})$, with $r_{e9}$ = 25.9 mV / 7.0 mA = 3.70 Ω. Both halves drive the node, so the transconductance from the input voltage difference to the node current is

$$
G_m = 2 g_{m1} \frac{R_C}{R_{EV} + r_{e9}} ,
\tag{21}
$$

that is, $2 \times 4.87\ \mathrm{mS} \times 100/36.7$ = 26.5 mS. The loop gain crosses unity near

$$
f_c \approx \beta \frac{G_m}{2\pi C_{\mathrm{node}}}, \qquad \beta = \frac{R_G}{R_F + R_G} = \frac{1}{40} ,
\tag{22}
$$

where $C_{\mathrm{node}}$ is the total capacitance of bp and bn to ground. CC1 and CC2 contribute 6 pF. The collector-base capacitances of the VAS cascodes Q11 and Q12 and of the drivers Q13 and Q14 add 7.4 pF at the operating point (Eq. (31) in Section 3.5), so $C_{\mathrm{node}}$ = 13.4 pF.

Two simulations check this value. The simulated node impedance gives 13.9 pF from 1 kHz to 3 MHz (Section 3.5), and the step response gives 14.1 pF. At the steepest point of a ±100 V step into 300 pF, node bp rises at 2278 V/µs while Q9 carries 32.4 mA and Q12 is cut off. Q11 passes Q9's current into the node, less its own base current (0.8 %), so $C_{\mathrm{node}}$ = 32.2 mA / 2278 V/µs = 14.1 pF. Along the fast part of the edge, with bp between −95 V and +87 V, the same ratio has a median of 14.3 pF, so the node capacitance changes little over the swing. The currents at the collector terminals of Q11 and Q12, 27.7 mA and 4.0 mA, are not the charging current, because each includes the displacement current of the transistor's own collector-base capacitance, which is part of the node. Q12's 4.0 mA is that displacement current alone, and 4.0 mA / 2278 V/µs = 1.77 pF is its collector-base capacitance.

With 13.4 pF, Eq. (22) gives $26.5\ \mathrm{mS}/(40 \times 2\pi \times 13.4\ \mathrm{pF})$ = 7.8 MHz. The simulated loop crosses at 7.2 MHz without load and with 300 pF, at 6.9 MHz with 1 nF and at 6.6 MHz with 10 nF (Table E). Inserting the simulated node capacitance of 13.9 pF and the simulated transconductance of 25.5 mS into Eq. (22) gives 7.3 MHz, close to the simulated crossover. The single-pole estimate is therefore good to a few per cent once both of its inputs are right, while the other poles take a little gain off near the crossover (Section 3.5).

The value CC1 = CC2 = 3 pF was chosen in the loop-gain simulations (`scripts/tune2.py`), together with the input stage's currents (Section 5.3). With this value the phase margin is 53–61° for every load from 0 pF to 10 nF. Section 3.5 shows why this value, and the crossover it gives, follow from the other poles of the loop (Figures 6 and 7).

CC1 and CC2 must be C0G (NP0) capacitors rated for at least 250 V. They carry the node's full swing, up to about ±113 V when the output clips, and a dielectric whose capacitance varies with voltage would add exactly the distortion that Section 5.10 traces to the node's junction capacitance. Their tolerance moves the crossover and the slew rate in proportion to their share of each half of the node, which is 3 pF of about 7 pF. A 5 % part therefore moves that half of the node by about 2 %, so parts of 2–5 % suffice, and the four-module amplifier of Section 5.8 was tested with ±10 %.

**The slew rate.** The node slews at

$$
SR = \frac{I_{\mathrm{net}}}{C_{\mathrm{node}}} ,
\tag{23}
$$

where $I_{\mathrm{net}}$ is the net current into the node. Here the slew rate is 32.2 mA / 14.1 pF = 2280 V/µs. A full-power 2 MHz sine needs 1257 V/µs (Eq. (1)), and the distortion stays low only if the signal uses a fraction of the slew limit (Section 5.3), which is why the design aims at about twice that rate. Eqs. (22) and (23) combine into

$$
SR = 2\pi f_c\, \frac{I_{\mathrm{net}}}{\beta\, G_m} .
\tag{24}
$$

The crossover $f_c$ is fixed by the output stage's phase (Section 3.5), so at a given crossover the slew rate grows with the ratio of the available current to the transconductance, $I_{\mathrm{net}}/G_m$. Two choices raise that ratio. First, the 100 Ω emitter resistors make each pair's transconductance about $1/(2R_E)$, almost independent of its tail current (Eq. (20)), so the tail current can be raised without raising $G_m$. Second, halving $R_C$ halves $G_m$ (Eq. (21)), while doubling the tail current keeps $I_t R_C$, and with it the VAS current of Eq. (19), unchanged.

Going from 10 mA and 200 Ω to 20 mA and 100 Ω therefore halves $G_m$ at equal current, from about 52 mS to 26.5 mS. Lowering CC1 and CC2 at the same time from 6 pF to 3 pF shrinks the node from about 19.4 pF to 13.4 pF, because the transistors' 7.4 pF remains. The crossover of Eq. (22) therefore moves from about 10.6 MHz to 7.8 MHz, and the slew rate rises from about 1600 V/µs to 2250 V/µs (Section 5.3). Section 3.5 explains why the lower crossover is the better choice. $R_E$, $R_C$, $R_{EV}$, $R_T$ and CC1/CC2 are therefore the critical values of the front end: together they set the crossover, the phase margin and the slew rate.

**The gain network: what RF does.** $R_F$ and $R_G$ do not limit the bandwidth. $R_F$ runs from the output-stage node outi back to the inverting inputs (the bases of Q2 and Q4), and $R_G$ runs from there to ground, so the closed-loop gain is $1 + R_F/R_G$ = 40 and $R_G = R_F/39$. The gain fixes the ratio, and the impedance level is a compromise between three effects. First, the capacitance $C_{\mathrm{in}}$ at the inverting input forms a pole with the network's source resistance,

$$
f_{fb} = \frac{1}{2\pi\, (R_F \parallel R_G)\, C_{\mathrm{in}}} ,
\tag{25}
$$

where $C_{\mathrm{in}}$ ≈ 11.9 pF is the capacitance that the two inverting inputs present (Section 3.5). With $R_F \parallel R_G$ = 97.5 Ω the pole lies at 137 MHz, 19 times the 7.2 MHz crossover, and costs 3° of phase margin there. With 39 kΩ and 1 kΩ, for which $R_F \parallel R_G$ = 975 Ω, the pole would sit at 14 MHz and cost 28°. Second, the thermal noise of the resistors appears at the output multiplied by 40, so the network's $\sqrt{4kT \times 97.5\ \Omega}$ = 1.27 nV/√Hz becomes 51 nV/√Hz, or 0.16 mV rms over 10 MHz, which is part of the 0.44 mV total (Table 5). With 39 kΩ and 1 kΩ this term alone would be 0.51 mV. The third effect, the power in $R_F$, pulls the other way: it is $V_{\mathrm{out}}^2/R_F$ = 2.56 W at 100 V DC or 1.28 W for a full-scale sine, which is why $R_F$ is not lower than 3.9 kΩ. At the input, $R_{\mathrm{TERM}}$ = 50 Ω terminates a 50 Ω source and cable.

**What $R_F$ must be made of.** The loop cannot correct an error in its own feedback network, so $R_F$'s nonlinearity goes straight into the gain. A voltage coefficient $\alpha$ makes $R_F$, and with it the gain, vary as $1 + \alpha\lvert v_{R_F}\rvert$ over each period, where $v_{R_F}$, the voltage across it, is 39/40 of the output. Since $\sin\theta\,\lvert\sin\theta\rvert$ contains a third harmonic of amplitude $8/(15\pi)$, the output's third harmonic is

$$
H_{3,R_F} \approx \frac{8}{15\pi}\left(\frac{R_F}{R_F + R_G}\right)^{2} \alpha V_p \approx 0.16\,\alpha V_p ,
\tag{26}
$$

where $V_p$ = 100 V is the output amplitude. This gives 0.08 % for 50 ppm/V and 0.016 % for 10 ppm/V, so a coefficient of 10 ppm/V or less keeps $R_F$'s share below a twentieth of the amplifier's 0.48 %. Splitting $R_F$ into three 1.3 kΩ resistors in series divides the term by three, because each part sees a third of the voltage, and it spreads the power. $R_F$ must also withstand that power, 2.56 W at 100 V DC, so its total rating must be 3 W or more, and the three-part version needs 1 W parts. The gain drifts as $R_F$ warms: a temperature coefficient of 25 ppm/K over a 50 K rise gives 0.13 %. Where $R_F$ and $R_G$ share a temperature, only the difference between their coefficients counts. $R_G$ dissipates at most $(2.5\ \mathrm{V})^2/100\ \Omega$ = 62 mW, and $R_{\mathrm{TERM}}$ dissipates 125 mW at full input.

**Making the references.** In a build, each reference is a zener or a diode chain with a bypass capacitor. None of these circuits was simulated.

- The ±6 V cascode bases can be fed from the ±12 V rails through a 6.2 V zener and a resistor, bypassed to ground. Each cascode base draws only its collector current divided by its current gain, about 0.1 mA.
- The ±114 V bases of the VAS cascodes need a zener of about 6 V from each rail, fed through a resistor to ground that carries about 1 mA. The zener is bypassed to the rail, so that the reference follows the rail.
- The ±10 V tail references sit 2 V inside the ±12 V rails and can be, for example, an LED or a band-gap reference, bypassed to the rail. By Eq. (18) the tail current then varies with the reference voltage and the tail transistor's $V_{BE}$.

The tail references need the most care, because their noise reaches the input almost one to one. A change $e_{\mathrm{ref}}$ of a tail reference moves its tail current by $e_{\mathrm{ref}}/R_T$, which splits equally between the pair's two transistors. The half that flows in Q1 (or Q3) changes the drop across $R_C$ and, through Eq. (19), the VAS current, and the node receives it as if it were a signal. The loop responds with an input difference that cancels it, which by Eqs. (20)–(21) is

$$
e_{\mathrm{in}} = \frac{e_{\mathrm{ref}}}{4\, g_{m1} R_T} = \frac{r_e + R_E}{2 R_T}\, e_{\mathrm{ref}} ,
\tag{27}
$$

that is, $102.8\ \Omega/133\ \Omega$ = 0.77 of the reference's own noise, for each of the two references. The amplifier's simulated output noise, 0.44 mV rms to 10 MHz, corresponds to about 3.5 nV/√Hz at the input, and the simulations take the references as noiseless. A reference whose noise is not well below that would dominate, so each tail reference needs a low-pass filter at the tail transistor's base, for example 100 Ω and 100 µF. Above its 16 Hz corner, only the 100 Ω resistor's own 1.3 nV/√Hz remains, which is 1.0 nV/√Hz at the input.

The cascode-base references matter much less. Their noise changes only the voltage across the input and VAS transistors, and that voltage affects the currents only through the transistors' small Early effect. The resistors that feed the ±114 V references drop 114 V at about 1 mA, which is 0.11 W each, and they need a matching voltage rating: 250 V, or two parts in series.

Table B lists the parts of design A's front end in the same way.

*Table B. Part values of design A's front end (Figure 3).*

| Part | Value | What it does | How the value follows | Critical? | Type and rating |
|---|---|---|---|---|---|
| Q1–Q4 | 2N3904, 2N3906 | input pairs | low voltage, fast, matched; $V_{CE}$ 6.0 V | the type, moderately; the matching, yes | matched duals, or pairs bonded thermally; 56 mW each |
| RE1–RE4 | 100 Ω | degeneration | Eqs. (20), (24): lowers $G_m$, raises the slew rate | yes | 1 % metal film |
| QTN, QTP, RTN, RTP, ±10 V | 2N3904, 2N3906, 66.5 Ω | 19 mA tail sources | Eq. (18) | yes (sets the slew current) | references filtered, for example 100 Ω and 100 µF (Eq. (27)) |
| Q5–Q8, ±6 V | KSC3503, KSA1381 | 300 V cascodes of the input pairs | voltage standoff | no (any 300 V part, Table 8) | 1.07 W each: own heat sink or copper, at most about 10 pF added at the collector |
| RC1, RC3 | 100 Ω | turn the pair current into the VAS drive | Eq. (19): 7.0 mA idle, 34 mA maximum | yes | 1 % metal film |
| RC2, RC4 | 100 Ω | carry the inverting side's current | equal collector voltages | no | any type |
| Q9, Q10, REV1, REV2 | 2N3906, 2N3904, 33 Ω | voltage-amplification stage | Eq. (19); current gain 2.7 | yes | small-signal parts; 1 % resistors |
| Q11, Q12, ±114 V | KSA1381, KSC3503 | 300 V cascodes of the VAS | voltage standoff, $V_{CE}$ 5.1 V | the type, moderately (its capacitance) | 0.8–1.1 W each: floating clip-on heat sink, no grounded surface near the collector |
| CC1, CC2 | 3 pF | dominant pole | Eqs. (22)–(23) and Section 3.5: 14 pF node, 7.2 MHz crossover, 2280 V/µs | yes | C0G, at least 250 V, 2–5 % |
| RF, RG | 3.9 kΩ, 100 Ω | gain 40 | $1 + R_F/R_G$; Eq. (25), noise, power | the ratio yes, the level moderately | RF at least 3 W and 10 ppm/V or less (Eq. (26)), for example three 1.3 kΩ in series; RG 0.25 W |
| RTERM | 50 Ω | input termination | matches the cable | no | 0.25 W |

### 3.3 Design B, a discrete current-feedback amplifier

![Figure 4](figures/schematic_designB_front_end.png){.tall}

*Figure 4. Design B's input stage. A diamond buffer, formed by Q1 and Q2 with their current sources QI1 and QI2, drives the complementary pair Q3/Q4, whose emitters form the inverting input. Q5 and Q6 are 300 V cascodes, and the current mirrors Q7/Q8 and Q9/Q10 copy the error current onto bp and bn. CC1 and CC2 are not fitted (0 pF in the netlist). RF and RG form the feedback network, as in Figure 3.*

Design B keeps design A's output stage but drives the high-impedance node, bp and bn, from a current-feedback front end (Figure 4). In a current-feedback amplifier the inverting input is a low-impedance node that receives the feedback current directly. The diamond buffer copies the input voltage to the emitters of Q3 and Q4, and any difference between that voltage and the divided output drives a current through R3 and R4 into the feedback network. The collector currents of Q3 and Q4 pass through the cascodes into the mirrors, which copy them onto the high-impedance node. Because the error is a current rather than a voltage limited by a tail current, the node can be charged with far more current than in design A. This is why design B slews at 3900–7100 V/µs.

**The current sources.** QI1 and QI2 bias the followers. Their bases sit at references 2.0 V inside the ±12 V rails, and their emitter resistors are $R_I$ = 135 Ω, so Eq. (18), with $R_I$ in place of $R_T$, gives them a current of $(2.0 - 0.71)\ \mathrm{V}/135\ \Omega$ = 9.5 mA, against 9.53 mA in the simulation. The followers' current sets their speed and is not otherwise critical. Unlike the noise of design A's tail references, noise on these references hardly reaches the output. A noise voltage $e_{\mathrm{ref}}$ on a reference moves the followers' current by $e_{\mathrm{ref}}/R_I$ and their base-emitter voltage by $V_T e_{\mathrm{ref}}/(R_I \times 9.5\ \mathrm{mA})$, which is 0.02 $e_{\mathrm{ref}}$ at the inverting input, against 0.77 in design A (Eq. (27)). A modest bypass capacitor on each reference therefore suffices.

**The inverting input.** The base-emitter voltages of the diamond set the idle current of Q3 and Q4, 4.9 mA each in the simulation. R3 and R4, 3.3 Ω each, steady that idle current against mismatch between those voltages while keeping the inverting input's resistance low. Each transistor has $r_e$ = 25.9 mV / 4.9 mA = 5.3 Ω, and the two halves act in parallel, so the input resistance is about $(5.3 + 3.3)/2$ = 4.3 Ω.

**What sets the bandwidth.** In a current-feedback amplifier the feedback resistor, not the gain, sets the loop's crossover. A voltage at the output drives a current through $R_F$ into the inverting input, the mirrors copy that current onto the node, and the node's impedance turns it back into a voltage. Above the dominant pole the node's impedance is $1/(2\pi f C_{\mathrm{node}})$, so the loop gain crosses unity at

$$
f_c \approx \frac{1}{2\pi\, C_{\mathrm{node}} \left(R_F + G\, r_{\mathrm{inv}}\right)} ,
\tag{28}
$$

where $G$ = 40 is the gain and $r_{\mathrm{inv}}$ is the inverting input's resistance as the node sees it. The estimate above gives 4.3 Ω. The simulation gives 222 mS of node current per volt at the inverting input, which corresponds to 4.5 Ω (Section 3.5). The second term then adds $40 \times 4.5\ \Omega$ = 180 Ω to $R_F$ = 1.5 kΩ. Without a compensation capacitor the node holds only transistor capacitance, which the simulated node impedance puts at 11.7 pF. Eq. (28) then gives $1/(2\pi \times 11.7\ \mathrm{pF} \times 1680\ \Omega)$ = 8.1 MHz, and the simulated loop crosses at 7.6 MHz (Section 3.5).

The simulated closed-loop bandwidth, 13.2 MHz (Table 5), lies above the crossover. With a phase margin near 60°, the closed-loop gain at the crossover is still close to its low-frequency value, and it falls by 3 dB only well above the crossover (Section 3.5).

Of the 11.7 pF, the drivers Q13 and Q14 contribute their collector-base capacitances once, 1.70 pF and 1.98 pF at the operating point. The mirror outputs Q8 and Q10 contribute theirs twice, 2 × (1.99 + 1.71) pF, because the base of each mirror output sits at the mirror's diode node. Its collector-base capacitance therefore feeds its displacement current into that node, and the mirror copies the current back onto the high-impedance node. The sum, 11.1 pF, is within 6 % of the simulated value (`scripts/node_impedance.py B`).

The value $R_F$ = 1.5 kΩ was chosen in simulation for the bandwidth and phase margin of Table 5. A lower value would raise the crossover, at the cost of phase margin and of more power in the resistor. The gain resistor $R_G = R_F/39$ = 38.46 Ω gives the gain of 40, and the nearest E96 value, 38.3 Ω, would give 40.2. CC1 and CC2 stay unfitted because $R_F$ already sets the crossover (Eq. (28)).

**What $R_F$ must withstand.** At 1.5 kΩ, $R_F$ dissipates $V_{\mathrm{out}}^2/R_F$ = 6.7 W at 100 V DC and 3.3 W for a full-scale sine, two and a half times as much as in design A. It therefore needs a rating of 10 W or more, or several parts in series. Its voltage coefficient enters the gain as in Eq. (26). Its self-heating, combined with its temperature coefficient, moves the gain and, through Eq. (28), the crossover.

**The mirrors.** The 100 Ω emitter resistors drop 0.49 V at 4.9 mA, so a 5 mV mismatch between the two transistors of a mirror changes its ratio by only $5\ \mathrm{mV}/0.49\ \mathrm{V}$ = 1 %. The simulated input and output currents are 4.84 and 4.89 mA.

The mirrors have no current limit of their own. Because the inverting input can draw far more than its idle current, the mirrors can push 1.6–1.8 A into the node and the load during an overload, past the output stage's limiter (Section 5.4). A build of design B therefore also needs a limit on the mirrors' current, for example a transistor that diverts a mirror's input current once the drop across its emitter resistor reaches one base-emitter voltage. Such a limit has not been designed or simulated.

The mirror outputs Q8 and Q10 dissipate 0.8–1.1 W each. Like design A's VAS cascodes, they have their collectors on the node, so they take the same floating heat sinks (Section 3.2). The mirror inputs Q7 and Q9 and the cascodes Q5 and Q6 sit at fixed voltages and may share a heat sink.

Table C lists the parts of design B's front end.

*Table C. Part values of design B's front end (Figure 4).*

| Part | Value | What it does | How the value follows | Critical? | Type and rating |
|---|---|---|---|---|---|
| Q1, Q2, QI1, QI2, RI1, RI2, ±10 V | 2N3906, 2N3904, 135 Ω | diamond buffer and its 9.5 mA sources | Eq. (18) with $R_I$ | no | small-signal parts; references with a bypass capacitor |
| Q3, Q4, R3, R4 | 2N3904, 2N3906, 3.3 Ω | inverting input, 4.9 mA idle | $r_{\mathrm{inv}}$ = 4.3–4.5 Ω in Eq. (28) | moderately | small-signal parts; R3, R4 1 % |
| Q5, Q6, ±6 V | KSC3503, KSA1381 | 300 V cascodes | voltage standoff | no | 0.55–0.8 W each, fixed voltage: heat sink allowed |
| Q7–Q10, RM7–RM10 | KSA1381, KSC3503, 100 Ω | current mirrors into bp and bn | 1 % ratio error per 5 mV of mismatch | the type, moderately (Q8's and Q10's capacitance counts twice at the node) | Q8, Q10 on floating heat sinks; Q7, Q9 at fixed voltage; a current limit to be added |
| CC1, CC2 | not fitted | — | $R_F$ sets the crossover (Eq. (28)) | — | — |
| RF | 1.5 kΩ | sets the crossover and the bandwidth | Eq. (28): crossover 7.6 MHz; bandwidth 13.2 MHz | yes | 10 W or more, or several parts in series; low voltage coefficient (Eq. (26)) |
| RG | 38.46 Ω | gain 40 | $R_F/39$ | yes | 0.25 W |

### 3.4 Design A with an op-amp DC servo

![Figure 5](figures/schematic_servo.png)

*Figure 5. Design A, drawn as a single amplifier with its inputs and outi, together with the op-amp DC servo U1, an LT1028-class op amp on ±12 V. RD1 and RD2 divide the output by 40, U1 integrates the difference between the divided output and the input through RSI and CSI, and RINJ injects the correction into the inverting input. The netlist adds a 0 V source in series with U1's non-inverting input, which is used to test the op amp's offset.*

The servo (Figure 5) sits outside the fast signal path, so it corrects the DC offset of design A without touching the high-frequency response (Section 5.6). An LT1028-class op amp, modelled with its typical 75 MHz gain-bandwidth product and 15 V/µs slew rate, integrates the difference between the input and the output divided by 40. The LT1028 is restricted to gains of −1 or more, but in an integrator this restriction does not bite. The servo's part values follow from three requirements.

1. *The divider equals the gain.* With $R_{D1}/R_{D2}$ = 39 kΩ / 1 kΩ, U1 compares the output divided by 40 with the input, so the servo nulls the output offset referred to the input. The divider's total of 40 kΩ draws only 2.5 mA at 100 V.
2. *The servo must stay far below the signal band.* U1's output moves the output by $-R_F/R_{\mathrm{INJ}}$ times its own voltage, because the injected current flows through $R_F$. The servo loop therefore crosses unity at

$$
f_s = \frac{R_F}{R_{\mathrm{INJ}}}\cdot\frac{R_{D2}}{R_{D1} + R_{D2}}\cdot\frac{1}{2\pi R_{SI} C_{SI}} ,
\tag{29}
$$

that is, $0.039 \times (1/40) / (2\pi \times 10\ \mathrm{k\Omega} \times 1\ \mathrm{nF})$ = 15.5 Hz. Above that frequency the servo acts only through its proportional path, which changes the gain by $-(1/40)(R_F/R_{\mathrm{INJ}})$ = −0.1 %, close to the simulated 0.12 % (Section 5.6).

3. *The correction range must cover the offsets.* With ±10 V of op-amp output swing, the injection moves the output by $\pm 10\ \mathrm{V} \times R_F/R_{\mathrm{INJ}}$ = ±0.39 V. This is several times the simulated offset of design A without the servo, which is 52 mV, or 68 mV with 3 mV of added input offset (Section 5.6).

Table D lists the parts of the servo.

*Table D. Part values of the servo (Figure 5).*

| Part | Value | What it does | How the value follows | Critical? | Type and rating |
|---|---|---|---|---|---|
| RD1, RD2 | 39 kΩ, 1 kΩ | divide the output by 40 | equal to the gain | the ratio, yes | RD1 0.5 W and at least 150 V (0.26 W at 100 V DC); both 0.1 % or matched in ratio |
| RSI, CSI | 10 kΩ, 1 nF | integrator, $\tau$ = 10 µs | Eq. (29): 15.5 Hz | moderately | CSI C0G or film: low leakage and dielectric absorption, so that the integrator holds its value |
| RINJ | 100 kΩ | injects the correction | Eq. (29) and the ±0.39 V range | moderately | 0.25 W |
| U1 | LT1028 class | integrating op amp | low offset and noise; slow is fine | the offset, yes | its offset reaches the output times 40: 40 µV gives 1.6 mV |

### 3.5 Where the poles are, and why

The part values of Sections 3.1 and 3.2 were tuned in loop-gain simulations, but the tuning followed a plan that can be written down pole by pole. This section computes each pole of design A's loop from the transistors' small-signal parameters at the operating point, adds up the phase that the poles cost at the crossover, and compares the sum with the simulated loop gain (Figure 6, Table E). It then shows why the loop crosses unity near 7 MHz and why the compensation capacitors are CC1 = CC2 = 3 pF (Figure 7, Table F), and it closes with design B. The analytical numbers come from `scripts/pole_plan.py`, which reads $g_m$, $C_\pi$ and $C_\mu$ of every transistor from an ngspice operating point. The simulated loop gain comes from `scripts/pole_budget.py`, which uses Middlebrook's method (Eq. (37)), and the node's impedance comes from `scripts/node_impedance.py`.

**The plan.** Three rules decide where the poles go.

1. *One integrator.* The loop gain $T$ must fall at 20 dB per decade from far below the crossover to beyond it, so that its phase there is close to −90°. The high-impedance node provides this. It is the only node in the loop with a high resistance to ground, and its capacitance integrates the front end's current. Every other node in the loop has a low impedance (an emitter, a cascode's emitter or a 100 Ω collector load), so its pole lies near the transistors' transition frequencies, far above the crossover.
2. *Every other pole far above the crossover.* A pole at $f_i$ adds a lag of $\arctan(f_c/f_i)$ at the crossover $f_c$: 5.7° for a pole at $10 f_c$, 11° at $5 f_c$ and 18° at $3 f_c$. With the integrator's −90°, the phase margin is

$$
\varphi_m \approx 90^\circ - \sum_i \arctan\frac{f_c}{f_i} ,
\tag{30}
$$

where the sum runs over all poles except the dominant one. The aim is a margin of at least 50° for every load from 0 pF to 10 nF, so the non-dominant poles together may cost at most 40°.

3. *The crossover as high as the second rule allows.* Above the dominant pole, $|T| \approx f_c/f$, so the loop gain at 2 MHz is about $f_c/(2\ \mathrm{MHz})$, and every halving of the crossover halves the feedback that corrects the output stage's errors at the signal frequency. At a given current into the node, the slew rate also rises in proportion to $f_c$ (Eq. (24)).

**Why 50°.** A simple model shows what a given margin means for peaking and overshoot. Consider a loop with one pole $f_p$ beyond the integrator, $T = f_K/[\mathrm{j}f\,(1 + \mathrm{j}f/f_p)]$, where $f_K$ is the frequency at which the integrator alone would cross unity, that is, the single-pole crossover of Eq. (22). The closed loop is then a second-order low-pass filter with damping $\zeta = \tfrac{1}{2}\sqrt{f_p/f_K}$. A 50° margin means $f_c/f_p = \tan 40^\circ$ = 0.84, so $f_p$ = 1.19 $f_c$, and the condition $|T(f_c)| = 1$ gives $f_K = f_c\sqrt{1 + 0.84^2}$ = 1.31 $f_c$. Then $\zeta = \tfrac{1}{2}\sqrt{1.19/1.31}$ = 0.48. The closed loop peaks by $1/(2\zeta\sqrt{1 - \zeta^2})$ = 1.19, or 1.5 dB, and a small step overshoots by $\exp(-\pi\zeta/\sqrt{1 - \zeta^2})$ = 18 %. At 60° the same formulas give $\zeta$ = 0.61, a 0.3 dB peak and 9 % overshoot, and at 40° they give $\zeta$ = 0.37, a 3.3 dB peak and 29 % overshoot. The margin must also absorb what the models leave out: wiring capacitance, part spread, and the loads between the simulated cases.

The ±100 V steps of Table 5 overshoot by only 0.2 %, far less than a small step, because they are slew-limited. The loop's linear response starts only near the end of the edge, when the remaining error is small.

The same model explains why the closed-loop bandwidth of 13.2 MHz in Table 5 is higher than the crossover. With a 50–60° margin, the closed-loop gain at the crossover is still within 1.5 dB of its value at low frequency, and in the model it falls by 3 dB only at 1.6 times the crossover. The simulated ratio is 13.2 MHz / 7.2 MHz = 1.8.

**The dominant pole.** The node's capacitance is the sum of every capacitance from bp or bn to a point that does not move with the signal:

$$
C_{\mathrm{node}} = C_{C1} + C_{C2} + C_{\mu,11} + C_{\mu,12} + C_{\mu,13} + C_{\mu,14} .
\tag{31}
$$

The VAS cascodes Q11 and Q12 have their collectors on the node and their bases at ±114 V, an AC ground. The drivers Q13 and Q14 have their bases on the node and their collectors at the ±120 V rails. All four collector-base capacitances therefore count in full. Capacitances whose two ends move together do not count: the drivers' base-emitter capacitances (each emitter follows its base), the bias spreader QB with CB (bp and bn move together), and the current limiters' collector-base capacitances (each limiter's base follows the output).

Each collector-base capacitance depends on the junction's reverse voltage $V_{CB}$ as $C_\mu = C_{JC}/(1 + V_{CB}/V_{JC})^{M_{JC}}$, where $C_{JC}$, $V_{JC}$ and $M_{JC}$ are the model card's zero-bias capacitance, junction potential and grading exponent. Here $V_{CB}$ is 113–119 V. At the operating point ngspice gives 2.02, 1.73, 1.70 and 1.98 pF for Q11–Q14, 7.43 pF in all, so Eq. (31) gives $C_{\mathrm{node}}$ = 6 pF + 7.43 pF = 13.4 pF. The simulated node impedance corresponds to 13.9 pF, flat from 1 kHz to 3 MHz, and the slewing current to 14.1 pF (Section 3.2).

The node's resistance to ground, $R_{\mathrm{node}}$, is mainly the output resistance of the two VAS cascodes in parallel with the drivers' input resistance. The simulation gives 1.75 MΩ at 1 kHz. This resistance sets the dominant pole and the loop gain at DC:

$$
f_d = \frac{1}{2\pi R_{\mathrm{node}} C_{\mathrm{node}}} , \qquad T_0 = \beta\, G_m R_{\mathrm{node}} .
\tag{32}
$$

With 1.75 MΩ and 13.4 pF, $f_d$ = 6.8 kHz, and the simulated loop gain's phase passes −45° at 6.9 kHz. With the simulated transconductance of 25.5 mS, $T_0$ = 25.5 mS × 1.75 MΩ / 40 = 1116, or 61.0 dB, against 60.9 dB in the simulation. The simulated transconductance is 4 % below Eq. (21), mainly because Q9's input resistance, $R_{\mathrm{in}9} = (\beta_F + 1)(R_{EV} + r_{e9})$ ≈ 7.4 kΩ, takes 1.3 % of RC1's signal current, and because each cascode passes only the fraction $\alpha$ ≈ 0.99 of its emitter current.

Above $f_d$ the loop gain is $T_0 f_d/(\mathrm{j}f) = \beta G_m/(\mathrm{j}2\pi f C_{\mathrm{node}})$, which no longer contains $R_{\mathrm{node}}$. The crossover therefore depends only on $G_m$ and $C_{\mathrm{node}}$ (Eq. (22)). The node resistance $R_{\mathrm{node}}$, which depends on the transistors' output resistances, moves only the dominant pole and the gain below it. That is why the plan fixes $G_m$ and $C_{\mathrm{node}}$ and leaves $R_{\mathrm{node}}$ alone.

**The poles of the front end.** Three kinds of pole lie in the signal path from the inputs to the node, each formed by a transistor's capacitance and the resistance that drives it.

- *The input of the voltage amplifier (node a1).* RC1, in parallel with Q9's input resistance, drives the capacitance at Q9's base:

$$
f_{a1} = \frac{1}{2\pi\, (R_C \parallel R_{\mathrm{in}9})\, C_{a1}} , \qquad C_{a1} = C_{\mu,5} + \frac{C_{\pi,9}}{1 + g_{m9} R_{EV}} + C_{\mu,9} .
\tag{33}
$$

Here $C_{\mu,5}$ is the input cascode's collector-base capacitance, and Q9's base-emitter capacitance $C_{\pi,9}$ is reduced by its emitter degeneration. Q9's collector-base capacitance counts about once, because Q9's collector sits at Q11's emitter, which hardly moves. With $\beta_F$ = 200 from the 2N3906 card, the input resistance is $R_{\mathrm{in}9}$ = 201 × 36.7 Ω = 7.4 kΩ, and $R_C \parallel R_{\mathrm{in}9}$ = 98.7 Ω. With $C_{\pi,9}$ = 108.8 pF, $g_{m9}$ = 264.5 mS, $C_{\mu,5}$ = 1.73 pF and $C_{\mu,9}$ = 2.38 pF, the capacitance is $C_{a1}$ = 1.73 + 108.8/9.73 + 2.38 = 15.3 pF, and the pole lies at $f_{a1}$ = 105 MHz.

- *The cascodes.* A common-base transistor passes its emitter current to its collector with a gain that falls as $1/(1 + \mathrm{j}f/f_T)$, where $f_T = g_m/[2\pi(C_\pi + C_\mu)]$. Each half of the front end has two cascodes in its signal path: the input cascode Q5, with $f_T$ = 342.6 mS / (2π × 358.3 pF) = 152 MHz at 9.4 mA, and the VAS cascode Q11, with 260.4 mS / (2π × 286.5 pF) = 145 MHz at 7.0 mA. These are the 300 V parts that the voltage standoff requires, and their $f_T$ of about 150 MHz is the price of that standoff.
- *The feedback network.* The capacitance at the two inverting inputs, summed over Q2 and Q4, is $C_{\mathrm{in}} = \sum [C_\pi/(1 + g_m R_E) + C_\mu]$ = 5.77 pF + 6.10 pF = 11.9 pF, and Eq. (25) puts the pole at 137 MHz.

At the analytical crossover of 7.59 MHz (Table E, no load), Eq. (30) charges these four poles a total of $\arctan(7.59/105) + \arctan(7.59/152) + \arctan(7.59/145) + \arctan(7.59/137)$ = 4.11° + 2.85° + 3.00° + 3.16° = 13.1°. They are set by the transistor types and currents and do not depend on the load. The simulated loop, split into its blocks by `scripts/pole_budget.py`, agrees within 2° for each part. At the simulated crossover of 7.24 MHz it puts 8.3° of lag in the input stage up to a1, against 6.7° from Eq. (33) and Q5, and 2.0° in the feedback network, against 3.0° from Eq. (25).

**The output stage's pole at the node.** The largest item of the budget, and the only one that depends on the load, comes from the output stage. It acts not through the stage's own voltage transfer but through the drivers' input impedance, which loads the node. In the simulation, the followers' transfer from bp to outi stays within 1° of ideal at the crossover for every load (0.3–0.8°). The current gain of an emitter follower falls as $\beta(f) \approx f_T/(\mathrm{j}f)$ above its corner frequency, and the follower's input impedance is $\beta(f)$ times the impedance at its emitter. When the emitter drives a capacitance, the input impedance is therefore

$$
Z_{\mathrm{in}} \approx \frac{f_{T,\mathrm{drv}}}{\mathrm{j}f} \cdot \frac{1}{\mathrm{j}2\pi f C_{\mathrm{eq}}} = -\frac{f_{T,\mathrm{drv}}}{2\pi f^2 C_{\mathrm{eq}}} ,
\tag{34}
$$

which is a negative resistance that falls as $1/f^2$. Here $f_{T,\mathrm{drv}}$ = 153.7 MHz is the drivers' mean transition frequency at the operating point (156.1 MHz for Q13 and 151.3 MHz for Q14), and $C_{\mathrm{eq}}$ is the capacitance that their emitters drive. CDD ties the two drivers' emitters together at high frequency, so the drivers act as one follower driving both output transistors. Their emitters see the output transistors' collector-base capacitances and, with a large load, also $R_S$ as reflected through the output transistors. An output transistor with $R_S$ in its emitter presents $\beta(f) R_S = f_{T,\mathrm{out}} R_S/(\mathrm{j}f)$ at its base, which is the impedance of a capacitance $1/(2\pi f_{T,\mathrm{out}} R_S)$. Hence

$$
C_{\mathrm{eq}} \approx C_{\mu,15} + C_{\mu,16} + \frac{1}{2\pi f_{T,\mathrm{out}} R_S} \cdot \frac{R_S}{R_S + X_L} ,
\tag{35}
$$

where $X_L = 1/(2\pi f C_L)$ is the load's reactance at 7 MHz. The last factor is an interpolation rather than a derivation. It gives no reflected term without load ($X_L \to \infty$) and the full term when the load's reactance is small compared with $R_S$, and for 300 pF and 1 nF, which lie between these limits, it is only approximate. At the operating point, $C_{\mu,15}$ = 28.8 pF and $C_{\mu,16}$ = 33.7 pF, 62.5 pF in all, about 17 times the 3.68 pF that the two drivers' own collector-base capacitances add up to (1.70 pF and 1.98 pF). With $f_{T,\mathrm{out}}$ = 60.5 MHz, the mean of 59.3 and 61.6 MHz, and $R_S$ = 47 Ω, the reflected term is at most 56.0 pF, so $C_{\mathrm{eq}}$ is 62.5 pF without load, 83.9 pF with 300 pF, 100.2 pF with 1 nF and 115.9 pF with 10 nF.

In parallel with the node, the negative resistance of Eq. (34) turns the node's admittance $\mathrm{j}2\pi f C_{\mathrm{node}}$ into $\mathrm{j}2\pi f C_{\mathrm{node}} - 2\pi f^2 C_{\mathrm{eq}}/f_{T,\mathrm{drv}} = \mathrm{j}2\pi f C_{\mathrm{node}}\,(1 + \mathrm{j}f/f_{os})$, with

$$
f_{os} = f_{T,\mathrm{drv}}\, \frac{C_{\mathrm{node}}}{C_{\mathrm{eq}}} .
\tag{36}
$$

The integrator thus acquires a second pole, which moves down as the load grows: from 153.7 MHz × 13.43/62.45 = 33.1 MHz without load to 153.7 MHz × 13.43/115.9 = 17.8 MHz with 10 nF. The simulated node impedance confirms Eq. (34). At 6.9 MHz the node's simulated parallel resistance is −7.1 kΩ without load and −4.1 kΩ with 10 nF, against −8.2 kΩ and −4.4 kΩ from Eq. (34). The negative resistance is the same mechanism that makes an emitter follower oscillate when its base is driven from an inductive source. Here the source is the capacitive node, and the result is only a phase lag.

At the crossover, the output stage costs $\arctan(f_c/f_{os})$, 12.9° without load and 22.1° with 10 nF (Table E). Three quantities set this lag: the output transistors' collector-base capacitance, the drivers' $f_T$ and, for large loads, $R_S$, which bounds the reflected capacitance at $1/(2\pi f_{T,\mathrm{out}} R_S)$ however large the load is. A smaller $R_S$ would lower $f_{os}$ further for large loads. This is the phase-margin side of the choice of 47 Ω in Section 5.1 (Table 6).

::: narrow
![Figure 6](figures/fig_pole_plan_designA.png)

*Figure 6. Design A's loop gain $T$ without load and with 10 nF behind the 47 Ω series resistor, simulated (solid lines, Eq. (37)) and from the analytical pole plan, $\beta G_m Z_{\mathrm{node}}$ with the poles of Eqs. (31)–(36) (dashed lines). The grey line in the upper panel is the single-pole limit of Eq. (22), which the loop follows from the dominant pole to near the crossover. In the lower panel the dots mark the simulated crossovers. The dotted lines mark the dominant pole $f_d$ (Eq. (32)) and the output stage's pole $f_{os}$ for each load (Eq. (36)). The yellow band, labelled front-end poles as in the text above, covers the four poles of the front end and the feedback network at 105–152 MHz (Eqs. (25) and (33) and the cascodes' $f_T$). The horizontal line marks a 50° phase margin.*

:::

*Table E. Design A's phase budget at the crossover, computed from the transistors' small-signal parameters (Eqs. (30)–(36), `scripts/pole_plan.py`) and compared with the simulated loop gain (Eq. (37), `scripts/pole_budget.py`). The analytical crossover is where the analytical loop gain $\beta G_m Z_{\mathrm{node}}$ falls to 1, with $Z_{\mathrm{node}}$ including the negative resistance of Eq. (34). As everywhere in this note, the simulated crossover and margin are read at the first point of the 50-point-per-decade sweep where $|T| < 1$. Interpolating between sweep points gives margins 0.5–1.3° higher and crossovers up to 4 % lower.*

| Load | $C_{\mathrm{eq}}$, Eq. (35) | $f_{os}$, Eq. (36) | Crossover, analytical | Lag of the four front-end and feedback poles | Lag of the output stage | Margin, Eq. (30) | Crossover, simulated | Margin, simulated |
|---|---|---|---|---|---|---|---|---|
| none | 62.5 pF | 33.1 MHz | 7.59 MHz | 13.1° | 12.9° | 64.0° | 7.24 MHz | 61.0° |
| 300 pF | 83.9 pF | 24.6 MHz | 7.46 MHz | 12.9° | 16.9° | 60.3° | 7.24 MHz | 55.2° |
| 1 nF | 100.2 pF | 20.6 MHz | 7.35 MHz | 12.7° | 19.6° | 57.7° | 6.92 MHz | 53.1° |
| 10 nF | 115.9 pF | 17.8 MHz | 7.23 MHz | 12.5° | 22.1° | 55.5° | 6.61 MHz | 55.6° |

The analytical budget reproduces the simulated margin within about 5° for every load. It matches exactly for 10 nF and is 3–5° optimistic for the smaller loads. It also follows the trend that matters: the margin falls with the load as $f_{os}$ falls, from 64.0° to 55.5° in the analysis and from 61.0° to 53.1–55.6° in the simulation. Figure 6 shows the same comparison over frequency: the analytical curves follow the simulated ones to within a few degrees up to the crossover.

At the simulated crossover, the simulated front end, node included, has 3–6° more lag than Eqs. (33)–(36) give, and the feedback network has 1° less than Eq. (25) gives. The difference is largest for 300 pF and 1 nF, the loads that Eq. (35) covers only by interpolation, and in the simulation the worst case is 1 nF. Without load, part of the difference is a negative resistance 15 % stronger than Eq. (34) gives, which lowers $f_{os}$. Another part is the input stage, which has 1.6° more lag than Eq. (33) and Q5 give. The rest comes from poles that the budget leaves out, such as the one at the input transistors' own $f_T$, near 400 MHz.

**Why the crossover sits near 7 MHz.** With the poles placed, the crossover follows from the third rule, which puts it as high as the margin allows. Two facts set the limit.

First, $f_{os}$ cannot be moved far. It is set by the output transistors' collector-base capacitance as seen through the drivers, and the drivers are already fast 300 V parts, with $f_T$ ≈ 150 MHz. With 10 nF it sits at 17.8 MHz, and only a larger $C_{\mathrm{node}}$ raises it (Eq. (36)).

Second, $C_{\mathrm{node}}$ acts twice. It sets the crossover, $f_c \propto 1/C_{\mathrm{node}}$ (Eq. (22)), and the output stage's pole, $f_{os} \propto C_{\mathrm{node}}$ (Eq. (36)). The ratio $f_{os}/f_c$, which sets the output stage's lag, therefore grows as $C_{\mathrm{node}}^2$. Raising CC1 and CC2 buys margin quickly, but it lowers the crossover, the loop gain at 2 MHz and the slew rate (Eq. (23)) in proportion.

Table F and Figure 7 show this trade-off for CC1 = CC2 from 0 to 6 pF, with the analytical loop gain of Table E. Without the capacitors, $C_{\mathrm{node}}$ is only the transistors' 7.4 pF. The loop then crosses at 11.7 MHz without load, $f_{os}$ falls to 18.3 MHz without load and to 9.9 MHz with 10 nF, and the margins are 37° and 28° respectively. The transistor capacitance alone therefore does not make a stable integrator for capacitive loads.

With 1.5 pF each, the margin with 10 nF is still only 44°. With 3 pF each, it is 64° without load and 55° with 10 nF. The slew rate is then 2280 V/µs, 1.8 times the 1257 V/µs that a full-power 2 MHz sine needs (Eq. (1)), and the loop gain at 2 MHz is 3.9, or 3.6 in the simulation. With 6 pF each, the margins would grow to 74° and 69°, but the slew rate would fall to 1570 V/µs and the loop gain at 2 MHz to 2.7. That slew rate is close to the 1600 V/µs at which the variant of Section 5.3 distorted by 1.5 % at 2 MHz.

The analysis is 3–5° optimistic for the smaller loads (Table E). Allowing for that, 3 pF is close to the smallest value that keeps 50° for every load, and it keeps the slew rate near twice the requirement.

*Table F. The compensation capacitors' trade-off in design A, from the analytical loop gain of Table E with only CC1 and CC2 changed. The slew rate is the simulated 2278 V/µs of node bp at 3 pF (Section 3.2), scaled by $1/C_{\mathrm{node}}$ (Eq. (23)), and $|T|$ at 2 MHz is given without load. At 3 pF the simulation gives margins of 61.0° and 55.6°, $|T(2\ \mathrm{MHz})|$ = 3.6 and an output slew rate of 2250–2270 V/µs without load.*

| CC1 = CC2 | $C_{\mathrm{node}}$, Eq. (31) | Crossover, Eq. (22) | Crossover, no load / 10 nF | $f_{os}$, no load / 10 nF | Margin, no load / 10 nF | $\lvert T \rvert$ at 2 MHz | Slew rate |
|---|---|---|---|---|---|---|---|
| 0 | 7.4 pF | 14.2 MHz | 11.7 / 9.9 MHz | 18.3 / 9.9 MHz | 37° / 28° | 7.0 | 4120 V/µs |
| 1.5 pF | 10.4 pF | 10.1 MHz | 9.4 / 8.5 MHz | 25.7 / 13.8 MHz | 54° / 44° | 5.0 | 2930 V/µs |
| 3 pF | 13.4 pF | 7.8 MHz | 7.6 / 7.2 MHz | 33.1 / 17.8 MHz | 64° / 55° | 3.9 | 2280 V/µs |
| 4.5 pF | 16.4 pF | 6.4 MHz | 6.3 / 6.2 MHz | 40.4 / 21.8 MHz | 70° / 64° | 3.2 | 1860 V/µs |
| 6 pF | 19.4 pF | 5.4 MHz | 5.4 / 5.3 MHz | 47.8 / 25.8 MHz | 74° / 69° | 2.7 | 1570 V/µs |

::: side
![Figure 7](figures/fig_pole_plan_cc_tradeoff.png)

*Figure 7. The trade-off of Table F, plotted against CC1 = CC2. The upper panel shows the analytical phase margin without load and with 10 nF, and the lower panel shows the slew rate from Eq. (23). The open circles are the simulated values at the chosen 3 pF (dashed line). The grey lines mark the 50° aim and the 1257 V/µs that a full-power 2 MHz sine needs (Eq. (1)).*

:::

**Design B.** Design B has no compensation capacitors. Its node holds only transistor capacitance, 11.7 pF according to the simulated node impedance, to which the mirror outputs Q8 and Q10 contribute twice their collector-base capacitance (Section 3.3). Above the dominant pole its loop gain is $1/[2\pi f\, C_{\mathrm{node}}(R_F + G\, r_{\mathrm{inv}})]$, so $R_F$ takes the place of $1/(\beta G_m)$ in Eq. (22), and Eq. (28) gives the crossover. The node's resistance is 0.76 MΩ, so by Eq. (32) the dominant pole is at 18 kHz and the loop gain at DC is 0.76 MΩ / 1680 Ω = 452, or 53.1 dB (52.9 dB in the simulation).

The output stage is the same as design A's, so Eq. (36) applies with the smaller node: $f_{os}$ = 153.7 MHz × 11.74/62.45 = 28.9 MHz without load and 15.6 MHz with 10 nF. With $R_F$ = 1.5 kΩ, the loop crosses at 7.6 MHz without load, 7.9 MHz with 300 pF and 6.9 MHz with 10 nF, and the simulated margins are 63.1°, 53.8° and 56.0°. These are close to design A's because the same output stage limits both. The two designs differ in what sets the crossover. In design B the crossover can be moved without moving $f_{os}$, because $R_F$ sets the crossover and the transistors set the node, whereas in design A, $C_{\mathrm{node}}$ sets both.

### 3.6 What must be adjusted in each amplifier

The simulations use one set of model parameters, so every quantity comes out exactly at the value that the design sets. A built amplifier, by contrast, inherits the spread of its parts. Most of the design tolerates that spread: the gain is a resistor ratio, and the crossover, the phase margin and the slew rate depend on resistors and capacitors with tolerances of a few per cent (Sections 3.2 and 3.5). A few quantities, however, are differences of nearly equal junction voltages, which vary by tens of millivolts between parts and by about 2 mV/K with temperature. These must be adjusted in each amplifier. Table G lists them with their target, what moves them, how sensitive they are, how to measure them and what to adjust.

*Table G. The quantities that must be adjusted in each built amplifier.*

| Quantity | Target | What moves it | Sensitivity | How to measure it | What to adjust |
|---|---|---|---|---|---|
| Output pair's idle current | 50 mA | the four junctions that the spreader spans, QB's $V_{BE}$, temperature | 10.5 % per 1 % of RB1 (Eqs. (8) and (9)) | 50 mV across RO1 | RB1: 2.2 kΩ plus a 1 kΩ trimmer (2.62–2.83 kΩ in the simulated designs; 10–16 kΩ with MOSFETs, Section 6.2) |
| Clamp's idle current | 5 mA | QC's $V_{BE}$ against the voltage across the link | 12 % per 1 % of RCA (Eq. (15)) | a driver's current, 24.5 mA, as 245 mV across 10 Ω in its collector | RCA: 680 Ω plus a 250 Ω trimmer |
| Output offset | 0 V | the input pairs' mismatch times 40; in design C, the op amp's offset times 40 | 40 mV per 1 mV of mismatch | the output's DC voltage | nothing with the servo of Section 3.4; otherwise a trim of one tail resistor |
| VAS idle current (optional) | 7.0 mA in design A, 6.85 mA in C2 | the VAS transistors' $V_{EB}$: 30 mA/V, 0.9 %/K (Section 3.2) | ±1.3 % moves the 2 MHz distortion between 0.49 % and 0.58 % (Section 5.10) | the distortion at 2 MHz into the intended load, or the drop across REV1, 231 mV | design A: the tail references (±10 V); design C2: the input cascodes' bases (±11.3 V) |
| Current sharing of paralleled modules (Section 5.8) | equal | the compensation capacitors' tolerance and the modules' offsets | ±10 % capacitors spread the currents by ±12 % | each module's current through its series resistor | 2 % C0G capacitors; a servo in each module |
| Gains of the bridge's two sides (Section 5.9) | equal | the inverting side's gain and delay | a mismatch appears as common-mode voltage at the load | the load's common-mode voltage | the inverting stage's gain resistor |

The order of the adjustments matters, because the first two interact. Before the first power-up, RB1 is set to the low end of its range and RCA to the high end, so that the output pair and the clamp start nearly off. The low-voltage rails are applied before the high-voltage rails. The order of the rails at power-up and power-down was not simulated (Section 7). The amplifier then warms up at idle with its heat sink near its working temperature. Next, RB1 is set for 50 mA, then RCA for 5 mA of clamp current, and then RB1 again. This last step is needed because the clamp's current raises the drivers' base-emitter voltages by about $V_T \ln(24.5/19.6)$ = 6 mV each, which lowers the idle current by about 8 %. A full-power burst into the intended load, followed by a check that the idle current returns to 50 mA, then shows whether the thermal coupling of QB and the drivers works (Section 3.1). In the MOSFET version, QB is only partly coupled to the heat sink, as Section 6.2 explains. The same procedure applies to that version, with its wider RB1 range.

---

## 4. How the prototypes were simulated

The circuits were simulated with ngspice-46, run as the shared library that KiCad 10 installs, from the Python scripts in `scripts/`. The basic checks are the operating point, the closed-loop AC response at the load for loads of 0 pF to 10 nF, and the loop gain. The large-signal checks are a ±100 V step with 1 ns input edges into 0 pF, 300 pF and 1 nF, and full-scale sines at 1 MHz and 2 MHz into 0 pF and 300 pF. Each sine run first settles for 45 µs, long enough for the output stage's bias to settle (Section 5.2). Then 10 periods are stored, and the distortion is computed from harmonics 2–10 of the last 4 periods. The remaining checks are the output noise integrated to 10 MHz and to 100 MHz, and overload into 1 nF and 10 nF with the limiter fitted. The Appendix collects the pitfalls of ngspice and of the vendor models met in this work, and it describes the measurement techniques in more detail.

**Models.** The low-voltage transistors use the 2N3904 and 2N3906 cards of LTspice's standard library. The KSC3503, KSA1381, MJE15034, MJE15035, MJE15032 and MJE15033 use the cards that onsemi publishes, which for the first two are Fairchild cards. Each card was checked against its data sheet with the data sheet's own definitions: $f_T$ = |$h_{fe}$| at 1 MHz × 1 MHz, and $C_{ob}$ at $V_{CB}$ = 30 V with the emitter open (`scripts/device_check.py`); Table 4 lists the results. The KSA1381 card gives only 0.30 pF at 30 V, against a typical 3.1 pF in its data sheet (p. 2). Its zero-bias collector capacitance was therefore scaled from 1.147 pF to 11.7 pF, which reproduces 3.1 pF with the card's own grading.

*Table 4. The transistor models against their data sheets.*

| Part | Model $f_T$ (condition) | Data-sheet $f_T$ | Model $C_{ob}$ at 30 V | Data-sheet $C_{ob}$ |
|---|---|---|---|---|
| KSC3503 (NPN, 300 V) | 109 MHz (10 mA, 30 V) | 150 MHz typical (10 mA, 30 V) | 2.59 pF | 2.6 pF typical |
| KSA1381 (PNP, 300 V) | 101 MHz (10 mA, 30 V) | 150 MHz typical (10 mA, 30 V) | 3.10 pF (corrected) | 3.1 pF typical |
| MJE15034 (NPN, 350 V) | 43 MHz (0.5 A, 10 V); 49 MHz (50 mA) | ≥ 30 MHz (0.5 A, 10 V) | 39.5 pF | not specified |
| MJE15035 (PNP, 350 V) | 72 MHz (0.5 A, 10 V); 58 MHz (50 mA) | ≥ 30 MHz (0.5 A, 10 V) | 58.7 pF | not specified |
| MJE15032/MJE15033 (250 V) | 28 / 29 MHz (0.5 A, 10 V) | ≥ 30 MHz | 59.9 pF | not specified |

**The op-amp model.** Design C's THS3001 uses TI's PSpice macromodel (SLOJ001) unchanged. Two of its lines are written for PSpice and could in principle be misread by ngspice. The first is a resistor with a model, `Re 28 29 Rt 50`, whose model `Rt` gives the output stage's 50 Ω bias resistor a temperature coefficient of −0.006 per kelvin. The second is the set of model names, which include the bare type names NPN and PNP. Both were checked rather than assumed (`scripts/ths3001_model_check.py`). The check shows that ngspice-46 loads the file without a warning, reads the resistor as 50 Ω and keeps the model names local to the subcircuit. A copy with a plain 50 Ω resistor and prefixed model names gives the same operating point to six digits: 6.06237 mA of supply current and −1.599 mV of output at a gain of 5. The temperature coefficient would matter only at temperatures other than 27 °C, and no simulation runs at any other temperature.

Compared with its data sheet (TI SLOS217I), the model draws 6.06 mA at ±15 V against 6.6 mA typical (p. 6) and swings from −12.9 V to +12.7 V into 150 Ω against ±12.8 V typical (p. 6). At a gain of 5 with 560 Ω, it reaches 324 MHz with 1.4 dB of peaking, where the data sheet gives 350 MHz (p. 5) and its Fig. 5-27 (p. 12) shows about 0.15 dB of peaking. With the 1 kΩ used in design C, it reaches 200 MHz without peaking. At unity gain it reaches only 252 MHz against 420 MHz, and its slew rate is optimistic, 10 500 V/µs against 6300 V/µs at a gain of 5 (p. 5). Neither difference matters at the gains that design C uses: there the op amp's closed loop costs about 2° of phase at the crossover, and the op amp slews far faster than the node.

**The MOSFET models.** The output MOSFETs of Section 6.2 use onsemi's models for the FQP3P50, FDP5N50NZ and FQP5N50C unchanged, as downloaded from its model library on 6 November 2026 and stored in `sim/models/onsemi/`. Each is a PSpice subcircuit around a BSIM3 core, with lead inductances and their damping resistors, a gate resistance, a drain resistance with a temperature coefficient, a body diode and a controlled source that sets the breakdown voltage.

The core is written as LEVEL=7, PSpice's number for BSIM3 version 3. The scripts set ngspice's PSpice-compatibility mode, which translates LEVEL=7 into ngspice's own BSIM3 (level 8). Since ngspice-46 has no version 3.1 of BSIM3, it runs the cards' VERSION=3.1 as version 3.2.4 and says so in a warning. It also ignores the junction parameter FC, which has no effect here because the cards set the junction capacitance CJ to zero. The drain-source capacitance comes from the separate body diode instead. The level must not be changed to 8 by hand: in the compatibility mode, ngspice reads LEVEL=8 as PSpice's level 8, which is BSIM4, and then ignores TOX, NCH and five other parameters of the card. The FQP5N50C card lacks the closing parenthesis of its model statement, which ngspice accepts with the same warnings as the other two cards. Table 53 (Section 6.2) compares the three models with their data sheets (`scripts/fet_model_check.py`).

**Loop gain.** The loop is broken between the output-stage node and $R_F$, and the loop gain is found by Middlebrook's double injection. A voltage injection gives $T_v$ and a current injection gives $T_i$, and the true loop gain is

$$
T = \frac{T_v T_i - 1}{T_v + T_i + 2} ,
\tag{37}
$$

which is exact for a loop broken at any point.

**Operating points.** These circuits have high gain and ±120 V rails, and ngspice's own search for the DC solution sometimes failed in decks that contain injection sources or op-amp models. Every deck is therefore started from the operating point of the ordinary closed-loop circuit at the same input voltage, passed as a `.nodeset`. Without a seed, ngspice finds the same operating point at −100 V and at +100 V of output, with the bias spreader at 2.67 V, so no latch-up state appeared.

**What is not modelled.** The simulations include no temperature variation or thermal coupling, no safe-operating-area or second-breakdown limit, no layout or wiring parasitics, no supply impedance, and no part-to-part spread.

---

## 5. Results

Table 5 compares the two designs with benchmark 1's published specification. Figures 8–11 show the frequency response, the step response, the response to a full-power sine and design A's loop gain. Sections 5.1–5.6 explain what limits each figure of merit and what the simulations revealed along the way.

*Table 5. Simulated performance of the two designs, with a 47 Ω series output resistor, ±120 V rails and the current limiter fitted, against benchmark 1's specification (Section 2).*

| | Benchmark 1 (specification) | Design A (voltage feedback) | Design B (current feedback) |
|---|---|---|---|
| Output range | ±130 V | ±100 V (clips at about ±113 V, at 100 kHz into 300 pF) | ±100 V |
| Small-signal bandwidth, no load | DC–10 MHz typical | 13.2 MHz | 13.2 MHz |
| Small-signal bandwidth into 300 pF | at most 2.65 MHz, set by its 200 Ω (Eq. (5)) | 11.0 MHz | 11.5 MHz |
| Response at 2 MHz into 300 pF | −1.95 dB or worse | −0.10 dB | −0.11 dB |
| Phase margin for loads of 0 pF to 10 nF | — | 53–61° | 53–63° |
| Slew rate, ±100 V step, no load | 1400 V/µs | 2250–2270 V/µs | 6900–7100 V/µs |
| Slew rate into 300 pF | — | 2200–2260 V/µs | 3900–4500 V/µs |
| Overshoot and 1 % settling into 300 pF | "no overshoot" | ≤ 0.2 %, 140 ns | ≤ 0.3 %, 120–180 ns |
| 2 MHz, ±100 V input range, into 300 pF | — | 98.3 V amplitude, 0.48 % THD | 98.3 V, 1.28 % THD |
| 1 MHz into 300 pF | — | 0.45 % THD | 0.72 % THD |
| Output current | 300 mA continuous | limited at about 0.9–1.2 A peak | about 1.6–1.8 A peak (Section 5.4) |
| Output noise | about 2.5 mV rms | 0.44 mV rms to 10 MHz | 0.20 mV rms to 10 MHz |
| Output offset | ±100 mV typical | 52 mV (1.6 mV with the servo) | 38 mV |
| Output resistance | about 200 Ω | 47 Ω | 47 Ω |
| Power at idle / at 2 MHz full swing into 300 pF | 250 W mains rating | 24.5 W / 46.6 W | 20.7 W / 45.2 W |
| Dissipation per output transistor at that condition | — | 14.4 W (NPN), 12.8 W (PNP) | 14.1 W, 12.3 W |

The figures in benchmark 1's column are taken from its manual (p. 6) and data sheet (p. 2). The offsets listed for the two designs are those of the models, which have no part-to-part spread, so a built amplifier will differ.

:::: pair
::: half
![Figure 8](figures/fig1_frequency_response.png)

*Figure 8. Closed-loop gain at the load, relative to its DC value, for designs A and B without load and with 300 pF behind the 47 Ω series resistor. The dotted line is the response of the 200 Ω, 300 pF filter of Eq. (5) alone, which is an upper bound for benchmark 1 with its 200 Ω output resistance. The vertical line marks 2 MHz. Section 5.1 discusses this figure.*

:::

::: half
![Figure 9](figures/fig2_step_300pF.png)

*Figure 9. Voltage across 300 pF for a −100 V to +100 V step, for design A, for design B, and for design A with an LT1028-class unity-gain buffer in series with its input (Section 5.6).*

:::
::::

:::: pair
::: half
![Figure 10](figures/fig3_sine_2MHz_300pF.png)

*Figure 10. Voltage across the load and output current through the 47 Ω series resistor for design A driving 300 pF at 2 MHz with the full ±100 V input range. The current peaks at 0.365 A as the voltage crosses zero (Eq. (2)). Section 5.5 discusses the stress this places on the output transistors.*

:::

::: half
![Figure 11](figures/fig4_loop_gain_designA.png)

*Figure 11. Loop gain of design A from Eq. (37), without load, with 300 pF and with 10 nF behind the 47 Ω series resistor. The crossover stays at 6.6–7.2 MHz and the phase margin at 55–61° for all three loads (Section 5.1).*

:::
::::

### 5.1 Capacitive loads and the series resistor

An emitter follower's output impedance rises with frequency, because its current gain falls as $f_T/f$. When the follower drives a capacitor, this rising impedance and the capacitance can form a resonance near the loop's crossover. The series resistor $R_S$ isolates the capacitor from the loop, because at high frequency the amplifier sees $R_S$ whatever the capacitance. The loop-gain simulations of Table 6 make the choice of $R_S$ quantitative.

*Table 6. Phase margin for each series resistor and load, for the variant of design A with 10 mA tail currents, 200 Ω collector loads, 6 pF dominant-pole capacitors and 150 Ω between the drivers' emitters (Section 5.3).*

| Series resistor | No load | 100 pF | 300 pF | 1 nF | 10 nF | Bandwidth into 300 pF | Response at 2 MHz into 1 nF |
|---|---|---|---|---|---|---|---|
| 33 Ω | 51° | 49° | 42° | 41° | 46° | 15.9 MHz, 1.4 dB peaking | −0.57 dB |
| 47 Ω | 51° | 49° | 45° | 44° | 47° | 14.5 MHz, no peaking | −1.18 dB |
| 100 Ω | 51° | 49° | 47° | 49° | 49° | 6.6 MHz | −4.0 dB |

The 47 Ω resistor removes the peaking into 300 pF and costs only 0.13 dB at 2 MHz (Table 2), so it is used in both designs. With its 3 pF capacitors, design A keeps 53–61° of phase margin for every load from 0 pF to 10 nF (Figure 11).

Two alternatives helped little or not at all. Taking the feedback from the drivers' midpoint, which leaves the output transistors outside the loop as in benchmark 1 (Section 2), raised the margin with 300 pF behind 33 Ω only from 41.7° to 45.5°. The improvement is small because at 10 MHz the output transistors' current gain is only $f_T/f$ ≈ 4–7, so the load is reflected back into the drivers. A Zobel network of 22 Ω and 2.2 nF from the output-stage node to ground even lowered the margin, to 31–38°.

The output transistors' speed is what makes a 47 Ω resistor sufficient. With a generic 30 MHz power-transistor card in place of the MJE15034/MJE15035, the phase margin with 300 pF behind 33 Ω falls to 4°. This is one reason to prefer the MJE15034/MJE15035 over slower 250–260 V audio parts.

**What the 47 Ω costs.** Into a load above about 260 pF, $R_S$ and the load, not the amplifier, set design A's small-signal bandwidth, $1/(2\pi R_S C_L)$. The 47 Ω that keeps the loop stable therefore makes design A about five times slower into 10 nF to 1 µF than benchmark 2, whose fast mode has about 10 Ω behind its output (Section 2.1). A smaller $R_S$ lets each output transistor reflect more capacitance onto the drivers, up to $1/(2\pi f_{T,\mathrm{out}} R_S)$ (Eq. (35)). Simulated with 10 Ω, design A's margin falls to 32.0° with 1 nF, where the response peaks by 4.7 dB. With the compensation capacitors raised from 3 pF to 5.6 pF, it keeps at least 53.2° for every load up to 1 µF and matches benchmark 2's small-signal bandwidth into large loads, but its full-power 2 MHz sine into 300 pF reaches only 94.9 V with 1.90 % distortion, and its slew rate falls to about 1680 V/µs (Table 3). A smaller $R_S$ also weakens the protection of Section 5.13: a short behind 10 Ω dissipates 99–128 W at about 110 V instead of 69–75 W at 62–77 V, and a full-scale step into a large capacitor starts at 207 V instead of 162 V (Section 2.1). The 47 Ω thus suits the 2 MHz specification into small loads, and 10 Ω with 5.6 pF suits small, fast modulations of large stacks, provided the supervisor of Section 5.19 is fitted and full-scale steps into large capacitors are limited.

A 47 Ω resistor is also close to the value that damps the piezo's own resonance best. Van Spengen's application note on damping gives the optimum series resistor as $R_{a,\mathrm{mid}} = 2\sqrt{C_m L_m / [C_0(4C_0 + C_m)]}$ ("Driving piezoelectric actuators with high voltage amplifiers, Part II", p. 6). Here $C_0$ is the piezo's clamped capacitance, and $L_m$ and $C_m$ are the inductance and capacitance of its motional branch. Since $L_m C_m = 1/\omega_r^2$, this simplifies to

$$
R_{a,\mathrm{mid}} = \frac{2}{\omega_r C_0 \sqrt{4 + C_m/C_0}} \approx \frac{1}{2\pi f_r C_0} ,
\tag{38}
$$

where $f_r$ is the resonance frequency. For a 1 nF piezo resonating at 2–5 MHz, Eq. (38) gives 80–32 Ω.

The cable between $R_S$ and the load adds capacitance and inductance of its own, and Section 5.18 treats it.

### 5.2 The drivers' link at full power

As Section 3.1 showed, the link between the drivers' emitters must carry the output transistors' collector-base charge from d1 to d2 on both edges, and CDD cannot carry this charge on average. At full swing and 2 MHz this charge amounts to an average current of 29.9 mA (Eq. (13)). Whatever part of this current the link's resistive paths cannot carry slowly charges CDD, so a full-power run must last long enough for the voltage across the link to settle. Every full-power result in this note is therefore taken after 45 µs of settling (Section 4). Table 7 and Figure 12 show runs of 1000 periods (500 µs) at 2 MHz with the full ±100 V input range, for three versions of the link and for the clamp version without CDD (`scripts/cdd_long_runs.py`).

::: narrow
![Figure 12](figures/fig14_link_long_runs.png)

*Figure 12. Design A at 2 MHz with the full ±100 V input range, period by period over 500 µs: (a) the mean voltage across the link between the drivers' emitters and (b) the NPN output transistor's dissipation. The curves show $R_D$ = 68 Ω alone (red), $R_D$ = 33 Ω (green) and $R_D$ = 68 Ω with the clamp of Figure 2 (blue), each with 300 pF (solid) and without load (dashed). CDD is 1 µF in all six runs.*

:::

*Table 7. The drivers' link at full power (2 MHz, ±100 V input range) in the 1000th period, or in the 100th for the clamp version without CDD, from `scripts/cdd_long_runs.py`.*

| | $R_D$ = 68 Ω alone | $R_D$ = 33 Ω | $R_D$ = 68 Ω with the clamp | the clamp without CDD |
|---|---|---|---|---|
| Drivers' standing current at idle | 18.9 mA | 38.7 mA | 24.5 mA | 24.5 mA |
| Voltage across the link at idle, and settled without load / with 300 pF | 1.285 V; 2.053 / 2.100 V | 1.284 V; 1.330 / 1.335 V | 1.284 V; 1.349 / 1.355 V | 1.284 V; 1.367 / 1.380 V |
| Time to settle within 1 mV | about 420 µs | 13–14 µs | 18–19 µs | one period |
| Ripple across the link, peak to peak | 2.8–2.9 mV | 3.0–3.1 mV | 2.7–2.9 mV | 308–331 mV |
| Current through both output transistors at once, mean / largest, without load | 368 / 445 mA | 58 / 120 mA | 65 / 128 mA | 75 / 221 mA |
| The same with 300 pF | 279 / 417 mA | 11 / 83 mA | 13 / 91 mA | 22 / 119 mA |
| Each output transistor, NPN / PNP, without load | 44.5 / 44.2 W | 7.4 / 7.2 W | 8.2 / 8.0 W | 9.8 / 8.7 W |
| The same with 300 pF | 46.0 / 45.0 W | 14.1 / 12.6 W | 14.4 / 12.8 W | 16.1 / 13.3 W |
| Each driver at full drive, without load / with 300 pF | not recorded | 4.9 / 5.2 W | 3.9 / 4.4 W | 4.4 / 5.0 W |
| Distortion at 2 MHz, without load / with 300 pF | 0.80 / 0.92 % | 0.44 / 0.50 % | 0.44 / 0.48 % | 0.35 / 0.56 % |

The version with $R_D$ = 68 Ω alone drifts as Eq. (14) predicts. The 11 mA shortfall charges the 1 µF, and the voltage across the link at first rises by about 7 mV per period. It settles 0.77–0.82 V higher after about 300 µs. The two output transistors then conduct 0.28–0.37 A at the same time. Each of them dissipates 44–46 W, three times the class-AB value, and the distortion nearly doubles. A run of ten periods shows only the start of this drift, because by then the NPN output transistor's dissipation has risen by only 1–2 W of the 30–38 W it eventually gains. This is why the full-power runs settle for 45 µs first.

Both remedies stop the drift. With $R_D$ = 33 Ω the link settles 46–51 mV higher within 14 µs. With the clamp it settles 65–71 mV higher within 19 µs, after which the NPN and PNP output transistors dissipate 14.4 W and 12.8 W into 300 pF. Compared with the lower resistor, the clamp costs the output pair 0.3–0.8 W more, because its link settles 20 mV higher. In return it saves each driver 1.7 W at idle and 0.8–1.0 W at full drive, which keeps the drivers' junctions about 30 K cooler at idle (Section 3.1).

The last column of the table is the clamp version with CDD removed. The clamp then carries the edge current itself. The link swings by about a third of a volt in every period, and the current through both output transistors peaks at 119–221 mA. The stage remains stable and settles within a period, but into 300 pF it dissipates more, and its distortion is 0.56 % instead of 0.48 %. Without load its distortion is lower, at 0.35 %, because the bias rises on every edge and the output stage spends longer in class A. CDD is therefore what holds the bias steady within each period, and its value follows from the ripple it leaves (Eq. (16)).

The MOSFET version of Section 6.2 has no clamp. Its 430 Ω link carries 19.6 mA, and in runs of 500 µs the link settles 72–74 mV higher within 25 µs.

The bridges of Section 5.9 swing each side by only ±50 V on ±65 V rails, so by Eq. (12) their collector-base charge is 8.7 nC per period, or 17.4 mA at 2 MHz. The resistor $R_D$ alone nearly carries this current; even so, the bridges keep the clamp, because they use the shared output stage.

### 5.3 Distortion and slew headroom

A full-scale sine at 2 MHz needs 1257 V/µs (Eq. (1)). With 6 pF dominant-pole capacitors, 10 mA tail currents and 200 Ω load resistors, design A slews at about 1600 V/µs. The signal then uses about 80 % of the slew limit, and the distortion is 1.5 % at 2 MHz and 0.18 % at 1 MHz. Doubling the tail current to 20 mA and halving the load resistors keeps the VAS currents of Eq. (19) the same but halves the input stage's transconductance. Together with 3 pF capacitors in place of the 6 pF ones, these changes lower the crossover of Eq. (22) from about 10.6 MHz to 7.8 MHz and raise the slew rate to 2250 V/µs (Sections 3.2 and 3.5). The distortion at 2 MHz then falls to 0.48 % (Table 5).

Design B slews about twice as fast, yet its distortion is higher, 1.28 % at 2 MHz and 0.72 % at 1 MHz into 300 pF. Its inverting input carries the feedback current, up to 100 V / 1.5 kΩ = 67 mA, through transistors that idle at a few milliamperes. Its low-frequency loop gain is also lower, 52 dB against 56 dB. For a piezo actuator, whose own hysteresis is far larger, either distortion figure is small. For an electro-optic modulator, design A is the better choice because of its linearity.

### 5.4 Current limiting and overload

With the limiter fitted, design A limits at 0.89 A peak when driven to full scale at 2 MHz into 1 nF, and it delivers an amplitude of 66.7 V with 6.8 % distortion. Each output transistor then dissipates about 25 W. Into 10 nF the amplifier limits at 1.2 A peak. A ±100 V step into 10 nF therefore slews at 115–124 V/µs, which is the limit current divided by the capacitance. The limiter leaves the response into 300 pF unchanged.

In design B the limiter transistors are weaker than the current mirrors that feed the high-impedance node. As a result, a ±100 V step into 1 nF slews at 1560–1810 V/µs, which corresponds to 1.6–1.8 A of output current. Design B would need the mirrors' current to be limited as well.

Foldback limiting, which lowers the permitted current as the transistor voltage rises, is the usual way to keep an output stage inside its safe operating area. It does not suit capacitive loads. With a capacitive load the current peaks at zero output voltage, exactly where the transistor voltage is highest, so foldback would cut the current just where it is needed (Fleming, Rev. Sci. Instrum. 80, 104701 (2009), p. 104701-3). A fold-back that acts on the current and voltage averaged over about 10 µs avoids this objection, within a narrow window (Section 5.13). Section 5.13 works out what a sustained short does to the output stage and how fast an additional shutdown must act.

### 5.5 The output transistors' safe operating area

The largest instantaneous stress in design A at 2 MHz into 300 pF is 48.4 W in the NPN output transistor, at 164 V and 0.30 A. This is close to the 55.6 W of Eq. (4), and the series resistor and the class-AB sharing account for the difference. The average dissipation is only 14 W, but bipolar transistors fail by second breakdown at high voltage, not only by heat. The MJE15034's safe-operating-area plot (Fig. 2, p. 2, case at 25 °C) allows about 0.22 A at 100 V, 0.08 A at 150 V, 0.07 A at 164 V and 0.04 A at 200 V in DC operation. Its 100 ms curve allows about 0.46 A at 100 V and 0.12 A at 164 V (read off the plot). The simulated 0.30 A at 164 V is therefore 4 times the DC rating and 2.5 times the 100 ms rating. This peak lasts about 100 ns and recurs every 0.5 µs. The data sheet gives no curve for such pulses, so whether the part survives continuous full-power operation at 2 MHz into 300 pF cannot be read from it.

In principle, a second output pair in parallel, each pair with its own 1 Ω emitter resistors, halves each transistor's share. The simulation keeps the total idle current at 50 mA, 25 mA in each pair, with $R_{B1}$ = 2620 Ω, and re-sets the clamp's $R_{CA}$ to 702 Ω so that the clamp carries 5 mA at the lower voltage across the link. The second pair doubles the collector-base charge that the drivers' link must carry, to 30 nC per period or 60 mA at 2 MHz (Eq. (13)), and the drivers' standing current of about 23 mA covers less than half of it. With two pairs, the distortion at 2 MHz into 300 pF rises from 0.48 % to 0.83 % and the supply power from 46.6 W to 71.9 W, while the phase margin falls from 53–61° to 46–53°. The peak dissipation per transistor falls only from 48.4 W to 38.2 W. Paralleling therefore needs stronger drivers as well, for example MJE15034/MJE15035 in the driver positions, with a standing current that covers the charge of Eq. (13). Before relying on one pair, the alternatives are to ask onsemi for pulsed safe-operating-area data or to test the stage at full drive into 300 pF while monitoring the case temperature.

Power MOSFETs have no second breakdown, which is why piezo drivers often use them. Their capacitance is much larger, however. Müller reports 220 pF of combined output capacitance for an MTP2P50E/IRF830 pair (Rev. Sci. Instrum. 76, 084701 (2005), p. 1 of arXiv:physics/0506050), which is more than the 100 pF of a typical electro-optic modulator. Such a capacitance would cost much of the speed shown here.

### 5.6 Where the op amp belongs

An op amp of the LT1028 class is too slow for the signal path. The simulation models one as a unity-gain follower with 15 V/µs in series with design A's input, although the real LT1028 needs a noise gain of at least 2. The ±100 V step into 300 pF then slews at 637–669 V/µs and takes 265 ns from 10 % to 90 % (Figure 9), as Eq. (6) predicts. A buffer with 400 V/µs leaves design A's 2200–2290 V/µs unchanged.

As a DC servo, by contrast, the same op amp does what it is good at. With a 3 mV input offset added to design A, the output offset is −70.7 mV. With the servo, whose op amp has 40 µV of offset, the output offset is 1.6 mV, which is 40 × 40 µV. The servo leaves the response unchanged, with 13.2 MHz of bandwidth without load and −0.10 dB at 2 MHz into 300 pF. Its proportional path changes the closed-loop gain by 0.12 %, to 39.94 instead of 39.99, and a differential integrator with two capacitors would remove that change.

### 5.7 In-production substitutes for the KSC3503 and KSA1381

The KSC3503 and KSA1381, which fill the eight 300 V small-signal positions of each design, have been discontinued by onsemi (Section 7, item 1). This section tests what can replace them.

**The candidate.** Diodes' FZT458/FZT558 pair is rated at 400 V and 300/200 mA, and it can dissipate 2 W in SOT-223 on 25 × 25 mm of 2 oz copper or 3 W on 50 × 50 mm. Both parts have $f_T$ ≥ 50 MHz at 10 mA and 20 V and $C_{obo}$ ≤ 5 pF at 20 V. These figures are from the FZT458 data sheet (DS33133 Rev. 7-2, March 2026, pp. 2 and 4) and the FZT558 data sheet (DS33139 Rev. 6-2, April 2026, p. 4). Both product pages list process-change notices from 2025, so the parts are in production. Diodes publishes Zetex SPICE cards for both. The FZT458 card gives 73 MHz and 2.70 pF at 20 V, and the FZT558 card gives 86 MHz and 4.77 pF. The PNP therefore has about 35 % more collector capacitance than the KSA1381, which has 3.54 pF at 20 V. The FZT458's safe operating area is simply its 2 W power limit, 20 mA at 100 V, with no visible second-breakdown derating (data sheet, Fig. 1, p. 3).

**The positions differ.** The positions fall into three groups, and the dissipation check of every 300 V transistor (`check_ss_power` in `scripts/hvamp_sim.py`) shows why the grouping matters.

1. *Cascodes at a fixed voltage.* These are design A's input cascodes, and design B's input cascodes and mirror inputs. They carry a constant current at a constant voltage and dissipate 1.07 W each in design A and 0.55–0.8 W in design B. Their capacitance hardly matters, because their collectors do not move.
2. *Transistors whose collector swings with the output.* These are design A's VAS cascodes and design B's mirror outputs, which dissipate 0.8–1.1 W each. Their collector capacitance sits on the high-impedance node, and it varies with the voltage across it.
3. *The drivers.* They dissipate 2.9 W at idle and 4.3–4.4 W at full drive at 2 MHz into 300 pF, more than any SOT-223 part can take. The extra power at full drive is the cost of recharging the output transistors' collector-base capacitance $\bar C_{cb}$ through the full swing once per cycle:

$$
\Delta P_{\mathrm{drv}} \approx f\, \bar C_{cb}\, V_{pp}\, \bar V_{CE} ,
\tag{39}
$$

where $V_{pp}$ = 200 V is the swing and $\bar V_{CE}$ ≈ 120 V is the driver's mean collector-emitter voltage. With $\bar C_{cb}$ ≈ 45 pF for the MJE15034/MJE15035 (Table 4), Eq. (39) gives $2\times10^{6} \times 45\times10^{-12} \times 200 \times 120$ = 2.2 W, which is the heat the charge would add to drivers idling at a low current. The simulated rise is smaller, 1.4 W, because the drivers already idle at 24.5 mA, close to the 29.9 mA that the charge needs on average (Eq. (13)). Part of the charge therefore flows within their standing current.

*Table 8. Design A with different sets of 300 V small-signal transistors, each version with the 47 Ω series resistor and the current limiter, and with its bias reset to 50 mA.*

| Version | Input cascodes | VAS cascodes | Drivers | Phase margin, 0 pF to 10 nF | Bandwidth, no load / 300 pF | Slew into 300 pF | THD into 300 pF at 2 / 1 MHz | Each driver, idle / full drive |
|---|---|---|---|---|---|---|---|---|
| A (Table 5) | KSC3503/KSA1381 | KSC3503/KSA1381 | KSC3503/KSA1381 | 53–61° | 13.2 / 11.0 MHz | 2200–2260 V/µs | 0.48 / 0.45 % | 2.9 / 4.3–4.4 W |
| A1 | FZT458/FZT558 | KTC3503/KTA1381 | KTC3503/KTA1381 | 51–59° | 13.2 / 11.0 MHz | 2200–2260 V/µs | 0.47 / 0.45 % | 2.9 / 4.3–4.4 W |
| FZT in both cascode positions | FZT | FZT | KTC/KTA | 52–59° | 13.2 / 11.0 MHz | 2160–2200 V/µs | 0.92 / 0.58 % | 2.9 / 4.4 W |
| FZT throughout, one driver per side | FZT | FZT | FZT | 44–56° | 12.6 / 11.0 MHz | 1550 (up) / 2090 (down) V/µs, 6.2 % overshoot | 1.09 / 0.61 % | 2.9 / 4.3–4.5 W, beyond SOT-223 |
| A2 | FZT | FZT | two FZT per side, $R_D$ = 100 Ω | 54–62° | 9.6 / 9.1 MHz | 1780–1830 V/µs | 1.31 / 0.83 % | 1.1 / 2.1 W |

*How the numbers are derived.* Each row is a full run of `scripts/swap_runs.py`. The KTC3503/KTA1381 rows are simulated with the Fairchild KSC3503/KSA1381 cards, because KEC's data sheets give the same figures (Section 7, item 1). The runs also give three figures for design A2 that the table does not list: it draws 47.8 W at full drive into 300 pF, it has 0.42 mV rms of noise to 10 MHz, and its response at 2 MHz into 300 pF is −0.10 dB.

![Figure 13](figures/schematic_designA2_drivers.png)

*Figure 13. Design A2's driver stage, which replaces Q13, Q14 and RD of Figure 2. It has two FZT458 and two FZT558 drivers, each with a 4.7 Ω emitter resistor, and RD is raised to 100 Ω. Nodes d1 and d2 drive the output transistors' bases in Figure 2, and bp and bn come from the front end.*

In this driver stage (Figure 13), with $R_D$ = 100 Ω, Eq. (11) gives $1.284\ \mathrm{V}/100\ \Omega$ = 12.8 mA through $R_D$. With the clamp's 5.0 mA and its divider's 0.7 mA added, the drivers' standing current is 18.5 mA, or 9.25 mA per driver, which keeps each SOT-223 at 1.1 W at idle (Table 8). On its own, $R_D$ = 100 Ω would carry far less than the 29.9 mA that the output pair's collector-base charge needs at 2 MHz (Eq. (13)). The clamp carries the rest, and in simulation A2's link settles like design A's.

**Why the paired drivers need emitter resistors.** Two transistors in parallel share their current only as well as their base-emitter voltages match. A difference $\Delta V_{BE}$ between two paired drivers moves the current between them by $\Delta I/I \approx \Delta V_{BE}/[I\,(R_E + r_e)]$, where $R_E$ = 4.7 Ω is the emitter resistor and $r_e$ = 25.9 mV / 9.25 mA = 2.8 Ω is the driver's intrinsic emitter resistance. A 5 mV mismatch then shifts 7 % of the current, against 19 % without the resistors. The resistors also stop a hotter driver, whose $V_{BE}$ falls by about 2 mV/K, from taking ever more of the current. Their value is not critical: any value in the range 3.3–10 Ω serves, and at idle they drop only 43 mV.

::: side
![Figure 14](figures/fig5_parts_step_300pF.png)

*Figure 14. Voltage across 300 pF for a −100 V to +100 V step, for design A with KSC3503/KSA1381-class parts throughout, for design A1 with FZT458/FZT558 input cascodes, and for design A2 with FZT458/FZT558 parts throughout and two drivers per side. Design A1's curve lies on design A's.*

:::

The FZT458/FZT558 cost nothing in the fixed-voltage positions, where design A1 is indistinguishable from design A (Table 8, Figure 14). In the swinging positions, the FZT558's larger and more voltage-dependent collector capacitance doubles the distortion at 2 MHz, to 0.92 %. Section 5.10 shows why a change in that capacitance matters so much: design A's 0.48 % relies on its VAS cancelling most of the third harmonic that the node's voltage-dependent capacitance produces.

With FZT parts throughout and one driver per side, the PNP side slews 25 % slower than the NPN side, and the drivers would need 4.3–4.5 W. Doubling the drivers spreads that heat, to 2.1 W each at full drive, but it adds their capacitance to the high-impedance node. Design A2 therefore crosses over lower, at 5.0–5.5 MHz. Its bandwidth is 9.6 MHz, its slew rate 1800 V/µs and its distortion at 2 MHz 1.3 %. The bandwidth and slew rate are still at or above benchmark 1's 10 MHz typical and 1400 V/µs, and the response is flat at 2 MHz into 300 pF.

Design B behaves the same way. Design B1 has FZT parts in its input cascodes and mirror inputs and KTC/KTA-class parts in its mirror outputs and drivers. It keeps 50–60° of phase margin, a bandwidth of 13.8 / 11.5 MHz, 4050–4500 V/µs into 300 pF and 1.33 % distortion at 2 MHz. FZT parts in the mirror outputs raise the distortion to 1.80 %, and FZT parts throughout lower the margin to 40–52° with 6–8 % overshoot.

**What to buy.** The FZT458/FZT558 can be used for the fixed-voltage cascodes. For the four transistors in each amplifier that swing with the output or drive the output pair, a KSC3503/KSA1381-class TO-126 pair keeps the full performance (designs A1 and B1). The alternative is design A2, which uses only parts whose production status is confirmed.

**Copper area for the SOT-223 parts.** Each SOT-223 needs enough copper for its dissipation. On 25 × 25 mm of 2 oz copper ($R_{\theta JA}$ = 62.5 K/W, data sheet, p. 2), a 1.07 W input cascode runs 67 K above ambient, and on 50 × 50 mm (41.7 K/W) it runs 45 K above ambient. Design A2's drivers at 2.1 W need the 50 × 50 mm area and run 88 K above ambient, which leaves 37 K of margin to 150 °C at 25 °C ambient. Air flow, or a thermal connection from their collector pads to the heat sink, is advisable.

The copper is also a capacitance, and whether it matters depends on which collector it sits under. Under a driver's collector it does no harm, because the drivers' collectors sit at the rails. Under an input cascode's collector it loads the node that drives the voltage amplifier, where Section 3.2 allows about 10 pF. An area of 25 × 25 mm over a ground plane 1.6 mm below forms about 16 pF in FR-4 ($\varepsilon_r$ ≈ 4.5), so the plane should be cut away beneath it. The VAS cascodes' collectors are the high-impedance node itself, so SOT-223 parts there would add their copper's capacitance to the node's 14 pF. This is one more reason, besides the doubled distortion described above, to keep TO-126 parts with floating heat sinks in those two positions.

### 5.8 Four modules in parallel for 1 nF at full swing

A 1 nF load at ±100 V and 2 MHz draws 1.26 A peak (Eq. (2)). In one module the output transistor would then see 1.1 A at 167 V (Eq. (4)), about 17 times the MJE15034's DC safe-operating limit at that voltage (Section 5.5). The simplest remedy is to share the current among complete copies of the amplifier. Four copies of design A1 are connected in parallel (Figure 15), each with its own feedback network and its own 47 Ω series resistor, and all are driven from one 50 Ω input termination. The load then sees 47 Ω / 4 = 11.75 Ω, which with 1 nF gives a corner of 13.5 MHz by Eq. (5). Each module carries a quarter of the current, about 0.31 A. That is the stress a single module already carries into 300 pF, so nothing inside a module changes.

To test the effect of tolerances, module 1 is given a 2.7 pF compensation capacitor and a +3 mV input offset, and module 2 a 3.3 pF capacitor and a −3 mV offset, which corresponds to ±10 % and ±3 mV. Table 9 gives the results with nominal and with mismatched modules, and Figure 16 shows the mismatched set at full swing.

![Figure 15](figures/schematic_four_modules.png)

*Figure 15. Four design-A1 modules in parallel for 1 nF. X1–X4 are complete amplifiers (Figures 2 and 3 with A1's parts), each with its own RF and RG and its own 47 Ω series resistor into the common load node. All run from the same ±120 V and ±12 V rails, which are not drawn.*

*Table 9. Four design-A1 modules in parallel, simulated with `scripts/parallel_sim.py`, with the numbers printed by `scripts/parallel_table.py`.*

| | Four nominal modules | Modules 1 and 2 mismatched |
|---|---|---|
| Phase margin of module 1, with the others active: no load / 1 nF / 10 nF | 56.1° / 55.2° / 54.0° (crossover 6.6 MHz) | — |
| Bandwidth at the load: no load / 300 pF / 1 nF / 3 nF | 13.2 / 13.8 / 12.0 / 5.5 MHz | — |
| Response at 2 MHz into 1 nF / 3 nF | −0.04 dB / −0.68 dB | — |
| ±100 V step into 1 nF | 81 / 78 ns from 10 % to 90 %, 2240–2320 V/µs, ≤ 0.5 % overshoot, within 1 % in 130–133 ns | same |
| ±100 V step into 3 nF | 1250–1320 V/µs, set by the limiters (4 × 0.94 A) | same |
| 2 MHz, ±100 V input range, into 1 nF | 99.0 V amplitude, 0.46 % THD | 99.0 V, 0.46 % THD |
| Current per module at 2 MHz (amplitude) | 0.311 A each | 0.348 / 0.274 / 0.311 / 0.311 A, phases within 1.6° |
| Worst instant in a module's NPN output transistor | 43.8 W at 169 V and 0.26 A | 46.0 W at 165 V and 0.28 A |
| Supply power at idle / at 2 MHz full swing into 1 nF | 98 W / 171 W | 98 W / 171 W |
| Output noise to 10 MHz, with 1 nF | 0.22 mV rms | — |
| DC current between modules | 0 | ±2.55 mA |

::: side
![Figure 16](figures/fig6_four_modules_1nF.png)

*Figure 16. Voltage across the load and output current of each module for four design-A1 modules driving 1 nF at 2 MHz with the full ±100 V input range, with modules 1 and 2 mismatched as in Table 9.*

:::

**Why each loop stays stable.** At high frequency each module drives its own 47 Ω into a load node that the other three hold through 47 Ω / 3 = 15.7 Ω. Each module therefore sees about 63 Ω of resistance, whatever the capacitance. Its phase margin is 54–56° for every load from 0 pF to 10 nF, slightly better than that of one module alone (Figure 11).

**How evenly the modules share.** The ±10 % compensation capacitors spread the 2 MHz currents by ±12 % (0.274–0.348 A) and their phases by 1.6°. The distortion is unchanged, and the largest instantaneous dissipation in an output transistor rises by 5 %. The ±3 mV offsets drive $40 \times 3\ \mathrm{mV}/47\ \Omega$ = 2.55 mA of DC current from one module into another, which is harmless. C0G capacitors of 2 % tolerance should narrow the spread at 2 MHz, and a DC servo on each module would remove the offset currents.

**Noise.** The output noise falls to 0.22 mV rms, half of one module's 0.45 mV, because the four modules' noise is uncorrelated and their average therefore carries $1/\sqrt{4}$ of it.

**Heat.** At full drive into 1 nF the amplifier draws 171 W, about 43 W per module. This is the 98 W drawn at idle plus the signal power, which Eq. (3) estimates at 96 W and which the class-AB sharing lowers. Keeping each module's heat sink within 30 K of ambient needs about 0.7 K/W per module, which means forced air. The ±120 V rails must deliver about 0.7 A on average and peaks of 1.26 A at 2 MHz, and every module needs local decoupling.

**Why whole modules rather than more output pairs.** Paralleling only the output transistors would save three input stages, gain stages and feedback networks. Of each module's 24.5 W at idle, the output pair takes 12 W (50 mA on ±120 V) and the rest of the module about 12.5 W, so four separate modules idle 3 × 12.5 W = 37.5 W higher than one amplifier with four output pairs. In this speed class, however, the output pairs cannot simply be multiplied. Each driver must recharge the collector-base capacitance of every output transistor it drives, so by Eq. (39) its heat grows by about 2.2 W per pair. The drivers must also supply each pair's base current, and both their own capacitance and the load they reflect fall on the high-impedance node.

The simulation of Section 5.5 showed this with two pairs on the same drivers, driving 300 pF:

- The distortion at 2 MHz rose from 0.48 % to 0.83 %.
- The supply power rose from 46.6 W to 71.9 W, because the doubled collector-base charge raises the bias (Eq. (13)). Each pair then carries 44 mA through both transistors at once on average, against 13 mA with one pair.
- The phase margin fell from 53–61° to 46–53°.
- The largest instantaneous dissipation in a transistor fell only from 48.4 W to 38.2 W.

Making four pairs work would need power drivers, possibly a third follower stage, and more VAS current to keep the slew rate. Giving each output stage its own drivers, behind one shared gain stage, avoids the driver limit. It would still add each stage's driver capacitance to the shared node, of order 5 pF per stage, made up of the drivers' 3–5 pF collector capacitance plus their input capacitance. The node's 14 pF (Section 3.2) would then grow to about 29 pF for four stages. By Eq. (23) that cuts the slew rate from 2280 V/µs to about 1100 V/µs, below the 1257 V/µs that full swing at 2 MHz needs, unless the VAS current grows by the same factor.

Whole modules scale every stage together. Their 47 Ω resistors do double duty, as ballast for current sharing and as the load isolation that each module needs anyway. A module that fails can be removed, and the noise averages down. The costs are 37.5 W more idle heat, four feedback resistors that dissipate 1.3 W each at full swing, and the board area.

**What remains open.** Each module's output transistors see the same worst instant as a single module driving 300 pF, namely 44–46 W at about 165–170 V for about 100 ns. The safe-operating-area question of Section 5.5 is therefore unchanged. If the piezo can float, bridge drive halves that voltage (Section 5.9). The netlist of the four-module amplifier is `netlists/designA1x4_1nF.cir`.

### 5.9 Bridge drive of a floating 1 nF load

If neither terminal of the piezo has to be grounded, two amplifiers can drive its two terminals in antiphase. Each side then swings ±50 V on ±65 V rails, and the load sees ±100 V. Bridging does not change the load current, which flows through both sides, and to first order it does not change the heat either. What it changes is the voltage across the output transistors while they carry that current, and that voltage decides how close they come to second breakdown (Section 5.5).

**Where the stress falls.** With one side's output at $V_p\sin\theta$ and its current at $I_p\cos\theta$, the upper output transistor dissipates $(V_S - V_p\sin\theta)\,I_p\cos\theta$, as in Eq. (4). Setting the derivative with respect to $\theta$ to zero gives $2V_p\sin^2\theta - V_S\sin\theta - V_p = 0$, whose only root with $|\sin\theta| \le 1$ is

$$
\sin\theta^{*} = \frac{V_S - \sqrt{V_S^{2} + 8V_p^{2}}}{4V_p}, \qquad V_{CE}^{*} = V_S - V_p\sin\theta^{*} ,
\tag{40}
$$

where $V_{CE}^{*}$ is the transistor's collector-emitter voltage at the moment of peak dissipation. For the single-ended amplifier, Eq. (40) with $V_S$ = 120 V and $V_p$ = 100 V gives $\sin\theta^{*} = (120 - 307.2)/400 = -0.468$ and $V_{CE}^{*}$ = 166.8 V, the value found numerically in Section 1. For one side of the bridge, $V_S$ = 65 V and $V_p$ = 50 V give $\sin\theta^{*} = (65 - 155.6)/200 = -0.453$ and $V_{CE}^{*}$ = 87.7 V. The MJE15034's DC safe-operating current rises steeply as the voltage falls. On the line read off its data sheet (Fig. 2, case at 25 °C, as given below Table 10), it is 0.067 A at 166.8 V and 0.28 A at 87.7 V, four times more.

**What happens to the heat.** By Eq. (3) the two sides together dissipate $2 \times (2/\pi) \times 65\ \mathrm{V} \times 1.26\ \mathrm{A}$ = 104 W in class B, against $(2/\pi) \times 120\ \mathrm{V} \times 1.26\ \mathrm{A}$ = 96 W single-ended. The class-B heat is proportional to $V_S$ summed over the sides, 2 × 65 V = 130 V against 120 V, so the bridge's extra headroom, 15 V on each side instead of 20 V once, costs 8 %. What falls is the idle power, which scales with the rail voltage.

**The two versions.** Each side is built from design-A1 modules on ±65 V instead of ±120 V (Figure 17). The only other change is the upper resistor of the bias spreader, which is raised from 2740 Ω to 2792 Ω to restore 50 mA of idle current. The change is needed because in the bridge the output transistors idle at about 65 V instead of 120 V, and the MJE15034 card's Early voltage is only 15 V, so the same base-emitter voltage gives less collector current. Each module keeps its gain of 40, so ±1.25 V at the input gives ±50 V on each side and ±100 V across the load. The simulation drives side B through an ideal inverter. Two versions are compared with the single-ended four-module amplifier of Section 5.8 (`scripts/bridge_sim.py`):

- The first version uses the same four modules, two per side, each behind 22 Ω. Each module then sees its own 22 Ω plus its partner's, about the 47 Ω that isolates a single module, and the load sees 2 × 11 Ω = 22 Ω.
- The second version uses eight modules, four per side, each behind 47 Ω as in Section 5.8. The load then sees 2 × 11.75 Ω = 23.5 Ω.

![Figure 17](figures/schematic_bridge.png)

*Figure 17. Bridge drive of a floating 1 nF load, drawn for four modules per side. Each triangle marked A1 is one complete design-A1 module with its own RF and RG (gain 40), as in Figure 15. All modules run from ±65 V and ±12 V rails, which are not drawn, and have RB1 = 2792 Ω. EINV is the ideal inverter of the simulation. The two-per-side version has only Xa1, Xa2, Xb1 and Xb2, each behind 22 Ω.*

*Table 10. Single-ended and bridge drive of 1 nF at full swing (2 MHz, ±100 V across the load).*

| | Single-ended, four modules, ±120 V | Bridge, two modules per side, ±65 V | Bridge, four modules per side, ±65 V |
|---|---|---|---|
| Series resistor of each module / total in series with the load | 47 Ω / 11.75 Ω | 22 Ω / 22 Ω | 47 Ω / 23.5 Ω |
| Phase margin of one module, others active: no load / 1 nF / 10 nF | 56.1° / 55.2° / 54.0° | 59.0° / 56.5° / 57.0° | 59.0° / 58.3° / 59.5° |
| Bandwidth at the load: no load / 1 nF / 3 nF | 13.2 / 12.0 / 5.5 MHz | 11.5 / 8.7 / 2.8 MHz | 11.5 / 7.6 / 2.4 MHz |
| Response at 2 MHz into 1 nF | −0.04 dB | −0.23 dB | −0.32 dB |
| ±100 V step into 1 nF: time from 10 % to 90 %, steepest slope | 78–81 ns, 2240–2320 V/µs | 143 ns, 2133 V/µs (the limiters act; see below) | 73 ns, 2821 V/µs |
| Overshoot, time to settle within 1 % | ≤ 0.5 %, 130–133 ns | 0.7 %, 205 ns | none, 151 ns |
| Full swing at 2 MHz: amplitude across the load, THD | 99.0 V, 0.46 % | 97.5 V, 0.62 % | 96.3 V, 0.60 % |
| Current per module at 2 MHz (amplitude) | 0.31 A | 0.61 A | 0.30 A |
| Worst instant in an NPN output transistor | 43.8 W at 168 V and 0.26 A | 40.9 W at 77 V and 0.53 A | 19.9 W at 77 V and 0.26 A |
| Largest ratio of collector current to the DC safe-operating current at 2 MHz | 4.3 (at 189 V) | 1.5 (at 89 V) | 0.78 (at 93 V) |
| Mean dissipation per output transistor at full drive (NPN / PNP) | 13.0 / 11.4 W | 10.9 / 10.4 W | 5.9 / 5.3 W |
| Supply power at idle / at full drive | 98 W / 171 W | 55 W / 134.7 W | 111 W / 170.8 W |
| Full swing at 1 MHz: THD, supply power, largest ratio to the DC line | 0.46 %, 116 W, 2.5 | 0.49 %, 84.6 W, 0.91 | 0.48 %, 125.7 W, 0.53 |

*How the ratio is derived.* At every time point of the last cycle, the current in one NPN output transistor's 1 Ω emitter resistor is divided by the DC safe-operating current at that instant's collector-emitter voltage. The DC safe-operating current follows the data sheet's Fig. 2 as read in Section 5.5. It is 4 A up to 12.5 V and then falls along the 50 W hyperbola to 1 A at 50 V. From there it falls along a straight line on log-log axes to 0.04 A at 210 V, that is, $I_{DC} = 1\ \mathrm{A} \times (V_{CE}/50\ \mathrm{V})^{-2.24}$ between 50 V and 210 V. The table gives the largest ratio and the voltage at which it occurs, computed by `scripts/soa_ratio_saved.py` from the saved waveforms. A ratio above 1 means only that the instant lies beyond the DC curve. Whether a 100 ns excursion beyond it is safe is the open question of Section 5.5.

::: side
![Figure 18](figures/fig7_soa_trajectories_1nF.png)

*Figure 18. The path of one NPN output transistor's collector current against its collector-emitter voltage over a 2 MHz cycle into 1 nF, for the three versions of Table 10, with the MJE15034's DC safe-operating limit read off its data sheet. Only the bridge with four modules per side stays below the limit throughout.*

:::

**What the bridge buys.** With the same four modules, bridging lowers the supply power from 171 W to 134.7 W at full drive and from 98 W to 55 W at idle, because the rails fall from ±120 V to ±65 V. The power above idle rises only from 73 W to 79 W, close to the 8 % increase that Eq. (3) predicts. The largest ratio of collector current to the DC safe-operating current falls from 4.3 to 1.5, and at 1 MHz this version stays inside the DC line, with a largest ratio of 0.91. With four modules per side, every output transistor stays inside the DC line at full swing and 2 MHz, with a largest ratio of 0.78 (Figure 18), while the amplifier draws 171 W, about as much as the single-ended amplifier. That version also has the cleanest edge, 73 ns from 10 % to 90 % without overshoot. It is the only simulated version that does not depend on the unquantified pulse rating of Section 5.5.

**The limiters in the two-per-side version.** Each module of the two-per-side bridge carries twice the current of a single-ended module, and a full ±100 V step drives it into its current limiter (Section 5.4). Within 40 ns of the input edge, each module's current reaches 1.07 A (0.97 A in its emitter resistor), and the limiter transistor conducts up to 57 mA. The limiter then overshoots. Over the next 30 ns the current falls to 0.25 A and then recovers to 0.88 A, where a second, smaller limiter pulse of 16 mA follows. The load voltage therefore rises in two surges and takes 143 ns from 10 % to 90 %, about twice as long as in the other versions (`scripts/bridge_step_probe.py`). The limiter starts to conduct at 0.7–0.8 A per module, which in the two-per-side version corresponds to 1400–1600 V/µs across 1 nF. A full-swing 2 MHz sine needs 1257 V/µs (Eq. (1)), or 0.61 A per module, so it stays below that threshold, but with little margin. Faster edges, such as a full ±100 V step, reach it. With four modules per side, the steepest slope needs only 0.70 A per module, and the limiter transistor conducts no more than 2.4 mA.

**What it costs.** The load must float, and side B needs an inverting drive, which was simulated only as an ideal inverter. In a build, side B's modules can be wired as inverting amplifiers of gain −40. This raises their noise gain from 40 to 41 and leaves their loop essentially unchanged, but an inverting module presents $R_F/40$ ≈ 98 Ω at its input, so the input termination then has to be recalculated. Alternatively, side B's modules can be driven through a fast inverting buffer.

The load current passes through the resistors of both sides, so 22–23.5 Ω are in series with the load instead of 11.75 Ω, and the response at 2 MHz into 1 nF drops to −0.23 to −0.32 dB. Halving each module's resistor in the four-per-side version would restore 11.75 Ω. Each module would then see about 31 Ω at high frequency, and with a series resistor close to that value the variant of design A kept only 41–51° of phase margin (Table 6). This option was not simulated.

The distortion at 2 MHz rises from 0.46 % to 0.60–0.62 %. The simulations do not isolate the cause, but one candidate is the output transistors' lower collector voltage, given the card's 15 V Early voltage. The common-mode voltage at the load peaks at 0.56 V with two modules per side and at 0.21 V with four. The netlists are `netlists/designA1_bridge2x2_1nF.cir` and `netlists/designA1_bridge4x4_1nF.cir`.

### 5.10 An op amp in place of the discrete input stage (design C)

Design A's input stage uses eight low-voltage transistors, two tail sources, eight resistors and two references to compare the input with the divided output and to turn the difference into a current. An op amp could make this comparison with one part, and the amplifier would then inherit the op amp's offset, noise and drift. This raises the questions of how to connect a ±15 V op amp to the ±100 V integrating node without adding a second integrator, at what gain to run the op amp, and which op amp to use. Design C answers them in two variants, both built around design A's node, compensation capacitors and output stage. Variant C2 matches design A in phase margin, bandwidth and distortion, and it slews faster (Table 13).

**Why the op amp needs a fixed gain.** Used open loop, an op amp would add its own dominant pole to the loop. That pole is a second integrator, and two integrators in one loop leave no phase margin. With local feedback, the op amp has a flat closed-loop gain $G_{op}$ up to its closed-loop bandwidth, and the node remains the only integrator. A converter of transconductance $G_c$ turns the op amp's output voltage into node current, so above the dominant pole the loop gain and its crossover are

$$
T \approx \frac{\beta\, G_{op}\, G_c}{\mathrm{j}2\pi f\, C_{\mathrm{node}}} , \qquad f_c = \frac{\beta\, G_{op}\, G_c}{2\pi C_{\mathrm{node}}} ,
\tag{41}
$$

the counterpart of Eq. (22), with $G_{op} G_c$ in place of $G_m$.

**How to split the gain.** Eq. (41) fixes only the product $G_{op} G_c$. The crossover and the phase margin are therefore the same for every split of this product between the op amp and the converter. The split is free to choose, and it decides four other properties.

- *Slew rate.* At full swing the op amp delivers $V_{op,\max}$, which the converter turns into a node current of $V_{op,\max} G_c$. With Eq. (41), the slew rate that the front end can produce is

$$
SR = \frac{V_{op,\max}\, G_c}{C_{\mathrm{node}}} = \frac{2\pi f_c\, V_{op,\max}}{\beta\, G_{op}} ,
\tag{42}
$$

the counterpart of Eq. (24). At a given crossover, every factor of gain moved into the op amp divides the available slewing current by the same factor. With a crossover of 7.2 MHz, 12.8 V of swing and $\beta$ = 1/40, Eq. (42) gives $23\,000\ \mathrm{V/\mu s}/G_{op}$. A gain of 5 therefore still allows 4600 V/µs, which is more than the converter and the current limiter pass. A unity gain, by contrast, would leave most of the op amp's swing unused.

- *Noise and offset.* Every noise and offset source after the op amp, such as the converter's resistors, the cascodes' base currents and any mismatch between the converter's two halves, is referred to the input divided by $G_{op}$. These sources therefore matter less at a higher gain.
- *The op amp's bandwidth.* A voltage-feedback op amp closes its own loop near its gain-bandwidth product divided by its noise gain, so a higher gain costs phase margin (see "Which op amp" below). A current-feedback op amp keeps its bandwidth as the gain rises.
- *The converter's range.* In C2, at a fixed overall transconductance, the converter's resistors scale with $G_{op}$, and so does the bias voltage that holds their idle current. Higher gains therefore need more voltage headroom (see below and Table 11).

Distortion and phase margin do not depend on the split, as long as the op amp's own bandwidth stays high. In C1 the same trade-off appears as the choice between $R_{FB}$ and $R_L$ (Eq. (43)).

**Which op amp.** At $G_{op}$ = 5, the op amp's own closed loop is a pole inside the main loop, and by Eq. (30) it costs $\arctan(f_c/f_{op})$ of phase margin, where $f_{op}$ is the op amp's closed-loop bandwidth. A voltage-feedback op amp closes its loop near its gain-bandwidth product divided by the gain. The LM7171, for example, has a unity-gain bandwidth of 160 MHz (A grade) or 200 MHz (B grade) and is stable for gains of +2 or more (TI SNOS760D, pp. 1 and 5). At a gain of 5 it closes at 32–40 MHz and costs $\arctan(7.2/40)$ to $\arctan(7.2/32)$, that is 10–13°. Design A's other non-dominant poles already cost 26–35° (Table E), so the worst-case margin would fall to about 40–43°, below the 50° aim of Section 3.5. At its minimum gain of 2, the LM7171 would cost 4–5°.

A current-feedback op amp's bandwidth is set by its feedback resistor rather than by the gain. The THS3001 reaches 350 MHz at a gain of 5 with a 560 Ω feedback resistor at ±15 V (TI SLOS217I, p. 5), which adds a lag of about 1° at 7.2 MHz. Its voltage noise is 1.6 nV/√Hz, against the LM7171's 8.5–14 nV/√Hz (SLOS217I and SNOS760D, p. 5 of each), and its offset is 1 mV typical and 3 mV maximum (SLOS217I, p. 6). Design C uses the THS3001 with 1 kΩ feedback resistors. This is the value that the data sheet recommends as the compromise between bandwidth and phase margin (Table 7-1, p. 16), and with it the op amp shows no peaking at a gain of 5 (Fig. 5-27, p. 12).

The op amp swings ±12.8 V into 150 Ω on ±15 V supplies (p. 6), so design C's low-voltage rails are ±15 V instead of ±12 V. Its industrial grades are in production (package addendum), and TI's PSpice model (SLOJ001) runs unchanged in ngspice (Section 4).

**Design C1: the op amp's supply currents drive the node.** By Kirchhoff's current law, the current into an op amp's positive supply pin minus the current out of its negative supply pin equals its output current. C1 uses that difference as the signal (Figure 19). The op amp's supply pins are fed through two 300 V common-base transistors, QS1 (KSC3503) and QS2 (KSA1381), whose bases sit on the ±15 V rails, so that the op amp runs from ±14.3 V. Their collectors feed two high-voltage current mirrors, a KSA1381 mirror at +120 V and a KSC3503 mirror at −120 V, each with 47 Ω emitter resistors. The mirror outputs reach bp and bn through design A's cascodes, whose bases here sit 8 V inside the rails, so the node receives the op amp's output current. At 55 mA, the mirror outputs' emitter resistors drop 2.6 V, and 4.7 V still remains across the transistors, which therefore stay out of saturation.

The op amp's non-inverting input takes the amplifier's input. Its inverting input is the junction of $R_F$ and $R_G$, and a local feedback resistor $R_{FB}$ connects it to the op amp's output. A resistor $R_L$ from the output to ground sets the output current per volt. Because the op amp holds its inverting input at the input voltage, a voltage at the far end of $R_F$ sends its current into $R_{FB}$. The op amp's output then draws $1 + R_{FB}/R_L$ times that current, and the loop gain crosses unity at

$$
f_c = \frac{1 + R_{FB}/R_L}{2\pi R_F\, C_{\mathrm{node}}} .
\tag{43}
$$

With $R_F$ = 7.8 kΩ, $R_{FB}$ = 1.02 kΩ and $R_L$ = 276 Ω, the factor is 4.70, and Eq. (43) gives $4.70/(2\pi \times 7.8\ \mathrm{k\Omega} \times 13.4\ \mathrm{pF})$ = 7.2 MHz. The simulated crossover is 6.6 MHz without load. At DC the node current must vanish, so the op amp's output settles where $R_L$ and $R_{FB}$ carry equal and opposite currents, and the closed-loop gain becomes

$$
G = 1 + \frac{R_F}{R_G} + \frac{R_F}{R_L + R_{FB}} .
\tag{44}
$$

With $R_G$ = 236 Ω this is $1 + 33.05 + 6.02$ = 40.07, against 40.03 in the simulation. The op amp's noise gain is $1 + R_{FB}/(R_F \parallel R_G)$ = 5.5.

The mirrors' idle current is the op amp's quiescent current, which is 6.0 mA in the simulation at ±14.3 V (6.6 mA typical at ±15 V in the data sheet, p. 6) and close to design A's 7 mA. The level shifters dissipate about 0.6 W each at idle (6 mA at 105 V). $R_{B1}$ = 2782 Ω sets 50 mA of output idle current.

The largest node current is the op amp's swing of about ±12–13 V times $1/R_L + 1/R_{FB}$ = 4.6 mS, that is 55–60 mA. Eq. (23) then gives 3900–4200 V/µs at the 14 pF node, and the simulation gives 4300–4370 V/µs without load.

![Figure 19](figures/schematic_designC1_front_end.png)

*Figure 19. Design C1's front end. U1 (THS3001) takes the amplifier's input at its non-inverting input. RL loads its output, RFB feeds the output back to the inverting input, and RF and RG bring the amplifier's output (outi) to the same input. The op amp's supply pins connect to the emitters of the common-base level shifters QS1 and QS2, whose bases sit on the ±15 V rails. Their collectors pass the op amp's supply currents to the 300 V current mirrors QM1/QM2 and QM3/QM4, and the cascodes Q11 and Q12, with bases 8 V inside the rails (±112 V), carry the mirrored currents onto bp and bn. CC1 and CC2 are design A's compensation capacitors. The nodes bp, bn and outi connect to the output stage of Figure 2, with RB1 = 2782 Ω.*

**Design C2: the op amp drives design A's input cascodes.** C2 keeps design A from the input cascodes onward and replaces only the input pairs and their tail sources (Figure 20). The op amp's output drives the emitters of the input cascodes Q5 and Q7 through $R_P$ = $R_N$ = 1.13 kΩ. The cascodes' bases sit at ±11.3 V, so their emitters sit at ±10.6 V, and each cascode carries $10.6\ \mathrm{V}/1.13\ \mathrm{k\Omega}$ = 9.4 mA at idle, which is design A's current per side (9.36 mA in the simulation). Design A's collector resistors (100 Ω), VAS emitter resistors (33 Ω) and VAS follow unchanged, and Eq. (19) gives the same VAS idle current (6.85 mA simulated). $R_{B1}$ = 2746 Ω sets 50 mA of output idle current.

A rising op-amp output takes current from Q5 and gives it to Q7, so the converter inverts. The amplifier's input therefore reaches the op amp's inverting input through $R_{IN}$ = 200 Ω, and $R_{FB}$ = 1 kΩ feeds the op amp's output back to that input. The non-inverting input takes the divided output. The op amp then delivers $v_{op} = (1 + R_{FB}/R_{IN})\,\beta' v_{\mathrm{out}} - (R_{FB}/R_{IN})\, v_{\mathrm{in}}$, where $\beta'$ is the divider's ratio. At DC the loop drives $v_{op}$ to zero, so the gain is 40 when

$$
\beta' = \frac{R_{FB}/R_{IN}}{(1 + R_{FB}/R_{IN}) \times 40} , \qquad R_G = \frac{R_F}{1/\beta' - 1} .
\tag{45}
$$

With $R_{FB}/R_{IN}$ = 5, the divider ratio is $\beta'$ = 5/240 = 1/48, and $R_G$ = 3.9 kΩ/47 = 83.0 Ω. The error gain is then 5, and the op amp's noise gain is 6. Both cascodes feed the node through the VAS current gain $R_C/(R_{EV} + r_{e9})$, so the converter's transconductance and the crossover are

$$
G_c = \frac{2 R_C}{(R_{EV} + r_{e9})\, R_P} , \qquad f_c = \frac{R_{FB}}{R_{IN}}\,\beta\, \frac{G_c}{2\pi C_{\mathrm{node}}} ,
\tag{46}
$$

that is, $G_c = 2 \times 100/(36.7 \times 1130)$ = 4.82 mS and $f_c = (5/40) \times 4.82\ \mathrm{mS}/(2\pi \times 13.4\ \mathrm{pF})$ = 7.2 MHz. The simulated crossover is 6.6 MHz without load.

The slew rate follows from the op amp's largest output. At −12.8 V of op-amp output, one cascode carries $(10.6 + 12.8)\ \mathrm{V}/1.13\ \mathrm{k\Omega}$ = 20.7 mA. Its collector resistor then drops 2.07 V, and Eq. (19) gives $(2.07 - 0.78)\ \mathrm{V}/33\ \Omega$ = 39 mA in the VAS. Eq. (23) converts this into 39 mA / 14.1 pF = 2770 V/µs, against 2740–2750 V/µs simulated without load.

![Figure 20](figures/schematic_designC2_front_end.png)

*Figure 20. Design C2's front end. U1 (THS3001) works as an inverting amplifier for the input, with RIN and RFB setting an error gain of 5, and its non-inverting input takes the divided amplifier output from RF and RG. Its output drives the emitters of the input cascodes Q5 and Q7, whose bases sit at ±11.3 V, through RP and RN. Each cascode carries 9.4 mA at idle, and the op amp's output voltage moves current from one to the other. From the cascodes' collectors on, the circuit is design A's (Figure 3), with the collector resistors RC1 and RC3, the voltage-amplification transistors Q9 and Q10 with their 33 Ω emitter resistors, their cascodes Q11 and Q12 with bases at ±114 V, and CC1 and CC2. The nodes bp, bn and outi connect to the output stage of Figure 2, with RB1 = 2746 Ω.*

**Why C2 keeps design A's collector and emitter resistors.** The same transconductance and VAS idle current can also be obtained with the cascode bases at ±6 V, $R_P$ = 1.13 kΩ, $R_C$ = 316 Ω and $R_{EV}$ = 113 Ω. That version has the same phase margin, but it distorts 0.90 % at 2 MHz into 300 pF, mostly in the third harmonic (−42 dBc against design A's −49 dBc). An idealised op amp (a 1.2 GHz first-order model) in place of the THS3001 gave 0.87 %, with $R_{B1}$ unchanged and hence at 40 mA of output idle current, so the op amp was not the cause. With design A's 100 Ω and 33 Ω, the distortion is 0.53 % at a gain of 5 (0.56–0.59 % at the gains of Table 11, for a reason given in the next paragraph). The difference between the two versions comes from a cancellation, which is traced below under "Where the distortion at 2 MHz comes from". Design A's VAS, with 33 Ω in its emitters and 9.4 mA per side in the converter, produces a third harmonic that cancels most of the third harmonic produced by the node's voltage-dependent capacitance. The 316 Ω and 113 Ω version idles its converter at 4.7 mA per side, so its VAS produces a larger third harmonic, which overshoots the cancellation (Table 14).

**How the split works out in C2.** Table 11 shows C2 at four op-amp gains $g = R_{FB}/R_{IN}$. At each gain, $R_P$ is scaled in proportion to $g$ so that Eq. (46) keeps the crossover, and the input cascodes' bases are moved to keep 9.36 mA per side ($V_E = 9.36\ \mathrm{mA} \times R_P$). $R_G$ follows from Eq. (45). The phase margin (55.5–63.1°) and the distortion (0.56–0.59 %) do not change with the gain. At a gain of 5, the sweep reads 0.58 %, against Table 13's 0.53 % with the same resistors. The difference arises because the sweep sets the bases with an assumed base-emitter voltage of 0.68 V, 40 mV less than the cascodes' actual 0.72 V. Its bases therefore sit at 11.26 V instead of Table 12's 11.3 V, and its converter idles at 9.32 mA per side instead of 9.36 mA. The cancellation described under "How the two terms combine" is sensitive enough for this small shift to matter.

The slew rate into 300 pF falls from 2930–3240 V/µs at a gain of 2.5 to 2270–2340 V/µs at a gain of 6. At 2.5 the current limiter already caps the slew rate: 3000 V/µs into 300 pF takes 0.9 A, whereas the limiter acts from 0.7–0.8 A and holds the output current at 0.9–1.2 A (Section 3.1). Without that limit, one side of the converter would carry $9.36\ \mathrm{mA} + 12.6\ \mathrm{V}/565\ \Omega$ = 32 mA and drive the VAS to about 70 mA. At a gain of 6, the side current is $9.36\ \mathrm{mA} + 13.3\ \mathrm{V}/1356\ \Omega$ = 19 mA, and Eq. (19) gives $(1.92 - 0.78)\ \mathrm{V}/33\ \Omega$ = 35 mA in the VAS, which corresponds to 2450 V/µs.

As the gain rises, the output noise falls from 0.63 mV to 0.49 mV rms, and the offset of the models falls from −114 mV to −61 mV. For a full-power 2 MHz sine the op amp swings only 2.2–5.2 V, and it saturates near ±13 V only while slewing. At gains above about 6, the cascode bias $V_E$ would exceed the op amp's 12.8 V of swing, and the converter could no longer double a side's current. Any gain from about 3 to 5 is a good choice. A gain of 3.5 favours the slew rate (2830–3060 V/µs into 300 pF), and a gain of 5 favours the noise and offset. The design uses 5.

*Table 11. Design C2 at four splits of the loop gain between the op amp ($g = R_{FB}/R_{IN}$, $R_{FB}$ = 1 kΩ) and the converter ($R_P$), at a constant crossover. The cascode bases are set to $9.36\ \mathrm{mA} \times R_P$ + 0.68 V. All values are into 300 pF unless stated otherwise (`scripts/gain_allocation.py`).*

| $g$ | $R_{IN}$, $R_P$, $R_G$ | Cascode bases | Phase margin, 0 pF to 10 nF | Slew rate | THD at 2 MHz | Noise to 10 MHz | Offset | Op-amp swing, sine / step |
|---|---|---|---|---|---|---|---|---|
| 2.5 | 400 Ω, 565 Ω, 70.9 Ω | ±5.97 V | 55.7–63.1° | 2930–3240 V/µs | 0.56 % | 0.63 mV | −114 mV | 2.2 / 12.6 V |
| 3.5 | 286 Ω, 791 Ω, 77.3 Ω | ±8.08 V | 55.7–63.0° | 2830–3060 V/µs | 0.58 % | 0.56 mV | −88 mV | 3.1 / 13.1 V |
| 5 | 200 Ω, 1130 Ω, 83.0 Ω | ±11.26 V | 55.6–62.9° | 2490–2600 V/µs | 0.58 % | 0.51 mV | −69 mV | 4.3 / 13.2 V |
| 6 | 167 Ω, 1356 Ω, 85.4 Ω | ±13.37 V | 55.5–62.8° | 2270–2340 V/µs | 0.59 % | 0.49 mV | −61 mV | 5.2 / 13.3 V |

*Table 12. Part values of design C. The THS3001 runs on ±15 V, and the node, CC1 = CC2 = 3 pF, the output stage and $R_S$ are design A's.*

| Part | C1 | C2 | How the value follows | Type and rating |
|---|---|---|---|---|
| U1 | THS3001, noise gain 5.5 | THS3001, error gain 5, noise gain 6 | Eq. (42) and Table 11: any gain from about 3 to 5; current feedback keeps 200–350 MHz at that gain | ±15 V, decoupled at its pins; its offset of up to 3 mV reaches the output times 40, so a servo or a trim (Section 3.6) |
| $R_{FB}$ | 1.02 kΩ | 1 kΩ | data sheet's recommended compromise (Table 7-1, p. 16) | 1 % metal film |
| $R_L$ / $R_{IN}$ | $R_L$ = 276 Ω | $R_{IN}$ = 200 Ω | Eq. (43): crossover 7.2 MHz / Eq. (45): error gain 5 | 1 % metal film |
| $R_F$, $R_G$ | 7.8 kΩ, 236 Ω | 3.9 kΩ, 83.0 Ω | Eq. (44) / Eq. (45): gain 40 | $R_F$ low in voltage coefficient (Eq. (26)), 2 W or more in C1 (1.3 W at 100 V DC) and 3 W in C2 |
| Converter | QS1, QS2 (KSC3503, KSA1381), bases at ±15 V; mirrors KSA1381/KSC3503 with 47 Ω | $R_P$ = $R_N$ = 1.13 kΩ into Q5/Q7, bases at ±11.3 V | C1: op amp at ±14.3 V / C2: 9.4 mA per side, Eq. (46) | C1: the level shifters dissipate 0.6 W each at a fixed voltage, a heat sink is allowed. C2: $R_P$ and $R_N$ 1 %, and the ±11.3 V bases adjustable, because the converter's idle current sets the distortion cancellation (Section 3.6) |
| $R_C$, $R_{EV}$ | — | 100 Ω, 33 Ω | design A's values, for distortion | 1 % metal film |
| Cascodes Q11/Q12 | bases 8 V inside the rails | bases 6 V inside the rails | C1: mirror outputs out of saturation at 55 mA | collectors on the node: floating heat sinks, as in design A (Section 3.2) |
| $R_{B1}$ | 2782 Ω | 2746 Ω | 50 mA of output idle current with the clamp | a trimmer (Section 3.6) |

**Results.** Table 13 compares the two variants with design A, and Figure 21 shows their loop gains. C2 has a few degrees more phase margin than design A and comes within about 15 % of it in bandwidth, distortion and noise. It also slews 13–21 % faster, because the op amp's swing drives the VAS to about 39 mA, whereas design A's tail current allows 34 mA. C1 has the lowest noise and the highest slew rate, the latter because its node current is the op amp's output current. It distorts twice as much at 2 MHz, however, for a reason traced below. Its high-voltage mirrors also add a pole that costs 5–7° of phase margin (with ideal mirrors its margin would be 55–64° instead of 50–57°), which leaves its margin 5–6° below that of C2.

*Table 13. Design A against the two op-amp front ends, all with the 47 Ω series resistor, the current limiter and 50 mA of output idle current (`scripts/opamp_front_end.py`).*

| | Design A | Design C1 | Design C2 |
|---|---|---|---|
| Crossover, 0 pF to 10 nF | 6.6–7.2 MHz | 6.0–6.6 MHz | 6.0–6.6 MHz |
| Phase margin, 0 pF to 10 nF | 53–61° | 50–57° | 56–63° |
| Bandwidth, no load / 300 pF | 13.2 / 11.0 MHz | 13.2 / 11.0 MHz | 12.0 / 10.0 MHz |
| Response at 2 MHz into 300 pF | −0.10 dB | −0.04 dB | −0.12 dB |
| Slew rate, no load / 300 pF | 2250–2270 / 2200–2260 V/µs | 4290–4370 / 3120–3440 V/µs | 2740–2750 / 2490–2600 V/µs |
| Overshoot and 1 % settling into 300 pF | ≤ 0.2 %, 140 ns | 0.8–2.1 %, 121–163 ns | none, 142–145 ns |
| THD at 2 MHz, no load / 300 pF | 0.44 % / 0.48 % | 1.18 % / 1.12 % | 0.47 % / 0.53 % |
| THD at 1 MHz into 300 pF | 0.45 % | 0.58 % | 0.48 % |
| Output noise to 10 MHz | 0.44 mV rms | 0.37 mV rms | 0.51 mV rms |
| Output offset (models, no spread) | 52 mV | −6 mV | −70 mV |
| Power at idle / at 2 MHz into 300 pF | 24.5 W / 46.6 W | 20.7 W / 45.0 W | 22.0 W / 44.0 W |

::: side
![Figure 21](figures/fig8_opamp_front_ends_loop.png)

*Figure 21. Simulated loop gain of design A and of the op-amp front ends C1 and C2 (Eq. (37)), without load (solid) and with 10 nF behind the 47 Ω series resistor (dashed). The dots mark the crossovers, and the horizontal line marks a 50° phase margin. The curves of A and C2 nearly coincide, and C1 lags a few degrees more near the crossover.*

:::

**Where the distortion at 2 MHz comes from.** The node's capacitance is not constant. Four transistors have a collector-base junction on the node (Eq. (31)), and each junction sees less reverse voltage as the node approaches that transistor's fixed terminal. For Q11 and Q13 this happens near the positive peak, and for Q12 and Q14 near the negative one. With the model cards' junction law, $C_\mu = C_{JC}/(1 + V_{CB}/V_{JC})^{M_{JC}}$, the node's capacitance is 13.4 pF at 0 V and 15.7 pF at ±97 V, the peak of a full-power 2 MHz sine. Of this rise, the cascodes contribute 1.5 pF and the drivers 0.8 pF (Figure 22). A capacitance that grows towards both peaks needs a charging current $C(v)\,\mathrm{d}v/\mathrm{d}t$ that contains a third harmonic. The front end must supply this third-harmonic current, and the loop removes little of it, because the loop gain at 6 MHz is only about 1.

Figure 23 traces the third harmonic through C1 and C2 by replacing parts of each with ideal elements, for a full-power 2 MHz sine into 300 pF (`scripts/distortion_trace.py`).

- *C1's own parts add little.* Ideal current copiers in place of the mirrors lower C1's distortion from 1.12 % to 0.98 %, and removing the level shifters as well lowers it to 0.94 %. Feeding the op amp's output current to the real cascodes, split between them in class A instead of class B, changes it by 0.04 % (0.84 % against 0.88 %), so the way the current reaches the cascodes does not matter either.
- *The cascodes' capacitance is the cause in C1.* Removing the cascodes but keeping their collector-base capacitance as fixed capacitors lowers the distortion to 0.43 %. Giving those capacitors the cascodes' voltage dependence, as junctions with the same $C_{JC}$, $V_{JC}$ and $M_{JC}$, raises it again to 0.90 %, with a third harmonic of −41 dBc. Copying the op amp's output current straight onto the node, with the cascodes' capacitance still fixed, gives 0.38 %, and an idealised op amp in place of the THS3001 then changes nothing (0.37 %).
- *In C2 the effect of the same capacitance is cancelled.* With the cascodes' capacitance fixed, C2 distorts 0.86 % (third harmonic −42 dBc), and with its voltage dependence restored it distorts 0.48 % (−49 dBc). C2's VAS therefore makes a third harmonic of about the same size as the capacitance's and of opposite sign, and the two largely cancel. The version with 316 Ω and 113 Ω distorts 0.90 % for the opposite reason: its VAS term is larger and overshoots the cancellation (as shown below).

::: narrow
![Figure 22](figures/fig9_node_capacitance_vs_voltage.png)

*Figure 22. The high-impedance node's capacitance against the output voltage, from the model cards' junction law, with the cascode bases 6 V inside the rails (designs A and C2). The curves show the compensation capacitors (fixed), the VAS cascodes Q11 + Q12, the drivers Q13 + Q14, and the total.*

:::

![Figure 23](figures/fig10_distortion_trace.png)

*Figure 23. Distortion at 2 MHz into 300 pF (±100 V input range) of C1 and C2 with parts replaced by ideal elements, and of design A. "No cascodes" means that the VAS cascodes are replaced by an exact copy of their current, with their collector-base capacitance kept either as fixed capacitors or with its voltage dependence.*

**The capacitance term, worked out.** The node's capacitance as a function of the output voltage $v$ is the sum of the fixed capacitors and the four junctions:

$$
C(v) = C_{C1} + C_{C2} + \sum_{k=11}^{14} \frac{C_{JC,k}}{\left(1 + V_{CB,k}(v)/V_{JC,k}\right)^{M_{JC,k}}} .
\tag{47}
$$

Here bp and bn sit 1.33 V above and below the output, so the junctions see the following reverse voltages.

- Q11, whose base sits 6 V inside the positive rail, sees $114\ \mathrm{V} - (v + 1.33\ \mathrm{V})$.
- Q12 sees $(v - 1.33\ \mathrm{V}) + 114\ \mathrm{V}$.
- Q13, whose collector is on the positive rail, sees $120\ \mathrm{V} - (v + 1.33\ \mathrm{V})$.
- Q14 sees $(v - 1.33\ \mathrm{V}) + 120\ \mathrm{V}$.

The model cards give $C_{JC}$ = 11.7 pF, $V_{JC}$ = 0.541 V and $M_{JC}$ = 0.329 for the KSA1381 (Q11, Q14), and 8.2 pF, 0.75 V and 0.31 for the KSC3503 (Q12, Q13).

For a sinusoidal node voltage $v = V\sin\theta$, with $\theta = \omega t$, the charging current is $i = C(v)\,\mathrm{d}v/\mathrm{d}t = \omega V\, C(V\sin\theta)\cos\theta$. Its harmonics are

$$
i = \omega V \sum_{k} A_k \cos k\theta , \qquad A_k = \frac{1}{\pi}\int_0^{2\pi} C(V\sin\theta)\,\cos\theta\,\cos k\theta\;\mathrm{d}\theta .
\tag{48}
$$

For a capacitance that grows quadratically, $C = C_0 + C_2 v^2$, the identity $\sin^2\theta\cos\theta = (\cos\theta - \cos 3\theta)/4$ gives $A_1 = C_0 + C_2V^2/4$ and $A_3 = -C_2V^2/4$. A capacitance that is larger at both peaks therefore demands a third-harmonic current. It demands no second harmonic, because $C(v)$ is close to even in $v$. A linear front end delivers only the fundamental, so the missing current $\omega V A_3$ charges the node at $3\omega$ and leaves a voltage $v_3 = \omega V A_3/(3\omega A_1)$ there. The loop divides this voltage by $|1 + T(3\omega)|$, which gives the relative third harmonic of the output:

$$
H_3 \approx \frac{|A_3|}{3\, A_1\, |1 + T(3\omega)|} .
\tag{49}
$$

The sign of the third harmonic follows from the same expansion. With $C = C_0(1 + c\,v^2)$ and a sinusoidal current, the node voltage is $v \approx V(1 - cV^2/4)\sin\theta + (cV^3/12)\sin 3\theta$. The node charges more slowly where its capacitance is larger, so the voltage's peaks flatten.

With Eq. (47) at $V$ = 97 V, the numerical integral of Eq. (48) gives $A_3/A_1$ = −3.17 %, of which the cascodes contribute −1.74 % and the drivers −1.43 %. The simulated loop gain of C2 at 6 MHz is 1.10 at −119°, so $|1 + T|$ = 1.076. Eq. (49) then gives $3.17\,\% / (3 \times 1.076)$ = 0.98 %, or −40.2 dBc. With C1's cascode bases 8 V inside the rails, the result is 1.02 % (−39.8 dBc), against a simulated −41.4 dBc (Table 14).

**The VAS term, worked out.** Each half of the VAS carries the current that satisfies

$$
I R_{EV} + V_T \ln\frac{I}{I_S} = R_C\,(I_0 \pm i_d) ,
\tag{50}
$$

which is the loop of Eq. (19) with the emitter-base voltage written as $V_T\ln(I/I_S)$. Here $I_0$ is the converter's idle current per side and $i_d$ is the change that the drive makes (+ for one half, − for the other). The saturation current $I_S$ is fixed by the simulated 6.85 mA idle current. The node receives $I_9 - I_{10}$.

A full-power 2 MHz sine needs 17.6 mA of node current at the fundamental. With design A's values ($R_C$ = 100 Ω, $R_{EV}$ = 33 Ω, $I_0$ = 9.36 mA), that takes a drive of 3.55 mA per side. Near the current's peaks the off-going half approaches cut-off, and the on-going half cannot make up for its loss, so the node current falls short of the straight line (Figure 24a). The numerical Fourier analysis of Eq. (50) gives a third harmonic of −4.0 % of the node current.

The node integrates this current. For a compressed current $i \propto \cos\theta - k\cos^3\theta$, integration gives $v \propto (1 - 3k/4)\sin\theta - (k/12)\sin 3\theta$, so the voltage's peaks sharpen, and the voltage's third harmonic is a third of the current's, that is 1.34 %. With the loop, this becomes $1.34\,\%/1.076$ = 1.25 %, or −38.1 dBc.

**How the two terms combine.** The capacitance flattens the voltage's peaks and the VAS sharpens them, so in design A and C2 the two terms subtract (Figure 24b). The remainder, $1.25\,\% - 0.98\,\%$ = 0.27 %, or −51.5 dBc, has the VAS's sign. The simulations give −48.1 dBc for C2 and −49.4 dBc for design A. C1 has no VAS, so the capacitance's term stands alone (−41.4 dBc simulated), and its mirrors and level shifters add about 0.2 %.

The phases of the simulated third harmonics confirm the signs. Measured against the fundamental, the third harmonic lies at −112° to −126° in every case dominated by the capacitance (the C1 cases) and at +40° to +52° in every case dominated by the VAS (C2 and design A). The loop rotates both phases, but their means, −119° and +46°, lie 165° apart, close to the 180° of opposite signs (`scripts/harmonic_phases.py`). Table 14 compares Eqs. (47)–(50) with the simulations, and they agree within 0.2–3.4 dB.

The version with 316 Ω and 113 Ω has the same transconductance, but its converter idles at only 4.7 mA per side, half of design A's current. The same node current then drives its VAS deeper towards cut-off, and Eq. (50) gives −5.1 % instead of −4.0 %, or 1.58 % at the output. Its VAS cascodes' bases also sit 10 V inside the rails, which raises the capacitance's term to 1.06 %. The VAS term overshoots the capacitance's term and leaves 0.52 % (−45.7 dBc) with the VAS's sign, against −42.3 dBc at +48° in the simulation.

*Table 14. The third harmonic at 2 MHz into 300 pF from Eqs. (47)–(50), against the simulations of Figure 23 (`scripts/distortion_mechanism.py` and `scripts/distortion_trace.py`, with the phases from `scripts/harmonic_phases.py`).*

| Case | Terms present | Predicted | Simulated | Phase against the fundamental |
|---|---|---|---|---|
| C1, cascodes replaced by junctions | capacitance only | −39.8 dBc | −41.4 dBc | −126° |
| C1, cascodes' capacitance fixed | drivers' capacitance only | −47.0 dBc | −48.3 dBc | −112° |
| C2, cascodes' capacitance fixed | VAS minus the drivers' capacitance | −41.9 dBc | −41.7 dBc | +40° |
| C2 as designed | VAS minus all capacitance | −51.5 dBc | −48.1 dBc | +51° |
| Design A | VAS minus all capacitance | −51.5 dBc | −49.4 dBc | +52° |
| C2 with 316 Ω and 113 Ω (cascode bases 10 V inside the rails) | larger VAS term minus all capacitance | −45.7 dBc | −42.3 dBc | +48° |

::: side
![Figure 24](figures/fig11_distortion_mechanism.png)

*Figure 24. (a) The VAS's node current against the change of the converter's current per side, from Eq. (50), for design A's values and for the 316 Ω/113 Ω version, with their small-signal tangents (dashed). The band marks the drive of a full-power 2 MHz sine. (b) The third-harmonic terms of the output over one period, from Eqs. (47)–(50). The node capacitance's term flattens the peaks, the VAS's term sharpens them, and their sum is small.*

:::

C1 therefore distorts more not because of anything particular to it, but because it lacks the partial cancellation that the VAS of design A and C2 happens to provide. That cancellation was not designed. It depends on the VAS's emitter resistors and idle current, on the cascodes' capacitance law, and probably on temperature and part spread. It is also sensitive: moving C2's input-cascode bases by ±40 mV changes the converter's idle current by ±0.38 % and the VAS's by ±1.4 %, and that moves the distortion from 0.49 % to 0.58 %. Since the VAS's idle current drifts by 0.9 % per kelvin (Section 3.2), a temperature change of about 1.5 K in the VAS transistors moves it as far as these ±40 mV do. The finding of Section 5.7 fits this picture: the FZT558, whose capacitance is larger and depends more on voltage, doubles design A2's distortion.

Without the cancellation, this node and output stage give about 0.9 % at full power and 2 MHz, and a distortion of 0.5 % is reached only with it. The voltage dependence can be reduced in three ways, none of which has been tried here.

- The cascodes and drivers can be replaced by types with a smaller collector-base capacitance.
- Their junctions can be kept further from zero bias, with higher rails or with cascode bases closer to the rails.
- More fixed capacitance at the node dilutes the variation, at the cost of slew rate (Table F).

**Which variant to build.** C2 is the op-amp front end to choose. It keeps design A's performance, including the cancellation that halves its distortion, and it takes its DC accuracy, noise and input behaviour from one well-specified part. It also needs eight fewer transistors in the input stage. C1 is the simplest and fastest variant. Its 1.1 % of distortion at 2 MHz is the node's own distortion plus about 0.2 % from its mirrors and level shifters. It suits a piezo actuator, whose own hysteresis is far larger than 1 % (Section 5.3). For an electro-optic modulator, either variant would benefit from a node whose capacitance depends less on voltage.

### 5.11 The step responses of all versions

A step from −100 V to +100 V is the hardest large signal the amplifier has to follow. In one trace, it shows what the frequency-domain results only imply: what limits each version's speed, whether the current limiter intervenes, how far the output overshoots and how soon it settles. Sections 5.1–5.10 give these numbers for each version separately (Tables 5, 8, 9, 10, 13 and 55). Figure 25 and Table 15 put them side by side, each version driving the load it was designed for, which is 300 pF behind 47 Ω for the single amplifiers and 1 nF for the versions built from four modules. In every run the input steps by 5 V with a 1 ns edge (by 2.5 V on each side of a bridge), so that the voltage across the load steps from −100 V to +100 V.

::: narrow
![Figure 25](figures/fig15_step_all_versions.png)

*Figure 25. The rising edge of a −100 V to +100 V step across the load, against the time after the input edge. (a) The single amplifiers into 300 pF behind 47 Ω, that is, designs A, A2, B, C1 and C2, and designs A and C2 with the FQP3P50 and FDP5N50NZ MOSFET pair and the 0.82 Ω source resistors of Section 6.2 (dashed). (b) Four design-A1 modules in parallel (Section 5.8) and the bridges with two and four modules per side (Section 5.9), all into 1 nF; for the bridges, the voltage is the difference between the two sides. Table 15 lists both edges.*

:::

*Table 15. The ±100 V steps of Figure 25. Paired entries give the rising / falling edge. The columns list the time from 10 % to 90 % of the step, the steepest slope of the voltage across the load, the overshoot, and the time from the input edge until the voltage stays within 1 % of the step of its final value. The last column is the largest collector current of the NPN-side limiter QL1 on the rising edge (`scripts/step_limiter_probe.py`, and `scripts/bridge_step_probe.py` for the bridges). The other columns come from the runs behind Tables 5, 8, 9, 10, 13 and 55.*

| Version | Load | 10–90 % time | Steepest slope | Overshoot | Within 1 % after | Limiter current |
|---|---|---|---|---|---|---|
| Design A | 300 pF | 84 / 82 ns | 2200 / 2260 V/µs | 0.2 / 0.0 % | 141 / 139 ns | 1.0 mA |
| Design A2 | 300 pF | 103 / 101 ns | 1780 / 1830 V/µs | 0.5 / 0.0 % | 169 / 172 ns | 0.1 mA |
| Design B | 300 pF | 73 / 91 ns | 3930 / 4460 V/µs | 0.2 / 0.3 % | 117 / 184 ns | 76 mA |
| Design C1 | 300 pF | 72 / 82 ns | 3120 / 3440 V/µs | 0.8 / 2.1 % | 121 / 163 ns | 38 mA |
| Design C2 | 300 pF | 81 / 84 ns | 2490 / 2600 V/µs | 0.0 / 0.0 % | 142 / 145 ns | 7.3 mA |
| Design A, MOSFET pair, 0.82 Ω | 300 pF | 84 / 82 ns | 2210 / 2250 V/µs | 0.0 / 0.0 % | 150 / 144 ns | 1.7 mA |
| Design C2, MOSFET pair, 0.82 Ω | 300 pF | 83 / 77 ns | 2380 / 2640 V/µs | 0.0 / 0.0 % | 152 / 144 ns | 7.7 mA |
| Four modules, single-ended | 1 nF | 81 / 78 ns | 2240 / 2320 V/µs | 0.5 / 0.5 % | 133 / 130 ns | 0.1 mA |
| Bridge, two modules per side | 1 nF | 143 / 143 ns | 2130 / 2130 V/µs | 0.7 / 0.7 % | 204 / 205 ns | 57 mA |
| Bridge, four modules per side | 1 nF | 73 / 73 ns | 2820 / 2820 V/µs | 0.0 / 0.0 % | 150 / 151 ns | 2.4 mA |

**Where the front end sets the edge.** In designs A, A2 and C2, in their MOSFET versions and in the single-ended four-module amplifier, the limiter takes little or nothing from the high-impedance node during the edge. It takes at most 1.7 mA, except in C2, where it takes up to 7.3 mA (7.7 mA with the MOSFET pair) near the steepest point and lowers the slope by 3 %, from 2570 V/µs without the limiter to 2490 V/µs. The edges of these versions are therefore set by the current that the front end can push into the node (Eq. (23)).

Design A's node slews at 2280 V/µs (Section 3.2), and its output follows at 2200–2260 V/µs. Design A2 is the slowest, at 1780–1830 V/µs, because its FZT parts, above all its doubled drivers, add capacitance to the node (Section 5.7). C2's op amp drives its VAS harder than design A's input stage can (Section 5.10), so C2 slews 13–15 % faster into 300 pF. The MOSFET versions with 0.82 Ω source resistors have 10–90 % times within 7 ns of those of their bipolar counterparts and settle to within 1 % up to 10 ns later. Section 6.2 shows why they need the lower resistors. None of these versions overshoots by more than 0.5 %.

**Where the limiter shapes the edge.** In designs B and C1 the front end can deliver more current than the output stage's limiter allows. Design B's current-feedback input stage drives the node in proportion to its error, so at the start of a full step its output current reaches 1.18 A within 27 ns, beyond the limiter's onset of 0.7–0.8 A (Section 3.1). The limiter transistor then draws up to 76 mA from the node and, like the limiters of the two-per-side bridge (Section 5.9), it overshoots. The output current falls to 0.40 A by 50 ns, as the output passes 0 V, and recovers to 0.60 A once the limiter lets go. This dip appears as the kink in design B's edge in Figure 25a. Without the limiter, the same step reaches 1.34 A and 4480 V/µs and shows no kink (`scripts/step_limiter_probe.py`).

C1's limiter acts more gently. It draws up to 38 mA, holds the output current to 0.94 A instead of the 1.06 A that it reaches without the limiter, and leaves a smooth edge at 3120–3440 V/µs. C1 overshoots the most of all versions, by 0.8 % on the rising and 2.1 % on the falling edge.

**The four-module versions.** Each of the four single-ended modules carries a quarter of the load current, at most 0.56 A, and none of their limiters acts. The edge into 1 nF is therefore as fast as design A's into 300 pF (2240–2320 V/µs). In the bridge with four modules per side, each module carries 0.70 A at the steepest point, which is at the limiter's onset, and its limiter conducts no more than 2.4 mA. This bridge has the cleanest edge of all, with 73 ns from 10 % to 90 % and no overshoot. With two modules per side, each module would have to carry twice that current, so its limiter draws up to 57 mA and splits the edge into the two surges of Figure 25b (Section 5.9).

**What the steps show.** Every version settles to within 1 % of its final value 117–205 ns after the input edge. Designs A, A2 and C2, their MOSFET versions, the single-ended four-module amplifier and the bridge with four modules per side do so with their limiters nearly idle and with at most 0.5 % of overshoot. In designs B and C1 and in the bridge with two modules per side, the limiters act during the edge. B and C1 are faster at first, the bridge is slowed, and C1 overshoots by up to 2.1 %.

### 5.12 Distortion against frequency, amplitude and load

The distortion figures of the preceding sections are for full swing at 1 and 2 MHz, the design point. Most signals are slower or smaller than that, so how the distortion falls away from the design point matters as much as its value there. Section 5.10 also left one term unexplained: design A's second harmonic grows from −64 dBc without load to −52 dBc into 300 pF. This section sweeps the frequency and the amplitude for designs A, B and C2 (Figure 26, Table 16), shows that Section 5.10's two third-harmonic terms account for design A's third harmonic across the sweep (Table 17), and traces the second harmonic to the output pair (Table 18, Figure 27).

Every run settles for 45 µs before ten periods are stored, as in Section 4. At 3 MHz, a run of design A that settles for 200 µs instead gives the same distortion to four digits. Below 1 MHz, the largest internal time step grows in proportion to the period, to 2 ns at 100 kHz. At 100 kHz into 300 pF, a run with the 0.25 ns step of the 1–2 MHz runs gives the same result to the digits shown, namely 0.0508 % of distortion, −101.5 dBc of second harmonic and −66.1 dBc of third harmonic (`scripts/distortion_sweeps.py`).

![Figure 26](figures/fig16_distortion_sweeps.png)

*Figure 26. Total harmonic distortion (harmonics 2–10) of designs A, B and C2 (a) against frequency with the full ±100 V input range and (b) against the output amplitude at 2 MHz, into 300 pF behind 47 Ω (solid) and without load (dashed).*

**Below 1 MHz the distortion falls in proportion to the frequency.** From 1 MHz down to 100 kHz, every design's distortion falls tenfold, with or without load. Design A's falls from 0.46 % to 0.051 %, design B's from 0.75 % to 0.076 % and C2's from 0.50 % to 0.056 %, and the third harmonic makes up almost all of it (Table 16).

Section 5.10's capacitance term explains the proportionality. At a given amplitude, the node's charging current and its third harmonic both grow in proportion to the frequency, so the capacitance's open-loop term $|A_3|/(3A_1)$ of Eq. (49) does not depend on the frequency. The loop divides this term by $|1 + T(3f)|$. Above the dominant pole (6.9 kHz, Section 3.5), the loop gain falls as $1/f$, so that $|T(3f)| \approx f_K/(3f)$, where $f_K$ is the frequency at which the loop gain's $1/f$ asymptote crosses unity. Eq. (49) then becomes

$$
H_3 \approx \frac{|A_3|}{A_1}\,\frac{f}{f_K} \qquad (f \ll f_K) ,
\tag{51}
$$

which describes a third harmonic that grows in proportion to the frequency. For design A at 100 V, Eq. (48) gives $|A_3|/A_1$ = 3.52 %. The simulated loop gain at 300 kHz gives $|1 + T|$ = 24.2, so $f_K$ = 24.2 × 0.3 MHz = 7.3 MHz, which is the value that Eq. (22) gives with the simulated transconductance and node capacitance (Section 3.2). Eq. (51) then gives 3.52 % × 0.1/7.3 = 0.048 % at 100 kHz, against a simulated third harmonic of 0.050 % (−66.1 dBc). At 1 MHz it gives 0.48 %, against 0.45 % (−46.9 dBc); at that frequency the VAS term already takes a little off.

**The VAS term and the cancellation near 2 MHz.** The VAS's drive is the node's charging current, which grows in proportion to the frequency, and the VAS's compression grows as the square of its drive (Eq. (50)). The VAS term therefore grows as $f^2$ before the loop and as $f^3$ after it. Table 17 evaluates both terms at every point of design A's sweep without load, with the simulated amplitude and the simulated $|1 + T(3f)|$ (`scripts/distortion_model_sweep.py`). Together they reproduce the simulated third harmonic within 0.5 dB from 100 kHz to 1.5 MHz.

At 1.5 MHz the VAS term already cancels a third of the capacitance term, and at 2 MHz the two nearly cancel, with 1.15 % against 1.25 % before the loop. The simulated −49.6 dBc at 2 MHz is the remainder of that cancellation. It depends on details that Eqs. (47)–(50) leave out, and Section 5.10 showed it to be sensitive to bias. The cancellation is why design A's distortion is highest near 1.5 MHz (0.50 % without load) and slightly lower at 2 MHz (0.44 %).

**Above 2 MHz.** At 3 MHz all three designs distort 1.6–1.9 % at full swing. In design A the VAS term is then 2.4 times the capacitance term, and the two together give −35.2 dBc, against −35.3 dBc simulated (Table 17). The loop no longer reduces this distortion: $|1 + T(9\ \mathrm{MHz})|$ is 0.83, so near the crossover the loop even enlarges the third harmonic slightly. Design A also uses 84 % of its slew rate at 3 MHz (1850 V/µs of its 2200 V/µs), and its amplitude falls to 96 V without load and to 94 V into 300 pF. The amplifiers are specified to 2 MHz, and these figures show the margin above that frequency.

**Against amplitude.** At a fixed frequency and a small amplitude, both terms grow as the square of the amplitude. The capacitance term does so because $C(v)$ of Eq. (47) is close to a parabola near 0 V, and the VAS term because its compression grows as the square of its drive. The third harmonic therefore grows by 12 dB for each doubling of the amplitude. Design A's third harmonic grows from −92.4 dBc at 10 V to −80.4 dBc at 20 V and −65.1 dBc at 50 V, all without load at 2 MHz. Above 50 V the cancellation sets in. At 75 V the third harmonic (−62.3 dBc) is only 3 dB above its value at 50 V, and at 100 V the VAS term has overtaken the capacitance term (Table 17). Without load, design A's distortion at 2 MHz is 0.007 % at 10 V, 0.065 % at 50 V and 0.44 % at 100 V.

**Designs B and C2.** C2 keeps design A's node and VAS, and its distortion follows design A's within 10 % at every point of the sweep. Design B's distortion grows in proportion to the frequency up to 2 MHz, without design A's flattening, and reaches 1.36 % at 2 MHz without load. Its third harmonic is larger at every frequency (−62.6 dBc at 100 kHz against design A's −66.1 dBc), for the reasons given in Section 5.3: its input stage carries the full feedback current, and its loop gain is lower.

*Table 16. Total harmonic distortion of designs A, B and C2 at full swing (±100 V input range) against frequency, and at 2 MHz against the output amplitude, without load and into 300 pF behind 47 Ω (`scripts/distortion_sweeps.py`).*

| | A, no load | A, 300 pF | B, no load | B, 300 pF | C2, no load | C2, 300 pF |
|---|---|---|---|---|---|---|
| 100 kHz | 0.051 % | 0.051 % | 0.076 % | 0.076 % | 0.056 % | 0.056 % |
| 200 kHz | 0.10 % | 0.10 % | 0.15 % | 0.15 % | 0.11 % | 0.11 % |
| 500 kHz | 0.25 % | 0.25 % | 0.38 % | 0.38 % | 0.27 % | 0.27 % |
| 1 MHz | 0.46 % | 0.45 % | 0.75 % | 0.72 % | 0.50 % | 0.48 % |
| 1.5 MHz | 0.50 % | 0.48 % | 1.08 % | 1.02 % | 0.52 % | 0.49 % |
| 2 MHz | 0.44 % | 0.48 % | 1.36 % | 1.28 % | 0.47 % | 0.53 % |
| 3 MHz | 1.74 % | 1.89 % | 1.73 % | 1.62 % | 1.72 % | 1.87 % |
| 2 MHz, 10 V | 0.007 % | 0.034 % | 0.025 % | 0.049 % | 0.007 % | 0.037 % |
| 2 MHz, 20 V | 0.016 % | 0.084 % | 0.057 % | 0.12 % | 0.016 % | 0.090 % |
| 2 MHz, 50 V | 0.065 % | 0.26 % | 0.25 % | 0.38 % | 0.064 % | 0.27 % |
| 2 MHz, 75 V | 0.11 % | 0.28 % | 0.61 % | 0.64 % | 0.10 % | 0.30 % |

*Table 17. Design A's third harmonic without load, compared with Section 5.10's two terms: the capacitance term $+|A_3|/(3A_1)$ (Eqs. (47)–(48)) and the VAS term $k_3/3$ (Eq. (50), for the node's charging current at that point). Positive values flatten the peaks, and negative values sharpen them. Both terms are given before the loop, and the predicted levels in dBc are these terms divided by the simulated $|1 + T(3f)|$ (`scripts/distortion_model_sweep.py`).*

| Frequency, amplitude | Capacitance term | VAS term | $\lvert 1 + T(3f) \rvert$ | Capacitance term alone | Both terms | Simulated |
|---|---|---|---|---|---|---|
| 100 kHz, 100 V | +1.17 % | −0.001 % | 24.2 | −66.3 dBc | −66.3 dBc | −66.1 dBc |
| 200 kHz, 100 V | +1.17 % | −0.004 % | 12.1 | −60.3 dBc | −60.3 dBc | −60.1 dBc |
| 500 kHz, 100 V | +1.17 % | −0.03 % | 4.83 | −52.3 dBc | −52.5 dBc | −52.2 dBc |
| 1 MHz, 100 V | +1.17 % | −0.12 % | 2.40 | −46.2 dBc | −47.2 dBc | −46.9 dBc |
| 1.5 MHz, 100 V | +1.17 % | −0.40 % | 1.59 | −42.6 dBc | −46.3 dBc | −46.4 dBc |
| 2 MHz, 99 V | +1.15 % | −1.25 % | 1.19 | −40.3 dBc | −61.2 dBc | −49.6 dBc |
| 3 MHz, 96 V | +1.02 % | −2.46 % | 0.83 | −38.2 dBc | −35.2 dBc | −35.3 dBc |
| 2 MHz, 10 V | +0.007 % | −0.004 % | 1.19 | −84.3 dBc | −90.5 dBc | −92.4 dBc |
| 2 MHz, 20 V | +0.029 % | −0.015 % | 1.19 | −72.1 dBc | −78.5 dBc | −80.4 dBc |
| 2 MHz, 50 V | +0.20 % | −0.12 % | 1.19 | −55.6 dBc | −63.3 dBc | −65.1 dBc |
| 2 MHz, 75 V | +0.51 % | −0.38 % | 1.19 | −47.4 dBc | −59.5 dBc | −62.3 dBc |

**The second harmonic into a capacitive load.** Without load, design A's second harmonic at 2 MHz is −63.5 dBc. Into 300 pF it is −52.2 dBc, about half of the total distortion of 0.48 %. It grows with the load, to −58.0 dBc at 100 pF, −53.5 dBc at 200 pF and −51.6 dBc at 400 pF (Figure 27a). Into 300 pF it also grows with the frequency, from −70.1 dBc at 1 MHz to −60.9 dBc at 1.5 MHz.

An amplifier whose two halves are exact mirror images makes no even harmonics, because each half-cycle is then the negative of the other. The script `scripts/h2_trace.py` therefore makes design A symmetric step by step. Each step replaces a PNP transistor by the exact mirror image of its NPN partner, that is, a PNP with the NPN's own model card, and re-sets RCA and RB1 for 5 mA in the clamp and 50 mA in the output pair (Table 18).

- *With every PNP mirrored*, the second harmonic falls below −180 dBc, the simulator's numerical floor, which confirms the method.
- *With only the PNP output transistor mirrored*, the second harmonic no longer depends on the load. It is −62.0 dBc without load, −61.8 dBc into 300 pF and −61.7 to −62.0 dBc for every load up to 400 pF. The whole load-dependent part therefore comes from the difference between the MJE15034 and the MJE15035.
- *The difference that matters.* Starting from the mirrored pair, the PNP is given one group of the MJE15035's model parameters at a time. Only the base resistance brings the load-dependent part back. With the MJE15035's RB of 3.62 Ω and RBM of 0.10 Ω, in place of the MJE15034's 0.41 Ω for both, the second harmonic into 300 pF is −51.5 dBc, against design A's −52.2 dBc. The other groups leave it between −59.3 and −66.3 dBc. These groups are the knee of high-level injection (IKF, 0.16 A against 0.90 A), the rest of the DC law, the Early voltage, the transit time and the two junction capacitances.
- *Without load*, most of the second harmonic comes from the two transistors' unequal collector-base capacitance. Giving the mirrored PNP the MJE15035's CJC, VJC, MJC and XCJC yields −64.4 dBc at −178° against the fundamental, close to design A's −63.5 dBc at −166°.

![Figure 27](figures/fig17_h2_trace.png)

*Figure 27. (a) Design A's second harmonic at 2 MHz with the full ±100 V input range against the load capacitance (behind 47 Ω), as designed, with the PNP output transistor replaced by the mirror image of the MJE15034, and with the PNP driver mirrored as well. (b) The two output transistors' emitter currents over one period into 300 pF, against the phase of the output voltage (with its positive peak at 90° and its negative peak at 270°), as designed (solid) and with the mirrored output pair (dashed).*

Figure 27b shows what the base resistance does. As the output passes its negative peak, the load current reverses and the PNP must hand over to the NPN. The PNP turns off late: 30° after the peak it still carries 45 mA, whereas the mirrored PNP has stopped conducting. Near that peak, up to 94 mA flows through both transistors at once, against 50 mA near the positive peak, where the NPN turns off promptly. The NPN supplies the PNP's remaining current on top of the load current.

The two half-cycles therefore differ. Their difference is the even part of the output, $[v(t) + v(t + T/2)]/2$, which contains every even harmonic and nothing else. It is 546 mV peak to peak, against 162 mV with the mirrored pair, and it is largest just after the voltage peaks (`scripts/h2_waveforms.py`).

The time scale of the late turn-off follows from the base's time constant. Before the collector current can stop, the charge in the base must leave through the base resistance $r_{bb}$, which is the resistance between the base terminal and the active base. With the base-emitter capacitance, it forms the time constant

$$
\tau_B = r_{bb}\,\bigl(C_{je} + g_m \tau_F\bigr) ,
\tag{52}
$$

where $C_{je}$ is the emitter junction's depletion capacitance, $g_m \tau_F$ is the diffusion capacitance, $\tau_F$ is the forward transit time (TF in the model cards) and $g_m = I_C/(N_F V_T)$.

At 100 mA and the idle base-emitter voltages (0.56 V and 0.62 V), the MJE15034's card gives $g_m$ = 3.78 S, $g_m\tau_F$ = 3.90 nF and $C_{je}$ = 3.00 nF, so with $r_{bb}$ = 0.41 Ω Eq. (52) gives 0.41 Ω × 6.90 nF = 2.8 ns. The MJE15035's card gives 4.55 S, 6.18 nF and 2.69 nF, and with its 3.62 Ω of base resistance the time constant is 3.62 Ω × 8.87 nF = 32 ns. A time of 32 ns is 23° of a 2 MHz period, the order of the PNP's late turn-off in Figure 27b, whereas 2.8 ns is 2°.

Because the delay is a fixed time, it takes a larger share of the period at higher frequencies. A larger load current also leaves more charge in the base to remove. The second harmonic therefore grows with the frequency and with the load.

The same holds at smaller amplitudes. At 10 V and 50 V into 300 pF, design A's second harmonic is −69.7 dBc and −54.1 dBc. With the mirrored output pair it is −82.7 dBc and −69.0 dBc, and with the mirrored pair given only the MJE15035's resistances it is back at −69.8 dBc and −54.2 dBc (`scripts/h2_trace.py amplitudes`). At 10 V the load's 37 mA peak stays below the 50 mA idle current, so neither transistor turns off. At that amplitude, the slow base acts through an unequal small-signal response of the two halves rather than through a late turn-off.

The data sheet cannot show how large this effect is in a real part. Its pages 2–4 give the current gain, the saturation and on voltages and the transition frequency, but no base resistance and no switching times. The 3.62 Ω is therefore onsemi's model fit, and nothing in the data sheet confirms or refutes it. A bench measurement of the second harmonic into 300 pF, compared with that without load, would settle the question. The MJE15035 is the only PNP that passes Section 6.1's hard limits, so the asymmetry comes with the part.

**How the node's transistors are paired.** Mirroring the PNP driver as well raises the second harmonic without load from −62.0 dBc to −54.6 dBc (Table 18). In the design, each half of the node carries one KSA1381 and one KSC3503 collector-base capacitance, with Q11 and Q13 on the positive side and Q12 and Q14 on the negative side. The node's capacitance of Eq. (47) is therefore nearly even in $v$ and makes almost no second harmonic. A mirrored driver puts two KSC3503-type junctions on the negative side, and the balance is lost. A substitution in these positions should therefore be made in pairs, Q11 together with Q14 and Q12 together with Q13, so that each half of the node keeps one transistor of each type.

*Table 18. The trace of design A's second harmonic at 2 MHz with the full ±100 V input range (`scripts/h2_trace.py`). "Mirrored" means a PNP with its NPN partner's own model card. In each case RCA is set for 5 mA in the clamp and RB1 for 50 mA in the output pair. The phase is that of the second harmonic against the fundamental, $\arg X_2 - 2\arg X_1$.*

| Case | Second harmonic, no load | Second harmonic, 300 pF | Phase, no load / 300 pF | THD, no load / 300 pF |
|---|---|---|---|---|
| Design A as designed | −63.5 dBc | −52.2 dBc | −166° / −75° | 0.44 % / 0.48 % |
| PNP output transistor mirrored (MJE15034M) | −62.0 dBc | −61.8 dBc | −88° / −79° | 0.39 % / 0.30 % |
| … with the MJE15035's IKF | −61.7 dBc | −61.9 dBc | −87° / −69° | 0.39 % / 0.30 % |
| … with its IS, NF, BF, ISE, NE | −61.7 dBc | −64.3 dBc | −86° / −57° | 0.39 % / 0.30 % |
| … with its VAF | −61.3 dBc | −61.1 dBc | −84° / −78° | 0.39 % / 0.32 % |
| … with its TF, XTF, VTF, ITF | −61.8 dBc | −59.3 dBc | −87° / −80° | 0.39 % / 0.31 % |
| … with its CJC, VJC, MJC, XCJC | −64.4 dBc | −66.3 dBc | −178° / −169° | 0.44 % / 0.36 % |
| … with its CJE, VJE, MJE | −61.6 dBc | −60.6 dBc | −86° / −76° | 0.39 % / 0.31 % |
| … with its RB, RBM, IRB, RE, RC | −62.1 dBc | −51.5 dBc | −98° / −67° | 0.39 % / 0.45 % |
| PNP driver also mirrored (KSC3503M) | −54.6 dBc | −54.7 dBc | −116° / −115° | 0.39 % / 0.30 % |
| Every PNP mirrored | below −180 dBc | below −180 dBc | — | 0.29 % / 0.16 % |

**What the sweeps mean in use.** Away from the design point the amplifiers are much cleaner. At full swing the distortion falls in proportion to the frequency below 1 MHz, to 0.05–0.08 % at 100 kHz. At 2 MHz it falls with the square of the amplitude, to 0.007 % at 10 V without load in designs A and C2. Into a capacitive load at small and medium amplitudes, the output pair's second harmonic sets the distortion instead. In design A the distortion is then 0.034 % at 10 V and 0.26 % at 50 V into 300 pF, against 0.007 % and 0.065 % without load. For an electro-optic modulator, whose phase follows the drive voltage linearly, this second-harmonic term is the one to measure on the bench. For a piezo actuator, whose own hysteresis is far larger, none of these figures matters.

### 5.13 A sustained short at the output, and large capacitive loads

A laboratory amplifier's output gets shorted sooner or later, by a damaged cable, a failed piezo stack or a slipped probe, and a commercial unit is expected to survive it: benchmark 1's manual says that it cannot be damaged by "a temporary short-circuit condition" (p. 2). The current limiter of Section 5.4 holds the output current near 1 A, but that does not keep the output transistor inside its safe operating area. This section works out what a sustained short does to the output stage, what a larger series resistor would give up in return for surviving it without a shutdown, how fast an additional shutdown circuit must act, and where second breakdown rather than heat sets the limit. The analysis rests on closed-form estimates and on data-sheet curves read by eye (`scripts/short_circuit_numbers.py`); only the delayed fold-back limit at the end of the section is simulated. The shutdown circuit itself is not designed here (Section 7).

**The dissipation in a short.** The short considered here is at the output connector, after $R_S$. Because the feedback is taken from outi (Section 3.1), the loop drives outi to the commanded voltage $V_{cmd}$, and the current is $I = V_{cmd}/R_S$ until the limiter caps it. The conducting output transistor then has $V_{CE} = V_{rail} - I(R_S + R_O)$ across it and dissipates

$$
P = I\,\big[V_{rail} - I\,(R_S + R_O)\big] ,
\tag{53}
$$

where $V_{rail}$ = 120 V is the rail on the conducting side and $R_O$ is the emitter resistor. $P$ is largest when the transistor has half the rail voltage across it:

$$
P^* = \frac{V_{rail}^2}{4\,(R_S + R_O)} \quad \text{at} \quad I^* = \frac{V_{rail}}{2\,(R_S + R_O)} , \quad V_{CE} = \frac{V_{rail}}{2} .
\tag{54}
$$

With $R_S$ = 47 Ω and $R_O$ = 1 Ω, $I^*$ = 120 V / (2 × 48 Ω) = 1.25 A and $P^*$ = (120 V)² / (4 × 48 Ω) = 75 W at $V_{CE}$ = 60 V. The limiter's 0.9–1.2 A (Section 5.4) lies just below $I^*$, so it lowers the worst case only to 69–75 W. Behind $R_S$, it is therefore the series resistor, not the limiter, that sets the stress. With the MOSFETs' 0.82 Ω source resistors, $P^*$ is 75.3 W.

Table 19 lists the stress as a function of the command. A command below 0.7 V / 1 Ω × 47 Ω = 33 V never reaches the limiter's onset (Eq. (17)), yet with a 10 V command the transistor already dissipates 23 W at 110 V. A full-scale sine command gives an average of 30.7–32.7 W per transistor and 31–51 W in $R_S$ for limits of 0.9–1.2 A (Eq. (53) averaged over a period, with the loop taken as ideal).

*Table 19. A short behind $R_S$ with a DC command (design A, ±120 V rails, $R_S$ = 47 Ω, $R_O$ = 1 Ω; `scripts/short_circuit_numbers.py`). The last four columns compare the current with the MJE15034's DC and 100 ms lines at the same $V_{CE}$ (data sheet, Fig. 2, p. 2, case at 25 °C).*

| Command | Current | $V_{CE}$ | Output transistor | $R_S$ | DC line | 100 ms line | Current / DC line | Current / 100 ms line |
|---|---|---|---|---|---|---|---|---|
| 10 V | 0.21 A | 110 V | 23 W | 2 W | 0.17 A | 0.36 A | 1.2 | 0.59 |
| 20 V | 0.43 A | 100 V | 42 W | 9 W | 0.21 A | 0.47 A | 2.0 | 0.91 |
| 30 V | 0.64 A | 89 V | 57 W | 19 W | 0.27 A | 0.62 A | 2.3 | 1.03 |
| 40 V | 0.85 A | 79 V | 67 W | 34 W | 0.36 A | 0.86 A | 2.4 | 0.99 |
| 100 V, limit at 0.9 A | 0.90 A | 77 V | 69 W | 38 W | 0.38 A | 0.94 A | 2.4 | 0.96 |
| 100 V, limit at 1.2 A | 1.20 A | 62 V | 75 W | 68 W | 0.61 A | 1.64 A | 2.0 | 0.73 |

**Surviving it without a shutdown.** As designed, the stage cannot carry a sustained short. From a command of 8 V upwards (0.17 A at 112 V, 19 W), the operating point lies beyond the MJE15034's DC line, and from 20 V upwards the current exceeds that line by a factor of 2.0–2.4 (Table 19). In the worst case, the junction would sit $P R_{\theta JC}$ = 75 W × 2.5 K/W = 188 K above the case, where $R_{\theta JC}$ is the junction-to-case resistance (data sheet, p. 2). The series resistor $R_S$, sized in Section 3.1 for the 19 W of Section 5.4's overloads, would have to carry 38–68 W.

Two cures would avoid a shutdown: more silicon or a larger series resistor. More silicon does not suit this amplifier. Carrying 75 W indefinitely inside the DC line with a warm case needs about three output pairs per side and some 75 W more of heat sink, and Section 5.5 found that a single extra pair already raises the distortion at 2 MHz from 0.48 % to 0.83 % and costs about 7° of phase margin. The other cure, a larger $R_S$, trades bandwidth for safety.

**A larger series resistor: bandwidth for safety.** By Eq. (54), 150 Ω lowers the worst dissipation of a short to 23.8 W and 200 Ω to 17.9 W, at 0.40 A and 0.30 A respectively, both at 60 V. Both operating points lie inside the MJE15034's DC line even with a warm case (0.57 A at 60 V with the 0.86 derating described below). With 200 Ω the junction stays near 60 °C + 17.9 W × 2.5 K/W = 105 °C. From about 150 Ω upwards, the output transistors therefore survive a sustained short without a shutdown, whereas 100 Ω still leaves 35.6 W and a junction near 149 °C.

With 200 Ω, a full-scale step into any capacitor requires only $2V_p/R_S$ = 1.0 A, which is within the limit. The node outi therefore rises close to its final voltage, and the transistor starts at 19–39 V instead of 162 V (Eq. (57) with that current), which also removes the second-breakdown risk of large capacitors. Stability improves as well. A large load reflects at most $1/(2\pi f_{T,\mathrm{out}} R_S)$ onto the node (Eq. (35)), which is 13 pF with 200 Ω against 56 pF with 47 Ω, and by Eq. (36) this cuts the output stage's lag with 10 nF from 22° to about 15°.

The price is the low-pass filter of Eq. (5). With 200 Ω and 300 pF its corner lies at 2.65 MHz, and the load sees 1.95 dB less than outi at 2 MHz. To put 100 V across the load there, outi must reach $100\ \mathrm{V} \times \sqrt{1 + (2\pi f R_S C_L)^2}$ = 125 V, beyond design A's ±113 V clipping level. On ±120 V rails the load then gets at most 90 V at 2 MHz, and the full ±100 V only up to 1.4 MHz. A ±100 V step into 300 pF takes about 150 ns from 10 % to 90 % instead of about 80 ns, according to a model in which outi ramps at 2200 V/µs and the load follows through $R_S$. At 47 Ω this model gives 77 ns, where the simulation gives 84 ns (Table 15). The heat moves into $R_S$, which dissipates 14 W at full power and 50–64 W in a sustained short. It must therefore be a large power resistor on the heat sink, with a slow thermal protection acting on a time scale of seconds, which is simpler than the 1 ms shutdown described below.

A large series resistor is what benchmark 1 uses: it has about 200 Ω in series with its output and a maximum current of 300 mA (manual, pp. 2 and 6). With these, its full ±130 V reaches 300 pF only up to $I/(2\pi C_L V_p)$ = 0.3 A / (2π × 300 pF × 130 V) = 1.2 MHz. Where full swing at 2 MHz into 300 pF is not needed, a larger $R_S$ is the simpler way to a robust amplifier (`scripts/series_resistor_tradeoff.py`). This amplifier's specification includes that swing, so the design keeps 47 Ω, and the stage then needs the shutdown that follows.

**A shutdown instead.** With 47 Ω, the practical cure is to turn the output stage off when an overload persists. The limiter already caps the current on the time scale of an edge (Section 5.4), so a second, slower circuit only has to recognise a lasting overload, turn both output transistors off, and then latch or retry after a pause. If it retries once a second, a permanent short would dissipate 75 W × 1 ms / 1 s = 75 mW on average. The detector must estimate the dissipation, $V_{CE} I$, rather than watch the limiter alone, because shorts with commands below 33 V never reach the limiter's onset. A threshold $P_{th}$ of about 20 W per transistor catches every short that leaves the DC line (19 W and more), while full power into 300 pF dissipates only 12.8–14.4 W per transistor with the bipolar pair (Table A) and 17.0–18.5 W with the MOSFETs (Table 55). The MOSFET stage, which has no second breakdown, can use a threshold of 25 W. Such a detector also trips on the 1 nF overload of Section 5.4 (25–32 W per device), which lies outside the specification.

**How fast the shutdown must act: heat.** Two limits set the required speed: the junction temperature and second breakdown. For the junction temperature, the starting point is a device that has been running at full power $P_0$, with its case held at $T_C$ by the heat sink. When the short raises its dissipation to $P$, the junction temperature follows

$$
T_J(t) = T_C + P_0\,R_{\theta JC} + (P - P_0)\,Z_{\theta JC}(t) ,
\tag{55}
$$

where $Z_{\theta JC}(t)$ is the data sheet's single-pulse transient thermal impedance, which rises from nearly zero to $R_{\theta JC}$ over about a second. For the MJE15034 with $T_C$ = 60 °C (an assumed heat-sink condition; Table 20 also gives 40 °C), $P_0$ = 14.4 W (Table A) and $P$ = 75 W, the junction starts at 60 °C + 14.4 W × 2.5 K/W = 96 °C. It reaches 150 °C when $Z_{\theta JC}$ = (150 − 96) K / 60.6 W = 0.89 K/W, a value that the curve in the data sheet's Fig. 3 (p. 2) attains after 17 ms, at $r(t)$ = 0.36 of the full 2.5 K/W. The FDD5N50NZ in its DPAK heats fastest. The transient impedance of its small die reaches 0.85 K/W within 1 ms (Fig. 11, p. 4), and its junction reaches 150 °C after 1.35 ms (Table 20).

*Table 20. Junction temperature after a 75 W short that follows full power into 300 pF (Eq. (55); `scripts/short_circuit_numbers.py`). The thermal responses are read off each data sheet's single-pulse curve (MJE15034 Fig. 3, p. 2; FDD5N50NZ and FQP3P50 Fig. 11, p. 4).*

| Device | $R_{\theta JC}$ | Full power $P_0$ | Junction before the short, case at 60 °C | Time to 150 °C, case at 60 °C / 40 °C | Rise after 0.3 ms / 1 ms |
|---|---|---|---|---|---|
| MJE15034 | 2.5 K/W | 14.4 W | 96 °C | 17 ms / 38 ms | 8 K / 14 K |
| FDD5N50NZ | 2.0 K/W | 18.3 W | 97 °C | 1.35 ms / 3.4 ms | 23 K / 48 K |
| FQP3P50 | 1.47 K/W | 17.0 W | 85 °C | 0.22 s / about 9 s | 5 K / 11 K |

**How fast the shutdown must act: second breakdown.** The MJE15034's data sheet gives only a DC line and a 100 ms line (Fig. 2, p. 2), both for a case at 25 °C. The short's operating points lie at 0.59–1.03 times the 100 ms line (Table 19), so the data sheet itself says only that the part survives such a short for about 100 ms with a cold case. A shorter pulse is the beginning of a 100 ms pulse, so whatever survives 100 ms survives any shorter pulse at the same current and voltage. The data sheet does not say how much more current a shorter pulse allows, or how much a warm case takes away, so both are read off sister parts here (Table 21). The data sheet of onsemi's MJE5731 derates the second-breakdown current linearly to half between 25 °C and 150 °C (Fig. 4, p. 3), which is a factor of 0.86 at a 60 °C case. On that basis, the short's operating points reach up to 1.19 times the derated 100 ms line.

Shorter pulses, on the other hand, allow more current, as the sister parts show. Their second-breakdown current rises by 1.5 times between 100 ms and 1 ms on Toshiba's 2SC4793, which scales least, and by 2.7 times between 250 ms and 10 ms on the MJE15034's sibling MJE15032 at 72 V. On the MJE5731 and the TIP50 at 150–160 V, it reaches about 5 times the DC value at 1 ms. At 0.1 ms the onsemi and Fairchild parts show no second-breakdown limit below their current ratings up to 165–200 V. A shutdown within about 1 ms therefore keeps the MJE15034 inside even the weakest of these scalings, with the warm case included. The MOSFETs have no second breakdown, and their published 1 ms lines (Fig. 9, p. 4 of each) allow several amperes at 60–80 V.

*Table 21. Second-breakdown lines of the MJE15034 and of sister parts that publish shorter pulses, read off their plots (case at 25 °C; `scripts/short_circuit_numbers.py`). The factor in brackets is the ratio of the current to that of the part's longest line given.*

| Part (data sheet) | Voltage | Lines |
|---|---|---|
| MJE15034, onsemi (Fig. 2, p. 2) | 72 V | DC 0.44 A; 100 ms 1.11 A (2.5) |
| MJE15034, onsemi (Fig. 2, p. 2) | 162 V | DC 0.071 A; 100 ms 0.126 A (1.8) |
| MJE15032, onsemi (Fig. 2, p. 3) | 72 V | 250 ms 0.34 A; 50 ms 0.53 A (1.6); 10 ms 0.93 A (2.7); 100 µs 16 A, its current rating (47) |
| MJE5731, onsemi (Fig. 5, p. 3) | 150 V | DC 0.058 A; 1 ms 0.29 A (5.0); 500 µs 0.55 A (9.5); 100 µs 3 A, its bonding-wire limit (52) |
| TIP50, Fairchild (Fig. 3, p. 3) | 160 V | DC 0.12 A; 1 ms 0.56 A (4.8); 500 µs 1.3 A (11); 100 µs 2 A, its pulsed current rating (17) |
| 2SC4793, Toshiba (p. 3) | 160 V | DC 0.046 A; 100 ms 0.065 A (1.4); 10 ms 0.085 A (1.8); 1 ms 0.10 A (2.2) |

**The response time.** Taken together, the two limits require the shutdown, detection included, to act within about 1 ms with the bipolar pair or the FQP3P50. After 1 ms the MJE15034's junction has risen by 14 K, against the 54 K that would take it to 150 °C, and the pulse is two decades shorter than the shortest second-breakdown line published for the part. The FDD5N50NZ needs 0.2–0.3 ms, during which its junction rises by up to 23 K. Figure 28 shows both limits.

A first-order average of the dissipation estimate, with time constant $\tau$, meets these times and trips on the worst faults first, because a fault of power $P$ crosses the threshold after

$$
t_{trip} = \tau \ln\frac{P}{P - P_{th}} .
\tag{56}
$$

With $\tau$ = 0.3 ms and $P_{th}$ = 20 W, the 75 W short trips the shutdown after 0.3 ms × ln(75/55) = 0.09 ms, a full-scale sine into the short (33 W) after 0.28 ms, and a 23 W fault after 0.61 ms, by which time the MJE15034's junction has risen by less than 14 K. For the FDD5N50NZ, $\tau$ = 0.2 ms and $P_{th}$ = 25 W trip the shutdown on the 75 W short after 0.08 ms and on a 33 W fault after 0.28 ms. Per event, $R_S$ absorbs at most 68 W × 1 ms = 68 mJ.

**Large capacitive loads.** A full-scale step into a capacitor much larger than 300 pF stresses the output transistor more than a short does, because the load holds the output near the opposite rail while the limiter drives its full current. In a step from $-V_p$ to $+V_p$, the load charges at $I_{lim}/C_L$ until outi reaches $+V_p$. The current limit therefore lasts for a time $t_{lim}$, and the transistor starts at a collector-emitter voltage $V_{CE,0}$:

$$
t_{lim} = \frac{C_L\,(2V_p - I_{lim} R_S)}{I_{lim}} , \qquad V_{CE,0} = V_{rail} + V_p - I_{lim}\,(R_S + R_O) .
\tag{57}
$$

With $V_p$ = 100 V and $I_{lim}$ = 1.2 A, $V_{CE,0}$ = 120 V + 100 V − 1.2 A × 48 Ω = 162 V. The transistor's dissipation therefore starts at 195 W and falls to 23 W, with an average of 109 W. The limit lasts $t_{lim}$ = $C_L$ × (200 V − 56 V) / 1.2 A, or 120 µs per microfarad. For 100 nF, 1 µF and 10 µF that is 12 µs, 120 µs and 1.2 ms, and the junction warms by only about 3 K, 9 K and 27 K (109 W × $Z_{\theta JC}$).

Here second breakdown, not heat, sets the limit. At 162 V the MJE15034's lines allow 0.071 A (DC) and 0.126 A (100 ms), 10–17 times less than 1.2 A. Scaled by the sister parts' factors of Table 21, the MJE15034's 0.071 A at 162 V becomes about 5 × 0.071 A ≈ 0.35 A for 1 ms, still well below 1.2 A. At 0.1 ms, however, those parts show no second-breakdown limit below their current ratings. A pulse of 0.1 ms is therefore probably safe at this current, and one of 1 ms is not. It follows that full-scale steps into 100 nF are very probably safe, those into 1 µF uncertain, and those into 10 µF probably destructive at the first step. The specified load stays well clear of this limit: the 2200 V/µs step into 300 pF needs 0.66 A at 188 V for less than 0.1 µs (Figure 28).

A timed shutdown cannot protect against large capacitors: at 1 ms it acts after the damage is done, and at 0.1 ms it would stop legitimate slewing into a 1 µF actuator. The remaining options are these:

- A current limit could fall with $V_{CE}$ but act only after a few microseconds, so that the short high-voltage pulses of the specified load, which made foldback unsuitable in Section 5.4, pass unchanged.
- The MOSFET pair has no second breakdown, and the FQP3P50's 1 ms line allows about 830 W (Fig. 9, p. 4).
- A series resistor of about 200 Ω avoids the problem, at the cost in bandwidth described above.
- The specification can state a maximum load capacitance for full-scale steps (Section 7).

![Figure 28](figures/fig18_short_circuit.png)

*Figure 28. (a) The MJE15034's DC and 100 ms safe-operating lines (data sheet, Fig. 2, case at 25 °C), with the operating points of a short behind 47 Ω as the DC command rises (Eq. (53); the dots mark the limits of 0.9 A and 1.2 A), the path of a full-scale step into a large capacitor at the 1.2 A limit (Eq. (57); the arrow follows the step), and the specified 300 pF load's own stresses at the peak of the 2 MHz sine (Section 5.5) and at the start of the 2200 V/µs step. (b) The junction temperature of each output device after a 75 W short that follows full power into 300 pF, with the case at 60 °C (Eq. (55), Table 20). The band marks the proposed response time, 0.3 ms with the FDD5N50NZ and 1 ms with the others.*

**A delayed fold-back limit.** The first option in the list above can be built from passive parts around one small transistor per side, like the limiter of Section 3.1, and it answers the objection of Section 5.4 that a fold-back cuts the current where a capacitive load needs it. A second limiter transistor, QF1 for the NPN half, takes current from the node like QL1 when the voltage at its base exceeds its base-emitter voltage, $V_{BE}$ ≈ 0.65 V. A resistor network sets that voltage from the output transistor's current, sensed across a resistor $R_F$, and from its collector-emitter voltage, through a resistor from the rail, and a capacitor low-passes both. With $R_a$ from the sense resistor to QF1's base, $R_b$ from the base to outi, $R_c$ from the base to the rail and $C_f$ from the base to outi, the base sits at $V_B = (\bar i R_F/R_a + \bar V_{CE}/R_c)/G$ above outi, where $G = 1/R_a + 1/R_b + 1/R_c$ and the bars denote averages over the network's time constant $\tau_f = C_f/G$. QF1 therefore holds the averaged current under the fold line $\bar I_f = (V_{BE} - k_V \bar V_{CE})/k_I$, with $k_I = R_F/(R_a G)$ and $k_V = 1/(R_c G)$, while QL1 keeps capping the instantaneous current at 0.9–1.2 A (`scripts/foldback_numbers.py`). Figure 29 shows the network on both halves of design A's output stage with the values simulated below, including the three parts that the simulations add: a resistor $R_Z$ against the fold's own ringing, a diode in each fold transistor's collector, and a capacitor across each current limiter's base resistor.

![Figure 29](figures/schematic_foldback.png)

*Figure 29. The delayed fold-back limit on design A's output stage, as simulated in its full form (`scripts/make_schematics.py`; netlist `netlists/designA_vfa_foldback.cir`). Each half gains a sense resistor RF in series with its emitter resistor RO, a fold transistor QF whose collector takes current from the node that drives its half (bp or bn) through a diode QD, and QF's base network: RFA from the output transistor's emitter, RFC from the rail, RFB to outi, and CF with RZ in series to outi. The diodes are drawn as simulated, as diode-connected 2N3904, because the model library holds no small-signal diode; any small-signal diode serves in a build. The current limiters QL1 and QL2 sense RO alone, from the node between RO and RF, and CLD1 and CLD2 across their base resistors RL1 and RL2 steady the limiters' own loop. The rest of the stage is as in Figure 2, with RB1 = 3016 Ω, re-trimmed for 50 mA of idle current.*

*Why the delay.* The specified load's high-voltage current pulses are short: the 2 MHz sine into 300 pF passes 0.30 A at 164 V for about 100 ns every 0.5 µs (Section 5.5), and the ±100 V step into 300 pF passes 0.66 A at 188 V for less than 0.1 µs. The faults last longer: a full-scale step into 100 nF holds the 1.2 A limit for 12 µs, one into 1 µF for 120 µs (Eq. (57)), and a short indefinitely. With $\tau_f$ = 10 µs, the 300 pF step raises the averaged current by only 0.66 A × 0.1 µs / 10 µs = 6.6 mA, and the 2 MHz ripple reaches QF1's base attenuated to 0.8 %. The fold therefore sees the specified drive only through its averages, where the objection of Section 5.4 does not arise.

*Where the fold line can lie.* Averaged, the specified drive sits at 120 V. Its averaged current is 120 mA for the class-B half-sines alone (Section 5.19) and 134 mA, or 148 mA when warm, with the idle current included, as the supervisor reads it at full power (16.1 W and 17.8 W at 120 V), that is 0.96 and 1.06 of the MJE15034's DC line there. A DC output held at a rail puts the idle current, 50 mA, at 220 V. The fold line must pass above both, which limits its slope $k_V/k_I$ to about 1 mA/V: a line through 0.16 A at 120 V, 8 % above the warm drive, and 0.06 A at 220 V, 20 % above the idle current, is $\bar I_f$ = 0.28 A − 1.00 mA/V × $\bar V_{CE}$ (Figure 30). A steeper line would fold the idle current at a rail hold; with an idle current of 30 mA the slope could rise to 1.24 mA/V.

*What the fold achieves.* A short settles where its load line, $V_{CE} = V_{rail} - I(R_S + R_O)$, crosses the fold line: at 168 mA and 112 V, or 18.8 W, behind 47 Ω, and at 162 mA and 118 V, or 19.1 W, behind 10 Ω, instead of 69–75 W and 99–128 W. That is the dissipation of full power and about half of the 100 ms line, so the junction no longer races to 150 °C in milliseconds, and a slow protection such as the heat-sink thermostat of Section 5.19 has seconds to act. A full-scale step into a large capacitor holds the 1.2 A limit for only about $\tau_f$, at 162 V behind 47 Ω and at 207 V behind 10 Ω, a tenth of the 0.1 ms at which the sister parts of Table 21 show no second-breakdown limit, and then continues along the fold line at 118 mA or 73 mA. A step into 1 µF then takes 1.2–1.3 ms instead of 0.12–0.16 ms and runs at no more than 1.8 times the DC line once the fold has acted. Steps into 1 µF and 10 µF, which this section judged uncertain and probably destructive, thus become slow but far less stressed.

*What it cannot do.* The averages that let the fold pass the specified drive also tie the fold to that drive, the limitation that Section 5.19 found for its rule for second breakdown. The folded short lies next to the drive in Figure 30, at 1.02–1.11 of the DC line with a 25 °C case and 1.19–1.30 with the 60 °C derating, so the fold makes a short survivable for seconds but not indefinitely with a warm case. The window between the warm drive and the fold line is 8 %. A threshold referenced to QF1's $V_{BE}$ falls by about 2 mV/K, and with the current term supplying 57 % of $V_{BE}$ at 120 V, about 13 K of warming of QF1 closes the window and folds the specified drive; QF1 must therefore sit away from the heat sink, or the network needs a temperature-compensated reference. The 1 Ω emitter resistor cannot serve as the sense either: the line needs $k_I = V_{BE}/\bar I_f(0)$ = 0.65 V / 0.28 A = 2.3 V/A, and a sense resistor gives at most its own value in volts per ampere. The network therefore needs a sense resistor of about 2.3 Ω or more, for example in series with $R_O$, which raises the stage's emitter resistance and would have to be checked against the bias and thermal design of Section 3.1, or a reference that lowers the threshold below $V_{BE}$. Finally, QF1 closes a second, slow loop through the node, whose stability needs the same check as the limiter's own loop (Section 7, item 13), and in an overload the fold distorts the output instead of switching it off.

![Figure 30](figures/fig41_foldback.png)

*Figure 30. The NPN output transistor's averaged operating points against the MJE15034's DC and 100 ms lines (data sheet, Fig. 2, case at 25 °C), with the fold line of a delayed fold-back limit, $\bar I_f$ = 0.28 A − 1.00 mA/V × $\bar V_{CE}$ (`scripts/foldback_numbers.py`). The dash-dotted lines are the load lines of a short behind 47 Ω and behind 10 Ω (Eq. (53)); the open circles mark the short at the 0.9 A and 1.2 A limits, and the filled circles where it settles under the fold line. The squares mark the start of a full-scale step into a large capacitor at the 1.2 A limit (Eq. (57)), and the arrows the fold pulling it down after about 10 µs. The diamonds are the specified 2 MHz drive into 300 pF, averaged (cold and warm), and the triangles the idle current of 50 mA and 30 mA at a rail hold.*

**The fold-back simulated.** The estimates above leave three questions that only a simulation can answer: what the network costs in specified operation, whether the fold acts on the faults as the averages predict, and whether the loop that QF closes while it limits is stable. The network was therefore added to design A's netlist and simulated next to design A (`scripts/foldback_sim.py`). Each half gains $R_F$ = 1.5 Ω in series with its 1 Ω emitter resistor, so that the sense resistance is $R_O + R_F$ = 2.5 Ω, and the network takes $R_a$ = 330 Ω (RFA), $R_b$ = 4.3 kΩ (RFB), $R_c$ = 130 kΩ (RFC) and $C_f$ = 33 nF (CF). QF1 and QF2 are a 2N3904 and a 2N3906, the types of QL1 and QL2. These values give $G$ = 1/330 Ω + 1/4.3 kΩ + 1/130 kΩ = 3.271 mS, $k_I$ = 2.5 Ω/(330 Ω × 3.271 mS) = 2.32 V/A, $k_V$ = 1/(130 kΩ × 3.271 mS) = 2.35 mV/V and $\tau_f$ = 33 nF/3.271 mS = 10.1 µs. For $V_{BE}$ = 0.65 V the fold line is then $\bar I_f$ = 0.65 V/(2.32 V/A) − [(2.35 mV/V)/(2.32 V/A)] $\bar V_{CE}$ = 0.281 A − 1.02 mA/V × $\bar V_{CE}$, close to the line of Figure 30.

Each part has one job. $R_F$ supplies the sense that the 1 Ω emitter resistor cannot: the line needs 2.3 V/A, and a resistor gives at most its own value in volts per ampere. $R_a$ and $R_b$ divide the sensed voltage down to $k_I$, $R_c$ adds the collector-emitter term from the rail, and $C_f$ averages both over $\tau_f$. QL1 and QL2 move to the node between $R_O$ and $R_F$, so that they still sense $R_O$ alone and the instantaneous limit stays where Section 3.1 put it. Because each side's emitter resistance rises from 1 Ω to 2.5 Ω, the bias spreader's voltage would drive less idle current, and RB1 is re-trimmed from 2742 Ω to 3016 Ω for 50 mA. A diagnostic case with the sense resistors but without the fold transistors and their networks separates what the larger emitter resistance does from what QF does. Each case runs in its own ngspice process (Appendix). Table 22 lists the results behind 47 Ω and behind the 10 Ω of Section 2.1, for the network as first simulated, without the three added parts, and for the full network of Figure 29, and Figure 31 shows the currents in the faults.

*Table 22. The delayed fold-back limit simulated on design A behind 47 Ω and behind 10 Ω (CC1 = CC2 = 5.6 pF), as first simulated and in its full form, with $R_Z$ = 10 Ω in series with each CF, a diode in each fold transistor's collector and 220 pF across each current limiter's base resistor (Figure 29; `scripts/foldback_sim.py`; design A with 10 Ω in specified operation from `scripts/low_rs_sim.py`, as in Table 3). The −3 dB frequencies are interpolated between sweep points. The shorts' figures are time averages over the last 20 µs of 300 µs, for design A behind 10 Ω with a 100 V command over 60–160 µs, before its bursts. "× DC" is the ratio of the averaged current to the MJE15034's DC line at the averaged collector-emitter voltage (data sheet, Fig. 2, case at 25 °C).*

| | Design A, 47 Ω | With the fold as first simulated, 47 Ω | With the full network, 47 Ω | Design A, 10 Ω | With the fold as first simulated, 10 Ω | With the full network, 10 Ω |
|---|---|---|---|---|---|---|
| Phase margin, 0 pF / 300 pF / 1 nF / 10 nF | 61.0° / 55.2° / 53.1° / 55.6° | 62.5° / 54.7° / 54.7° / 57.7° | 62.6° / 54.8° / 54.7° / 57.6° | 71.5° / 68.5° / 59.9° / 53.2° | 71.7° / 67.9° / 57.7° / 56.3° | 71.7° / 67.9° / 57.8° / 56.3° |
| −3 dB frequency, 0 pF / 300 pF | 12.66 / 10.57 MHz | 12.55 / 10.35 MHz | 12.55 / 10.36 MHz | 7.99 MHz / not run | 7.92 / 10.55 MHz | 7.92 / 10.55 MHz |
| ±100 V step into 300 pF: slew rate, rise / fall | 2195 / 2255 V/µs | 2164 / 1997 V/µs | 2148 / 2247 V/µs | 1709 / 1928 V/µs | 1706 / 1811 V/µs | 1694 / 1830 V/µs |
| The same: overshoot, rise / fall | 0.2 % / 0.0 % | 0.6 % / 4.2 % | 0.5 % / 0.8 % | 0.0 % / 0.0 % | 0.0 % / 0.0 % | 0.0 % / 0.0 % |
| Full power at 2 MHz into 300 pF: amplitude, THD | 98.3 V, 0.48 % | 98.6 V, 0.66 % | 98.6 V, 0.68 % | 94.9 V, 1.90 % | 95.2 V, 2.06 % | 95.1 V, 2.07 % |
| The same: dissipation of the NPN / PNP output transistor | 14.4 / 12.8 W | 13.1 / 12.3 W | 13.1 / 12.3 W | 15.1 / 13.8 W | 13.9 / 13.2 W | 13.9 / 13.2 W |
| Full power at 2 MHz into 1 nF (an overload): amplitude, THD, mean of the output | 66.7 V, 6.7 %, +3.2 V | not settled after 45 µs | 35.3 V, 20 %, +75.3 V | not run | not run | not run |
| Short, 10 V command: current, $V_{CE}$, dissipation, ratio to the DC line | 216 mA, 109.7 V, 23.7 W, 1.26 × DC | 172 mA, 111.5 V, 19.2 W, 1.04 × DC | 172 mA, 111.5 V, 19.2 W, 1.04 × DC | 675 mA, 112.6 V, 76.0 W, 4.17 × DC | 184 mA, 117.7 V, 21.6 W, 1.25 × DC | 184 mA, 117.7 V, 21.6 W, 1.25 × DC |
| Short, 50 V command | 720 mA, 85.4 V, 61.5 W, 2.39 × DC | 216 mA, 108.5 V, 23.4 W, 1.23 × DC | 216 mA, 108.5 V, 23.5 W, 1.23 × DC | 745 mA, 111.6 V, 83.1 W, 4.51 × DC | 210 mA, 117.2 V, 24.6 W, 1.42 × DC; first rings for 67 µs | 211 mA, 117.2 V, 24.7 W, 1.42 × DC |
| Short, 100 V command | 757 mA, 82.8 V, 62.6 W, 2.35 × DC | 231 mA, 107.2 V, 24.8 W, 1.28 × DC; first rings for 217 µs | 231 mA, 107.2 V, 24.8 W, 1.28 × DC | 765 mA, 111.3 V, 85.1 W, 4.60 × DC; bursts from 169 µs | 221 mA, 117.0 V, 25.5 W, 1.49 × DC; average of a ringing current | 222 mA, 116.9 V, 25.9 W, 1.49 × DC |
| Step into 1 µF: time above 0.5 A | 236 µs | 1.4 µs | 0.9 µs | 250 µs | 1.8 µs | 0.9 µs |
| The same: average over 2–40 µs after the step | 760 mA at 164 V, 11.0 × DC | 127 mA at 211 V, 3.2 × DC | 131 mA at 206 V, 3.2 × DC | 746 mA at 195 V, 15.8 × DC | 122 mA at 217 V, 3.3 × DC | 124 mA at 213 V, 3.2 × DC |
| The same: load at 99 V after | 0.38 ms | 0.92 ms | 0.91 ms | 0.27 ms | 0.87 ms | 0.85 ms |
| The same: energy in the NPN output transistor | 17.6 mJ | 18.4 mJ | 18.5 mJ | 22.3 mJ | 20.1 mJ | 19.7 mJ |
| Ringing | limiter at about 18 MHz for the first 13 µs of the 100 V short and of the step | 1.25 MHz in the 100 V short, 1.6 MHz through the step | limiter's onset ringing for 0.1 µs | limiter at 20–23 MHz for the first 9–13 µs of the 50 V and 100 V shorts and of the step, and in bursts in the 100 V short | 0.93 MHz in the 50 V short, 2.0 MHz throughout the 100 V short, 1.8 MHz through the step | limiter's onset ringing for 0.07 µs |

![Figure 31](figures/fig42_foldback_faults.png)

*Figure 31. The NPN output transistor's current after a fault, on a logarithmic time axis (`scripts/make_foldback_figures.py`, from `scripts/foldback_sim.py`): (a) a short behind 47 Ω with a 100 V command, (b) the same behind 10 Ω, (c) a full-scale step from −100 V to +100 V into 1 µF behind 47 Ω; each for design A without the fold, with the fold as first simulated, and with the full network of Figure 29. The bands span the minimum to the maximum in each time bin, so that ringing shows as a band, and the lines are each bin's time average.*

*Specified operation.* With QF off, the network costs little in specified operation. The loop's phase margin for loads of 0, 300 pF, 1 nF and 10 nF is 62.5°, 54.7°, 54.7° and 57.7°, against design A's 61.0°, 55.2°, 53.1° and 55.6°. The −3 dB frequency, interpolated between sweep points, falls from 12.66 MHz to 12.55 MHz without a load and from 10.57 MHz to 10.35 MHz with 300 pF, and the sense resistors alone give 12.55 MHz and 10.40 MHz, so the larger emitter resistance accounts for the change. At full power at 2 MHz into 300 pF, the amplitude is 98.6 V against 98.3 V, the output transistors dissipate 13.1 W and 12.3 W against 14.4 W and 12.8 W, and the distortion rises from 0.48 % to 0.66 %. The sense resistors alone already give 0.64 %, so it is the larger emitter resistance at the same idle current, not QF, that raises the distortion. Another idle current for 2.5 Ω has not been tried.

The ±100 V step into 300 pF keeps its rising edge, 2164 V/µs with 0.6 % overshoot against 2195 V/µs and 0.2 %, but its falling edge slows from 2255 V/µs to 1997 V/µs and overshoots by 4.2 %, where the sense resistors alone give 2255 V/µs and 0.6 %. The cause is QF1's base-collector junction. While the output sat at −100 V, the idle current and the collector-emitter term at 220 V charged CF1 to 0.60 V, and when the falling edge starts, 1.8 µs after the rising one, CF1 still holds QF1's base 0.55 V above outi, because it discharges with $\tau_f$. On the falling edge the PNP half drives 0.58 A and the node bp dips to 0.24 V below outi. QF1's base-collector junction is then forward-biased by about 0.8 V and passes up to 56 mA from CF1 into bp, which the VAS must sink (`scripts_archive/foldback_diagnosis.py`, which saves the transistors' collector currents). A diode in series with each fold transistor's collector, conducting only towards QF, blocks this current. Simulated as a diode-connected 2N3904, since the model library holds no small-signal diode, it restores the falling edge to 2246 V/µs with 0.8 % overshoot, and it leaves the distortion at 0.678 % and the faults' settled values as they were.

*Shorts.* Design A itself holds a short with a 50 V or 100 V command at 0.72–0.76 A, where its limiter takes the whole current that the VAS delivers, and not at the 0.9–1.2 A that it reaches dynamically at 2 MHz (Sections 3.1 and 5.4). The short therefore dissipates 61.5–62.6 W at 83–85 V, below the 69–75 W of Table 19 but still 2.35–2.39 times the DC line. With the fold, the short with a 10 V command settles at 172 mA and 111.5 V, or 19.2 W, 1.04 times the DC line, where the estimate above gave 168 mA, 112 V and 18.8 W. Larger commands settle higher: at 216 mA and 23.4 W with 50 V, and at 231 mA and 24.8 W with 100 V, or 1.23 and 1.28 times the DC line. Two effects lift the line as the overdrive deepens. Once the input stage is fully driven, QF1 must take nearly all of the current that the VAS delivers, 44 mA at its simulated base-emitter voltage of 0.753 V by the model's $I_S$ of 10 fA, against 1.3 mA at 0.661 V with the 10 V command. QF1's base current then also drops a voltage across the network. With both, the fold line reads $\bar I_f = (V_{BE} + I_B/G - k_V \bar V_{CE})/k_I$, where $I_B$ is QF1's base current. With the 10 V command, $I_B$ ≈ 1.3 mA/300 = 4 µA, so $I_B/G$ = 1 mV and $\bar I_f$ = (0.661 V + 0.001 V − 2.35 mV/V × 111.5 V)/(2.32 V/A) = 173 mA, against the simulated 172 mA. With the 100 V command, $I_B$ ≈ 44 mA/270 = 0.16 mA at the model's current gain there, so $I_B/G$ = 49 mV and $\bar I_f$ = (0.753 V + 0.049 V − 2.35 mV/V × 107.2 V)/(2.32 V/A) = 237 mA, against the simulated 231 mA. Behind 10 Ω, design A holds 675–765 mA and 76.0–85.1 W, 4.2–4.6 times the DC line, and the fold 184–221 mA and 21.6–25.5 W, 1.25–1.49 times.

*Steps into 1 µF.* In a full-scale step from −100 V to +100 V into 1 µF, design A holds about 0.76 A for 236 µs, at 11 and 6 times the DC line averaged over 2–40 µs and 40–100 µs while its transistor's voltage falls from 220 V to about 100 V, and the load reaches 99 V after 0.38 ms. With the fold, QF1 starts the step at 0.601 V, set by the idle current and by the collector-emitter term at 220 V, so it needs only 50–150 mV more. It crosses 0.65 V after 0.33 µs, and the current falls below 0.5 A after 1.4 µs instead of after the 10 µs that the estimate above assumed. The step then runs at 127 mA and 211 V averaged over 2–40 µs, 3.2 times the DC line, and at 139–226 mA as the voltage falls, and the load reaches 99 V after 0.92 ms instead of the estimated 1.2–1.3 ms. Behind 10 Ω the figures are 122 mA at 217 V, 3.3 times the DC line, and 0.87 ms. The averaged current lies above the estimate's 73–118 mA for the two reasons found in the shorts, so the step runs at up to 3.3 times the DC line rather than 1.8. That is within the sister parts' scaling to about five times the DC value at 1 ms (Table 21) but above the MJE15034's own 100 ms line, 1.8 times its DC line at 162 V. The energy in the transistor, 18.4–20.1 mJ against 17.6–22.3 mJ without the fold, is spread over three times as long. By the same timing, full-scale steps into more than a few nanofarads, which hold the limit for longer than about a microsecond, slow down in the same way. The specified step into 300 pF lasts less than 0.1 µs and passes, as its results above show.

*The fold rings.* In two kinds of fault the fold as first simulated does not settle (Figure 31). In a short with a 100 V command, the current behind 47 Ω swings between 0.11 A and 0.28 A at 1.25 MHz for 217 µs before it settles at 231 mA, and outi swings between −0.5 V and 19 V meanwhile. Behind 10 Ω the current swings between −0.03 A and 0.38 A at 2.0 MHz for the whole 300 µs run, and with a 50 V command it rings at 0.93 MHz until 67 µs. In the step into 1 µF the current rings between about 0 A and 0.3–0.4 A at 1.6–1.8 MHz for at least 0.6 ms of the fold phase, behind either resistor. The averaged dissipation stays near the settled values, but in every cycle the peaks reach 0.3–0.4 A at 200–230 V, 7–10 times the DC line, for a few tenths of a microsecond.

*Why it rings.* While QF limits, the main loop is saturated, the VAS delivers its full current into bp and QF takes it, so the output current follows QF's base, which the network sets from the low-passed current. QF thus closes a loop of its own. Its gain $T$ was measured at QF1's base by Middlebrook's double injection (Eq. (37)), in the operating point of each fault (`scripts/foldback_loop.py`). QF1's base-emitter port and the network's shunt elements return to outi, which moves with the loop, so the injected current returns to outi and the voltages are taken from outi. Referred to ground, the injection reads the swing of outi instead and gives $|T|$ near 1 at all frequencies. Table 23 and Figure 32 give the results. With a 10 V command, where the main loop still acts, the fold loop has 11 dB of gain at 100 Hz and 106° of phase margin behind 47 Ω. As the overdrive deepens, its gain rises to 34 dB with 50 V and 55 dB with 100 V, and its margin falls to 65° and 45°. With the load held at −90 V by a source and a 100 V command, which is the state of the step while the fold holds it, the margin is negative: −14° behind 47 Ω and −13° behind 10 Ω, with the phase passing −180° at 0.31–0.41 MHz, below the crossover at 0.49–0.58 MHz. That is why the step rings throughout. The 100 V short, whose operating point has 45–47° of margin, rings in a large-signal limit cycle instead, in which the current swings to zero in every cycle.

*Table 23. The loop that the fold transistor closes while it limits, measured at QF1's base by double injection (Eq. (37)) in the operating point of each fault (`scripts/foldback_loop.py`): phase margin and crossover frequency against the resistor $R_Z$ in series with each CF, behind 47 Ω and 10 Ω. "Held at −90 V" is the load held there by a source with a 100 V command, the state of a full-scale step into a large capacitor while the fold holds it. A negative margin means that the loop is unstable in that state. Figure 32 also shows shorts with a 50 V command.*

| $R_Z$ | Short, 10 V, 47 Ω | Short, 100 V, 47 Ω | Held at −90 V, 47 Ω | Short, 10 V, 10 Ω | Short, 100 V, 10 Ω | Held at −90 V, 10 Ω |
|---|---|---|---|---|---|---|
| none | 106° at 0.06 MHz | 45° at 0.74 MHz | −14° at 0.49 MHz | 70° at 1.06 MHz | 46° at 0.80 MHz | −13° at 0.58 MHz |
| 1 Ω | 106° at 0.06 MHz | 54° at 0.75 MHz | −8° at 0.49 MHz | 82° at 1.08 MHz | 56° at 0.80 MHz | −6° at 0.58 MHz |
| 2.2 Ω | 107° at 0.06 MHz | 65° at 0.77 MHz | −2° at 0.49 MHz | 95° at 1.18 MHz | 68° at 0.83 MHz | 2° at 0.59 MHz |
| 4.7 Ω | 109° at 0.06 MHz | 85° at 0.88 MHz | 11° at 0.51 MHz | 107° at 2.34 MHz | 89° at 0.98 MHz | 17° at 0.61 MHz |
| 10 Ω | 112° at 0.05 MHz | 113° at 1.73 MHz | 32° at 0.59 MHz | 76° at 5.15 MHz | 118° at 2.12 MHz | 37° at 0.73 MHz |
| 22 Ω | 119° at 0.05 MHz | 77° at 7.65 MHz | 49° at 0.84 MHz | 58° at 8.21 MHz | 75° at 10.32 MHz | 50° at 1.08 MHz |

![Figure 32](figures/fig43_foldback_loop.png)

*Figure 32. The loop that the fold transistor closes while it limits (`scripts/make_foldback_figures.py`, from `scripts/foldback_loop.py`): (a) its phase margin and (b) its crossover frequency against the resistor $R_Z$ in series with each CF, for shorts with commands of 10, 50 and 100 V and for the load held at −90 V with a 100 V command, behind 47 Ω (solid) and 10 Ω (dashed). Table 23 lists the values.*

*A zero in the network stops the ringing.* A resistor $R_Z$ in series with each CF changes the network's transfer from the sensed voltage to QF's base into $H(s) = (R_{th}/R_a)\,(1 + s R_Z C_f)/[1 + s\,(R_{th} + R_Z)\,C_f]$, where $R_{th} = 1/G$ = 306 Ω is the network's Thevenin resistance. Without $R_Z$, the capacitor's impedance keeps falling with frequency, so far above its corner the network attenuates at 20 dB per decade and adds almost 90° of lag at the fold loop's crossover. With $R_Z$, the capacitor's branch cannot fall below $R_Z$. Above the zero at $f_z = 1/(2\pi R_Z C_f)$ the attenuation stops at $\alpha = R_Z/(R_{th} + R_Z)$ of the DC gain and the network's lag returns towards zero, which is phase lead where the loop crosses over. With 4.7 Ω ($f_z$ = 1.03 MHz, α = 1.5 %), the margin of the 100 V short rises to 85–89° and that of the held load to 11–17°. With 10 Ω ($f_z$ = 482 kHz, α = 3.2 %) they rise to 113–118° and 32–37°, and with 22 Ω to 75–77° and 49–50°, where the larger α raises the loop's gain above $f_z$ and the 100 V shorts cross over at 7.7–10.3 MHz, against 0.7–0.8 MHz without $R_Z$ and 1.7–2.1 MHz with 10 Ω.

In the transient runs, 4.7 Ω and 10 Ω both remove the fold's ringing. All shorts settle within 7 µs, and the step into 1 µF runs smoothly at 0.12–0.23 A over 2–600 µs, behind either resistor (Figure 31). The settled currents and the step's averages stay those of the fold without $R_Z$ (Table 22). Specified operation does not change measurably: the margins and bandwidths are the same, the distortion at 2 MHz into 300 pF is 0.667 % with 4.7 Ω and 0.676 % with 10 Ω against 0.662 %, and the falling edge into 300 pF overshoots by 4.3 % and 4.5 %. The price is the fraction of the instantaneous current that now reaches QF's base. At 2 MHz the network passes $\sqrt{1 + (f/f_z)^2}/\sqrt{1 + (f/f_p)^2}$ of its DC gain, where $f_p = 1/[2\pi(R_{th} + R_Z)C_f]$ is 15.5 kHz with 4.7 Ω and 15.3 kHz with 10 Ω. That is 1.7 % with 4.7 Ω and 3.3 % with 10 Ω, against 0.8 % without $R_Z$. The 0.66 A pulse of the specified step adds $\alpha k_I$ × 0.66 A = 23 mV with 4.7 Ω or 48 mV with 10 Ω to QF1's base for its 0.1 µs, which leaves QF1, starting from 0.601 V, at no more than about 0.66 V. Figure 29 and the netlist carry 10 Ω, the larger of the two values run in full, for its margin in the held state. With 22 Ω, 6.7 % of the instantaneous current would reach QF's base, and its cost in specified operation has not been simulated. In the full network, with the diodes and the limiters' capacitors as well, the fold loop keeps 70–112° of margin in the shorts and 54–61° in the held state.

*The limiter's own ringing.* What the runs with $R_Z$ still show in their first few tenths of a microsecond is the current limiter, not the fold (Figure 31). As QL1 takes over at the onset of a fault, it rings at 17–26 MHz with a swing that halves in every cycle, for 0.12–0.22 µs. That damping comes from QF1's base-collector junction, the same junction that spoils the falling edge into 300 pF: CF1 holds QF1's base, and the junction clamps the node bp whenever it dips below outi. With the collector diodes the clamp is gone, and the limiter keeps swinging, between 0.43 A and 0.99 A at 17.5 MHz behind 47 Ω and between 0.21 A and 1.16 A at 21 MHz behind 10 Ω, until the fold takes over after about 2 µs. Design A, which has no such clamp, swings between 0.50 A and 0.95 A at about 18 MHz for the first 13 µs of a short with a 100 V command and for the first 12 µs of the step into 1 µF. Behind 10 Ω it swings between 0.21 A and 1.04 A at about 20 MHz for the first 13 µs of a short with a 50 V command, and in the short with a 100 V command it holds 0.765 A after its first 9 µs and breaks into bursts at about 23 MHz from 169 µs to 183 µs and again from 291 µs. This answers the question of Section 7's item 13.

Measured like the fold loop, at QL1's base with its emitter node as the reference, the limiter's own loop has 21–60 dB of gain at low frequency and crosses over at 18–26 MHz, with 3° and −1° of phase margin behind 47 Ω for commands of 50 V and 100 V, and −10° and −13° behind 10 Ω (Table 24). The sense resistors change little. The loop's gain is flat to about 2 MHz and then falls through two poles near 2–5 MHz. One of them is QL1's input capacitance with its base resistor. At about 40 mA the diffusion capacitance is $C_\pi = g_m\tau_F$ = 1.55 S × 0.35 ns = 0.54 nF, and $r_\pi \parallel R_L$ = 176 Ω ∥ 100 Ω = 64 Ω, which puts a pole at 1/(2π × 64 Ω × 0.54 nF) = 4.6 MHz. A capacitor $C_L$ across $R_L$ cancels it, because the divider of $R_L$ and $r_\pi$ becomes independent of frequency when $R_L C_L = r_\pi C_\pi = \beta\tau_F$, which takes about 1 nF. The margins peak lower, near 220 pF, at 38–43° behind 47 Ω, 32–37° behind 10 Ω and 40–44° with the sense resistors. With 470 pF and 1 nF they reach only 26–42°, because the fuller cancellation lifts the crossover into the output stage's own lag. A Miller capacitor from each limiter transistor's collector to its base helps less: 22 pF gives 23–41° for design A and only 10–23° with the sense resistors.

*Table 24. The loop that the current limiter QL1 closes while it limits, measured at its base by double injection (Eq. (37)) with its emitter node as the reference, in shorts with commands of 50 V and 100 V (`scripts/foldback_loop.py`): the phase margin of design A and, after the slash, of design A with the fold's sense resistors, against the compensation, a Miller capacitor from each limiter transistor's collector to its base or a capacitor across its base resistor $R_L$. The crossover lies at 14–47 MHz. A negative margin means that the loop is unstable in that state.*

| Compensation | 47 Ω, 50 V | 47 Ω, 100 V | 10 Ω, 50 V | 10 Ω, 100 V |
|---|---|---|---|---|
| none | 3° / 5° | −1° / −6° | −10° / −11° | −13° / −14° |
| Miller capacitor, 4.7 pF | 7° / 8° | 7° / −2° | 0° / −6° | −4° / −9° |
| Miller capacitor, 10 pF | 12° / 13° | 16° / 3° | 11° / 0° | 7° / −4° |
| Miller capacitor, 22 pF | 23° / 23° | 39° / 14° | 41° / 13° | 35° / 10° |
| 220 pF across $R_L$ | 43° / 43° | 38° / 43° | 37° / 44° | 32° / 40° |
| 470 pF across $R_L$ | 42° / 42° | 40° / 42° | 39° / 40° | 31° / 33° |
| 1 nF across $R_L$ | 39° / 39° | 41° / 38° | 37° / 34° | 27° / 26° |

In the transient runs, the 220 pF capacitors remove the limiter's ringing. In design A, the onset ringing of the shorts and of the step into 1 µF dies within 0.07–0.09 µs, the peaks fall from 1.00–1.03 A to 0.89–0.90 A, and behind 10 Ω the bursts disappear. In the full network the onset ringing dies within 0.06–0.10 µs. Specified operation does not change: design A's loop margins, bandwidths, ±100 V steps and 2 MHz distortion are the same to the reading. In the 2 MHz overload into 1 nF the limiter now holds 0.80 A peak instead of 0.89 A, which gives 69.5 V at 6.5 % distortion instead of 66.7 V at 6.7 %. Figure 29 includes CLD1 and CLD2, but design A's own drawing (Figure 2) and netlist do not carry them yet.

*An overload that the full network turns into an offset.* The full network also changes an overload outside the specification. At full power at 2 MHz into 1 nF, design A limits at 0.89 A peak and gives 66.7 V around a mean of +3.2 V (Section 5.4). The full network's output instead settles at a mean of +75.3 V and swings only between 33.3 V and 108.3 V, with 20 % distortion. The PNP output transistor then dissipates 22.9 W at about 195 V, 2.5 times its DC line there, while the NPN dissipates 5.3 W. The fold line itself makes such an offset grow: an offset raises one transistor's collector-emitter voltage, the fold line lowers that transistor's averaged current, and the overloaded main loop, whose input stage is saturated, cannot pull the mean back. The network as first simulated, and the one with $R_Z$ alone, had not settled 45 µs into the same run, because the NPN's dissipation still changed from 80 W to 43 W and from 22 W to 1 W across the stored periods, so their final state is not known. A fold that sets both halves from one averaged signal, a flatter fold line, or the supervisor of Section 5.19 behind the fold could answer this; none of them has been simulated.

On balance, the delayed fold-back in its full form works as an analog backstop beside the supervisor, but not as a complete protection. With $R_Z$ = 10 Ω, a diode in each fold transistor's collector and 220 pF across each limiter's base resistor, it holds a short behind 47 Ω at 19–25 W and one behind 10 Ω at 22–26 W, where design A reaches 62.6 W and 85.1 W, and it pulls a full-scale step into 1 µF down to 0.12–0.23 A within about a microsecond. It does so without ringing and without a measurable cost in specified operation, apart from the rise in distortion at 2 MHz into 300 pF from 0.48 % to 0.68 % that comes with its sense resistors. In a sustained overload at 2 MHz, however, it turns the output into a large offset with one transistor at 2.5 times its DC line, so it needs a symmetric fold or the supervisor behind it, and its threshold must stay within its 8 % window over temperature. It does not replace the supervisor or the thermostat, because it cannot hold a short below the DC line with a warm case. The 220 pF capacitors across the limiters' base resistors are worth having in design A whether or not the fold is built.

### 5.14 Inductance of the leads and traces

Every simulation in this note treats the wiring as ideal. Only the MOSFET models of Section 6.2 carry package inductances, and the bipolar cards carry none. A built amplifier adds a few nanohenries in every lead and trace, and at the hundreds of megahertz where the followers still have gain, a few nanohenries amount to tens of ohms. This section estimates by hand where that inductance matters, through four mechanisms: the main loop's phase, a local oscillation of the followers, the current limiter's response to an edge, and distortion coupled through shared returns and mutual inductance. The estimates are closed-form expressions evaluated with the operating point of Section 3.5 and, for the limiter and the distortion, with the currents of the saved step and sine runs. No circuit was simulated for this section (`scripts/lead_inductance_numbers.py`). Section 7 (item 12) describes what a simulation with the inductances of a real layout, and a bench test, would add.

**How large the inductances are.** Table 25 lists the inductances that the estimates below draw on. For a TO-220 package, Vishay's IRF830 data sheet gives 4.5 nH at the drain and 7.5 nH at the source, each measured between a point on the lead 6 mm from the package and the centre of the die contact (document 91063, p. 2). The MJE15034 and MJE15035 come in the same package, with the emitter and base on the outer leads, like a MOSFET's source and gate, and the collector on the tab and middle lead, like its drain. onsemi's MOSFET models carry only 0.97–1.18 nH at the gate and source, a sixth to an eighth of the data sheet's 7.5 nH, and 0.50–1.44 nH at the drain.

For a trace whose return current flows in a plane beneath it, the image method gives the inductance per unit length,

$$
L' = \frac{\mu_0}{2\pi}\,\operatorname{arccosh}\frac{h}{a} ,
\tag{58}
$$

where $h$ is the height of the conductor's axis above the plane, $a$ is its radius and $\mu_0$ = 0.4π µH/m. A flat trace of width $w$ acts like a round conductor of radius $w/4$. On a 1.6 mm two-layer board, whose bottom layer is a ground pour 1.53 mm below the top layer, Eq. (58) gives 0.64, 0.50 and 0.36 nH/mm for traces 0.5, 1 and 2 mm wide. On a four-layer board with a plane 0.2 mm below the top layer, a 0.35 mm trace has 0.29 nH/mm. A straight conductor of length $l$ with no return nearby has the partial self-inductance

$$
L = \frac{\mu_0 l}{2\pi}\left(\ln\frac{2l}{a} - 1\right) ,
\tag{59}
$$

which for 10–20 mm of a conductor 0.25 mm in radius comes to 0.68–0.82 nH/mm. The same expression gives about 3.2 nH for 6 mm of a TO-126 lead, taken as a conductor 0.3 mm in radius, and about 1.2 nH for a bond wire 1.5 mm long, so a TO-126 driver's lead holds about 4.5 nH, and 10–50 mm of 1 mm trace over the pour raises its connection to 10–30 nH. A 1 W leaded resistor mounted flat over the pour, with a 9 mm body and two 4 mm leads, comes to about 6 nH by Eq. (58), or about 10 nH without the pour by Eq. (59). A 2512 chip resistor over the pour comes to about 1.7 nH.

*Table 25. Inductances of leads, traces and parts used in the estimates of this section (`scripts/lead_inductance_numbers.py`). Only the first three rows are published values; the others follow from Eqs. (58) and (59) with the dimensions given.*

| Connection | Inductance | Source |
|---|---|---|
| TO-220 outer lead (emitter or base; a MOSFET's source or gate), from 6 mm out to the die | 7.5 nH | Vishay IRF830 data sheet, p. 2 |
| TO-220 tab and middle lead (collector; a MOSFET's drain) | 4.5 nH | the same |
| onsemi's MOSFET models, per lead | 0.97–1.18 nH at the gate and source, 0.50–1.44 nH at the drain | the model files |
| TO-126 lead, 6 mm to the board, with a 1.5 mm bond wire | about 4.5 nH | Eq. (59) |
| Trace 0.5, 1 or 2 mm wide over the ground pour of a 1.6 mm two-layer board | 0.64, 0.50 or 0.36 nH/mm | Eq. (58), $h$ = 1.53 mm |
| Trace 0.35 mm wide, 0.2 mm above a plane (four-layer board) | 0.29 nH/mm | Eq. (58) |
| Conductor 10–20 mm long and 0.25 mm in radius, with no return nearby | 0.68–0.82 nH/mm | Eq. (59) |
| 1 W leaded resistor mounted flat (9 mm body, two 4 mm leads) | about 6 nH over the pour, about 10 nH without it | Eqs. (58) and (59) |
| 2512 chip resistor over the pour | about 1.7 nH | Eq. (58) |

**The main loop.** Inductance between an output transistor's die and outi, which includes the emitter lead, $R_O$'s own inductance and the trace, lies inside the loop, in series with the output network. With a large load, outi sees little more than $R_S$ at the crossover, so an inductance $L$ there adds a lag of at most

$$
\Delta\varphi \approx \arctan\frac{2\pi f_c L}{R_S + R_O} ,
\tag{60}
$$

which at the simulated crossover of 7.24 MHz (Table E) is 0.54° for 10 nH and 1.1° for 20 nH. In the feedback network, 10 nH is 0.46 Ω at the crossover, which is nothing beside $R_F$ = 3.9 kΩ, and in $R_G$'s return to ground it shifts the phase by 0.26° against $R_G$ = 100 Ω.

Inductance on the base side of the followers, between the node and the drivers or between the drivers and the output bases, resonates with the capacitance $C_{\mathrm{eq}}$ that the drivers' emitters drive (Eq. (35)). For 10–40 nH and 62.5–115.9 pF, the resonance lies at 74–201 MHz. That is a decade or more above the crossover, where design A's simulated loop gain (Eq. (37)) has fallen to −35 dB at 74 MHz and −66 dB at 201 MHz without load, and to −38 dB and −67 dB with 10 nF. The resonance's characteristic impedance $\sqrt{L/C_{\mathrm{eq}}}$ is only 9–25 Ω, against the tens of ohms of positive resistance described below, so the resonance is heavily damped and cannot bring the loop gain near unity. Inductance therefore threatens the amplifier mainly through local oscillations, which close outside the main loop.

**The followers' input impedance.** Section 3.5 showed that a follower whose emitter drives a capacitance presents a negative resistance at its base (Eq. (34)). The general form follows from the hybrid-π model above the current gain's corner frequency. A base current $i_b$ flows through the base resistance $r_b$ and the base-emitter capacitance $C_\pi$, and the emitter carries $(1 + \beta)\,i_b$, with $\beta = g_m/(\mathrm{j}\omega C_\pi) \approx \omega_T/(\mathrm{j}\omega)$ and $\omega_T = 2\pi f_T$. The drop across the emitter impedance $Z_E$ therefore adds $(1 + \beta)\,Z_E$ to the input impedance:

$$
Z_{\mathrm{in}} \approx r_b + \frac{1}{\mathrm{j}\omega C_\pi} + \left(1 + \frac{\omega_T}{\mathrm{j}\omega}\right) Z_E , \qquad \operatorname{Re} Z_{\mathrm{in}} \approx r_b + \operatorname{Re} Z_E + \frac{\omega_T}{\omega}\,\operatorname{Im} Z_E .
\tag{61}
$$

The factor $1/\mathrm{j}$ turns the emitter's reactance into a resistance at the base, and the sign of that reactance decides the outcome. A capacitance $C_E$ at the emitter, with $\operatorname{Im} Z_E = -1/(\omega C_E)$, gives the negative resistance $-\omega_T/(\omega^2 C_E)$ of Eq. (34). An inductance $L_E$ gives $+\omega_T L_E$, a positive resistance that does not depend on the frequency, so inductance in a follower's emitter damps it. A resistance $R$ in parallel with a capacitance $C$ gives

$$
\operatorname{Re} Z_{\mathrm{in}} \approx r_b + \frac{R\,(1 - \omega_T R C)}{1 + (\omega R C)^2} ,
\tag{62}
$$

which is negative at every frequency if $\omega_T R C > 1$ and at none otherwise.

**The output transistors.** With a load of 100 pF or more, the load's reactance at 100 MHz and above is at most a few ohms, so outi sees $R_S$ in parallel with the capacitance at outi itself. By Eq. (62), the output transistors' input resistance then turns negative only if more than $1/(\omega_{T,\mathrm{out}} R_S)$ = 56 pF sits at outi, the bound of Eq. (35), or 113 pF if their $f_T$ falls to the guaranteed 30 MHz. With 15 pF at outi, the pair's input resistance is +29 Ω at 100 MHz and +9 Ω at 400 MHz. With an open output, by contrast, outi sees only its own capacitance and, through $R_S$, that of the output connector, so the emitters' load is capacitive. With 10 pF in all, the pair's input resistance is −96 Ω at 100 MHz and −10 Ω at 300 MHz.

At each die, however, this negative resistance is shunted by the transistor's own collector-base capacitance, 28.8 pF in Q15 and 33.7 pF in Q16 at the operating point. That capacitance runs to the collector, which the decoupling holds at the rail. Seen at the die's base, with 5 pF at outi and 5 pF at the connector, an open output leaves only −2.6 Ω in Q15 and −2.0 Ω in Q16 at 100 MHz, and less than 0.5 Ω in magnitude above 200 MHz. The cards' base resistances of 0.41 Ω and 3.6 Ω, and the drivers' output resistance described below, outweigh it. With a load, the same impedance is +8 to +10 Ω at 100 MHz. The output transistors are therefore unlikely to oscillate on their own, as long as their collectors are held at the rails.

**The drivers.** The drivers' emitters drive $C_{\mathrm{eq}}$, so their input resistance is negative at every load. By Eq. (34) it is −39 Ω at 100 MHz, −9.8 Ω at 200 MHz and −2.4 Ω at 400 MHz for the pair without load, and about half as much with a large load, which raises $C_{\mathrm{eq}}$ to 118 pF. In the simulations the drivers' bases connect straight to the node, whose capacitance makes their source capacitive, and the negative resistance then causes only the phase lag of Eq. (36).

An inductance $L_b$ between the node and a driver's base changes this. It closes a series loop made of the node's capacitance $C_n'$, the inductance $L_b$, the resistance $R$ in the base circuit, and the driver itself, whose emitter drives a capacitance $C_E$ through an inductance $L_E$. Here $C_n'$ is the part of the node's capacitance on the far side of the base leads, namely CC1, CC2 and the VAS cascodes' collector-base capacitances, which come to 9.75 pF in all, or 4.87 pF for each driver's half of the node. With Eq. (61) and $Z_E = \mathrm{j}\omega L_E + 1/(\mathrm{j}\omega C_E)$, and with $C_\pi$ left out because it is about 30 times $C_E$, the loop's impedance is

$$
Z_{\mathrm{loop}} = R + \omega_T L_E - \frac{\omega_T}{\omega^2 C_E} + \mathrm{j}\left[\omega\,(L_b + L_E) - \frac{1}{\omega}\left(\frac{1}{C_n'} + \frac{1}{C_E}\right)\right] .
\tag{63}
$$

The reactance in Eq. (63) vanishes at $\omega_0^2 = (1/C_n' + 1/C_E)/(L_b + L_E)$. If the resistance is negative at that frequency, the loop oscillates at $f_0 = \omega_0/2\pi$, which happens once

$$
L_b > L_{b,\mathrm{crit}} = \frac{R}{\omega_T}\left(1 + \frac{C_E}{C_n'}\right) + \frac{C_E}{C_n'}\,L_E ,
\tag{64}
$$

where $R$ includes the driver's base resistance $r_b$ and any resistor $R_x$ in series with its base. For each half of the stage, $C_E$ is the output transistor's collector-base capacitance, 28.8 pF or 33.7 pF, plus its share of Eq. (35)'s reflected capacitance, 28 pF, with a large load. The ratio $C_E/C_n'$ is then 5.9–6.9 without load and 11.8–12.6 with a large load, and the first term of Eq. (64) grows by 7.0–8.3 nH per ohm of $R$ without load and by 13–14 nH per ohm with a large load.

The two drivers' cards differ greatly in $r_b$. The KSC3503's card has RB = 8.13 Ω, RBM = 0.034 Ω and IRB = 3 µA, so its base resistance falls with the base current, to 0.90 Ω at the operating point's 0.14 mA. The KSA1381's card has neither RBM nor IRB and keeps RB = 10.2 Ω at every current. With these values and no inductance in the emitter circuit, Eq. (64) puts the threshold for the KSC3503 at 6.4 nH (980 MHz) without load and 11.8 nH (690 MHz) with a large load, and for the KSA1381 at 85 nH (265 MHz) and 145 nH (197 MHz). Table 26 compares these values with a full evaluation of the same loop, in which each output transistor's input, Eq. (61) with the output network of the preceding paragraphs, is kept beside its collector-base capacitance. The two agree within 25 %. Figure 33a shows the full evaluation against a resistor in series with each driver's base.

*Table 26. The base inductance at which each half of the output stage meets the oscillation condition, with the frequency of the oscillation, from Eq. (64) and from the full loop (`scripts/lead_inductance_numbers.py`). "No load" has 5 pF at outi and 5 pF at the output connector behind $R_S$, and "large load" has 300 pF behind $R_S$ and 5 pF at outi. $R_x$ is a resistor in series with the driver's base, and $L_E$ is the inductance between the driver's emitter and the output transistor's die.*

| Half, load | Eq. (64), $R = r_b$ | Full loop, $R = r_b$ | Full loop, $L_E$ = 5 nH | Full loop, $R_x$ = 10 Ω | Full loop, $R_x$ = 47 Ω |
|---|---|---|---|---|---|
| NPN (KSC3503, MJE15034), no load | 6.4 nH, 977 MHz | 8.5 nH, 836 MHz | 42.8 nH, 353 MHz | 95.1 nH, 250 MHz | 406 nH, 121 MHz |
| NPN, large load | 11.8 nH, 692 MHz | 10.0 nH, 773 MHz | 60.6 nH, 303 MHz | 138 nH, 208 MHz | 662 nH, 96 MHz |
| PNP (KSA1381, MJE15035), no load | 84.7 nH, 265 MHz | 93.9 nH, 249 MHz | 132 nH, 207 MHz | 193 nH, 174 MHz | 554 nH, 103 MHz |
| PNP, large load | 145 nH, 197 MHz | 127 nH, 215 MHz | 185 nH, 176 MHz | 275 nH, 146 MHz | 856 nH, 83 MHz |

Three conclusions follow. First, the KSC3503's threshold lies at 0.7–1 GHz, four to six times its transition frequency of 156 MHz. There the model's single-pole current gain, its base resistance and the lack of excess phase in every card (PTF is 0 or absent) make the number a warning rather than a prediction. Second, inductance between a driver's emitter and the output transistor's die raises the threshold by $C_E/C_n'$, that is, by 6–13 times its own value. When both parts sit on the heat sink, the driver's emitter lead, the trace to the output transistor and that transistor's base lead together hold about 15–25 nH (Table 25), so they protect the driver, whereas the same inductance in the driver's base circuit endangers it. Third, a resistor in series with each driver's base raises the threshold by 7–14 nH per ohm, and 47 Ω puts it at 0.41–0.86 µH, which no layout approaches. That resistor costs almost nothing at the crossover. It lies in series with the driver's input impedance, which at 7.24 MHz is 8–10 kΩ per driver (Eq. (34), together with the driver's own collector-base capacitance), so 47 Ω changes the drive to the followers by 0.3–0.4 % and its phase by 0.15–0.25°. The drop that the drivers' base current of about 0.14 mA causes across it, about 7 mV, is taken up by the trim of $R_{B1}$ (Section 3.6).

The drivers' output resistance also damps the output transistors. A follower passes its source impedance to its emitter divided by $1 + \beta$. For a source that is a capacitance $C$, this gives $1/[C\,(\omega_T + \mathrm{j}\omega)]$, whose real part is

$$
R_d = \frac{\omega_T}{C\,(\omega_T^2 + \omega^2)} .
\tag{65}
$$

With the node's 13.4 pF, Eq. (65) gives the pair an output resistance of 54 Ω at 100 MHz, 29 Ω at 200 MHz and 16 Ω at 300 MHz, far more than the few ohms of negative resistance at the output transistors' bases. Inductance in a driver's base circuit removes this damping as well. For a source reactance $X_s$, the same division gives a real part of $-\omega\,\omega_T X_s/(\omega_T^2 + \omega^2)$, which turns negative once $X_s$ is positive, that is, above the frequency at which the base inductance resonates with the node's capacitance. The drivers' base circuits are therefore the place where inductance matters most.

![Figure 33](figures/fig19_lead_inductance.png)

*Figure 33. (a) The base inductance at which each half of the output stage meets the oscillation condition, against a resistor $R_x$ in series with each driver's base, from the full loop of Table 26 without inductance in the drivers' emitter circuits. Below a curve the loop is damped, and above it the loop oscillates. The band marks the 10–30 nH of a TO-126 lead with 10–50 mm of trace (Table 25). (b) The limiter's sense voltage $R_O\,i$ on design A's rising edge into 300 pF, from the saved step run of Table 15, and with 10 nH and 20 nH of sense-loop inductance added by Eq. (66). The dotted line marks the peak without inductance, at which the limiter draws 1.0 mA.*

**The MOSFET output stage.** Section 6.2 found a resonance of the source followers near 0.83 GHz with the models' lead inductances, which only a bench test can judge. If that resonance is set by the gate and source inductances, which total 2.1 nH in each model, then two TO-220 outer leads of 7.5 nH each raise this total about sevenfold, and the resonance falls by about $\sqrt{7}$, to about 0.31 GHz. Another 10 nH of trace lowers it to about 0.24 GHz. At those frequencies the drivers still have gain, so the bench test that Section 6.2 calls for becomes more important, not less.

**What the estimates leave out.** Three simplifications limit these numbers. First, the cards' base resistances are model fits that no data sheet confirms (Section 5.12), and a real KSC3503 may well have several ohms more than its card's 0.90 Ω at the operating point. Second, none of the cards models excess phase. An excess phase $\varphi_{ex}$ in the current gain reduces the negative resistance that a capacitive load produces by the factor $\cos\varphi_{ex}$, but it adds $-(\omega_T R/\omega)\sin\varphi_{ex}$ for a resistive load $R$. Third, every estimate takes the collectors as AC grounds. In a build, each collector reaches its decoupling capacitor through the tab, the middle lead and a trace, and the collector-base capacitance then couples the collector's own voltage back into the base, which can add a negative resistance of its own. The decoupling capacitors therefore belong at the collector pins (Section 3.1). These estimates locate the risks and rank the remedies, but only a simulation with the layout's inductances and a bench test can decide whether a built stage oscillates (Section 7, item 12).

**The current limiter.** QL1's base taps the emitter end of $R_{O1}$ through $R_{L1}$, and its emitter sits on outi. An inductance $L_s$ between these two taps, made up of $R_{O1}$'s own inductance and any shared trace, adds to the voltage that the limiter senses:

$$
v_{\mathrm{sense}} = R_O\, i + L_s\,\frac{\mathrm{d}i}{\mathrm{d}t} .
\tag{66}
$$

On design A's rising edge into 300 pF, the output transistor's current rises over about 70 ns to its peak of 0.656 A, where $\mathrm{d}i/\mathrm{d}t$ is zero and the limiter already draws 1.0 mA (Table 15). The current rises fastest, at 21.4 mA/ns, 10 ns after the input edge, when it is only 0.16 A. Each nanohenry therefore adds 21 mV at an instant when the sense voltage is far below the limiter's threshold, and 23 nH would be needed to lift it to the peak's 656 mV at that instant. Figure 33b shows the sense voltage of the saved run with 10 nH and 20 nH added by Eq. (66). Scaling the limiter's simulated 1.0 mA by $\exp(\Delta v/V_T)$, where $\Delta v$ is the rise of the largest sense voltage over the edge, 10 nH raises the limiter's current to about 1.6 mA, 16 nH to about 3 mA and 22 nH to about 10 mA. Beyond that the limiter would begin to slow the edge, as C2's limiter does with 7.3 mA (Section 5.11). A leaded 1 W resistor with a few millimetres of shared trace stays near 10 nH, and a 2512 chip resistor with the limiter's taps at its pads stays near 2 nH (Table 25). The limiter therefore tolerates a plain layout, although taps at the resistor's own pads cost nothing.

**Distortion through shared returns and mutual inductance.** At full power into 300 pF, each output transistor draws current pulses that peak at 0.37 A. In the saved 2 MHz run, their component at 4 MHz is 56–58 mA, and that of each whole rail current, which also feeds the driver and the voltage amplifier, is 70–72 mA. A half sine of the same peak would contain 78 mA, but both transistors conduct around the zero crossing. An inductance $M$ that carries one rail's current and also lies in the ground return of the input or of the feedback network puts $2\pi\,(2f)\,M I_2$ in series with the input, where $I_2$ is that rail's component at twice the signal frequency $f$. So does a mutual inductance $M$ between a rail's current loop and the input or feedback loop. The amplifier passes this error at its noise gain of 40, so the second harmonic at the output is

$$
\frac{V_2}{V_1} = \frac{40 \times 2\pi\,(2f)\,M I_2}{V_1} ,
\tag{67}
$$

where $V_1$ is the output amplitude. With $I_2$ = 70.3 mA, $2f$ = 4 MHz and $V_1$ = 98.3 V, each nanohenry gives 70.7 mV at the output, or −62.9 dBc. An inductance of 3.4 nH would therefore equal design A's whole simulated second harmonic of −52.2 dBc (Table 18), and keeping the layout's share 20 dB below that requires less than 0.34 nH. The loop cannot remove this error, because it enters at the input, where it cannot be told apart from the signal, and it grows in proportion to the frequency.

Two facts make 0.34 nH attainable. First, the two rails' second harmonics have the same sign in the two transistors' currents, but they flow in opposite directions through a return that both rails share, so they cancel there. In the saved run, the difference between the two transistors' currents holds only 1.8 mA at 4 MHz. The hazard is a return that carries one rail's current alone. Second, over a ground pour the mutual inductance between two parallel traces falls quickly with their spacing $s$. By the image method, it is

$$
M' = \frac{\mu_0}{4\pi}\,\ln\left[1 + \left(\frac{2h}{s}\right)^2\right]
\tag{68}
$$

per unit length. On the two-layer board, Eq. (68) gives 0.032 nH/mm at 5 mm and 0.009 nH/mm at 10 mm, or 0.64 nH and 0.18 nH over 20 mm of parallel run. The input and feedback connections therefore need their own return to the input's ground, apart from the decoupling capacitors' returns, and should run at least 10 mm from the rails' current loops. Capacitive coupling matters less. A capacitance of 0.1 pF from outi into the 50 Ω-terminated input carries 125 µA at full power and 2 MHz. Across the 25 Ω of the source and the termination in parallel, this is 3.1 mV, or 0.13 % of the 2.5 V input, and almost all of it is linear.

**What follows for the layout.** Taken together, the estimates rank the connections as follows.

- The drivers' base circuits matter most (Eq. (64)). They should be short, and a resistor of a few tens of ohms at each driver's base pin would remove the risk for about 0.2° of phase margin. This resistor is not in Figure 2 or in the simulations.
- The inductance between the drivers' emitters and the output bases protects the drivers rather than endangering them, but it must not be gained at the price of a longer base circuit.
- Each collector needs its decoupling capacitor at its pins, because every estimate here assumes the collectors to be AC grounds.
- The input and feedback returns may share at most about 0.3 nH with the rails' returns (Eq. (67)).
- The limiter's sense loop may hold up to about 10 nH (Eq. (66)), and the main loop tolerates tens of nanohenries anywhere (Eq. (60)).

### 5.15 The reference layout and where its inductance comes from

Section 5.14 estimated the inductance of the leads and traces from assumed lengths. A layout fixes those lengths, and on a two-layer board it sets the part of every critical inductance that lies outside the packages. This section describes the reference layout drawn for the field-solver study (`layout_parasitics_plan.md`), the rules behind it, and how much of each critical branch's inductance comes from the packages, the leads, the vias, the traces and the parts. The geometry is built from the makers' package drawings in `parasitics/layout_two_layer.py` and `parasitics/packages.py`. The breakdown is computed in closed form from that geometry (`scripts/inductance_breakdown.py`), and Section 5.17 checks it against FastHenry on four of the branches.

**The board and the heat sink.** The board has two layers of 35 µm copper on 1.6 mm FR-4. Q15, Q16 (TO-220), Q13 and Q14 (TO-126) stand on the vertical face of an aluminium heat sink along one edge of the board, over insulating pads 0.15 mm thick, with their bodies 4 mm above the board and their leads straight down through it. QB and QC (TO-92) press their flat faces against the same face, and $R_S$, a TO-220 power resistor whose tab is isolated from its element, is screwed to it directly. Figure 34 shows the layout in plan view: (a) the top layer, (b) the bottom layer and (c) the centre enlarged. The coordinate $x$ runs along the heat sink and $y$ into the board from the heat sink's face. The parts' centres lie at $x$ = 20.2 mm (Q15), 28.6 mm (QC), 36.0 mm (Q13), 45.5 mm ($R_S$), 64.0 mm (Q14), 71.1 mm (QB) and 79.3 mm (Q16).

![Figure 34](figures/fig21_layout_plan.png){.tall}

*Figure 34. The reference two-layer layout of design A's output stage in plan view, drawn from the field solvers' geometry (`scripts/make_layout_plan_figure.py`). (a) The top layer: the bodies on the heat sink (dashed, standing 4 mm above the board), the chip parts, and the traces, pads and vias coloured by net (outi and out red, bp blue, bn teal, d1 purple, d2 brown, rails green, ground grey, other nets dark grey). $R_F$ runs from the outi star up the middle and passes between $C_B$'s pads. (b) The bottom layer seen from above: the rail strips under the heat sink, the DC rows C0, C1 and C2 of QB and QC, the outi row O with the star at its middle, the row D that carries d1 and d2, and the ground pour from $y$ = 9 mm. (c) The top layer around the drivers, enlarged: the star's via and its trace to $R_S$'s outi lead, the drivers' link $R_D$, $C_{DD}$ and the vias that take the drivers' emitters down to row D.*

**Why the two halves are copies, not mirror images.** Every part on the heat sink faces it with its tab or its flat face, so every part shows the board the same pin order. Pin 1 of each TO-220 and TO-126 lies at $+x$, and the PNP half cannot be drawn as the mirror image of the NPN half. Each half's own connections, namely the base stoppers, the emitter resistor $R_O$ with its limiter and the collector's decoupling capacitor, are therefore copies shifted along $x$. Only where the halves join can the layout be made symmetric, and three joins matter:
- *The output.* $R_{O1}$ and $R_{O2}$ meet at one point, the outi star, midway between their outi pads, through equal runs on the bottom layer. $R_S$'s outi lead is joined to the star by a 5 mm trace, and the feedback string $R_F$ starts at the star, so both halves reach the point that the loop holds through the same length of trace. With $R_S$ at one end of the heat sink, the half farther from it would carry the whole run along the heat sink in its emitter path; drawn that way, the PNP half's emitter path came to 74 nH against the NPN half's 11 nH.
- *The node.* $C_B$ joins bp and bn where the VAS cascodes connect, midway between the drivers' base pins, and the node runs from there to each driver's stopper along equal paths.
- *The drivers' link.* $R_D$ and $C_{DD}$ sit midway between the drivers' emitters. The output transistors' stoppers RX15 and RX16 stand perpendicular to the row of pins, with a via at their far end, so that the links from each driver's emitter to its output transistor's base are equally long, 15.55 mm along the bottom layer.

QB and QC need only thermal contact with the heat sink (Section 3.1), because $C_B$ and $C_{DD}$ carry their high-frequency currents. They therefore stand beside the output transistors, QC beside Q15 and QB beside Q16, and $R_S$ takes the place between the drivers. The output connector is a vertical SMA in front of $R_S$.

**The bottom layer.** A ground pour covers the bottom layer from $y$ = 9 mm inwards, without a cut. Below the row of pins, where the pour cannot reach, the bottom layer carries what would otherwise cross on the top layer (Figure 34b). The rails run as 4.7 mm strips under the heat sink. Three rows 0.4 mm wide carry the DC links of QB and QC: C0 from QB's emitter to bn, C1 from QC's emitter to d2 and C2 from QB's collector to bp. The outi row O carries the two emitter branches to the star at its middle, and row D carries d1 and d2. The drivers' emitters reach row D through short traces on the top layer and vias.

**Vias, holes and clearances.** Every via is a standard via of 0.4 mm finished hole and 0.8 mm pad. In Eurocircuits' classification table (07/05/2024, in `refs/pcb_rules/`), a plated hole is drilled with a tool 0.10 mm larger than its finished size, here 0.5 mm, which is their drill class B. The annular ring is $(0.8 - 0.5)/2$ = 0.15 mm, which meets their pattern class 5. Both lie within the fabricator's standard services, and the same via is KiCad's default. The leads' holes follow the leads' largest cross-sections in the package drawings, with 0.15 mm of clearance: 1.3 mm for the TO-220, whose lead measures at most 0.96 × 0.61 mm (a diagonal of 1.14 mm), and 1.2 mm for the TO-126 (0.85 × 0.60 mm, a diagonal of 1.04 mm). The TO-92 keeps 0.8 mm, which its 1.27 mm pitch allows. No two copper features of different nets come closer than 0.2 mm.

**Package dimensions.** The packages are built from the makers' drawings: onsemi case 221A for the TO-220 (MJE15034 data sheet), 340AS for the TO-126 (KSC3503), 29-11 for the TO-92 (2N3903/2N3904) and 318 for the SOT-23 (MMBT3904L). Every TO-220 dimension in the model lies at the drawing's nominal value. On the TO-126, only the middle lead, the collector, widens to 1.50–1.70 mm below the body. Its wide part ends 3.20 mm below the body, which is the difference between the terminal-length table's total length and its length below the taper. The model uses one step of 1.60 mm width and 3.0 mm length, which keeps the mean width over the 3.20 mm. The TO-92's flat face lies 1.34 mm in front of its leads' centre line and its round back 2.35 mm behind it, as the drawing's dimension $N$ requires. The SOT-23 sits on onsemi's recommended footprint, with pads 0.56 × 0.95 mm whose centres lie 0.975 mm either side of the body's centre line. The insides of the packages (posts, bond wires and die positions) are not published and remain the assumptions stated in `parasitics/packages.py`.

**How the breakdown is computed.** A branch is a chain of straight pieces, such as a bond wire, a post, a lead, a via, a trace or a part's own current path, from one node to another. Its partial-inductance matrix has the partial self-inductance $L_{ii}$ of each piece on its diagonal and the mutual inductance $M_{ij}$ between pieces $i$ and $j$ elsewhere. When one current $I$ flows through the whole chain, the voltage across piece $i$ is $\mathrm{j}\omega I \sum_j M_{ij}$, with $M_{ii} = L_{ii}$. Piece $i$ therefore contributes

$$
L_i = \sum_j M_{ij}
\tag{69}
$$

to the branch, and the branch's inductance is $L = \sum_i L_i$. A mutual term can make a contribution smaller than its piece's self term, for instance where the current runs back alongside its own path. The self terms are the exact partial inductances of rectangular bars carrying uniform current (field-solver check 1, `sim/parasitics/checks/`). The mutual terms are Grover's closed form for parallel filaments along the pieces' axes, zero for perpendicular pieces and a numerical double integral for oblique pieces such as the bond wires.

Where a piece lies over the pour, the pour acts as a mirror. A current parallel to the pour at height $h$ above its surface draws a return current that acts as an opposite image current at depth $h$ below it, so the piece's self term becomes

$$
L_{ii}' = L_{ii} - M(l, 2h) , \qquad M(l, d) = \frac{\mu_0}{2\pi}\left[l \operatorname{arsinh}\frac{l}{d} - \sqrt{l^2 + d^2} + d\right] ,
\tag{70}
$$

where $M(l, d)$ is Neumann's mutual inductance of two parallel filaments of length $l$ at distance $d$, and $h$ = 1.55 mm from a top-layer trace's mid-plane to the pour's top surface. The mutual terms between two pieces include their images in the same way. For a long trace 0.8 mm wide, Eq. (70) gives 0.562 nH/mm, against 0.531 nH/mm from Hammerstad and Jensen's microstrip formulas. The 5.7 % excess comes from the uniform current, which overstates the inductance against the high-frequency distribution that crowds towards the trace's edges; FastHenry agrees with Hammerstad and Jensen within 0.1 % (check 2).

Three effects are left to FastHenry. The first is the eddy currents in the heat sink's face and in the tabs, which the hand estimates of `layout_parasitics_plan.md` (Section 12) put at −10 to −15 % for the leads in front of the heat sink and at −29 to −42 % per unit length for a TO-220's pair of bond wires. The second is the skin effect, which removes a round conductor's internal inductance of $\mu_0/(8\pi)$ = 0.05 nH/mm. The third is the pour's finite extent. The values below are therefore upper estimates, except where the return's path is in doubt: FastHenry puts the closed form 6–13 % above its own values for three of the branches and 10 % below for the drivers' base circuits, where a floating pour cannot carry the return beneath the branch (Section 5.17, Table 32).

*Table 27. Breakdown of the reference layout's critical branches in nanohenries, from Eq. (69) with the pour as in Eq. (70) (`scripts/inductance_breakdown.py`). Each entry is the sum of the contributions of the pieces in its group, mutual terms included. "Parts" is the part's own current path: the stopper in the base branches, $R_O$ in the output branch and the decoupling capacitor in the collector branches. Where the halves differ, the entry gives NPN / PNP.*

| Branch | Inside the package | Lead, body to board | Via or through-hole | Trace without the pour | Trace over the pour | Parts | Total |
|---|---|---|---|---|---|---|---|
| Driver base, from the VAS cascode's tap to the die | 6.09 | 2.47 | — | 4.13 | 8.77 | 1.38 | 22.84 |
| $C_B$ to the driver's die base | 6.04 / 6.15 | 2.47 | — | 4.13 | 15.52 / 15.63 | 1.38 | 29.53 / 29.75 |
| Driver's die emitter to the output transistor's die base | 9.11 | 4.40 | 1.35 | 18.25 / 18.23 | — | 1.13 | 34.24 |
| Output transistor's die emitter to the outi star | 3.15 / 3.84 | 2.23 | 0.75 | 25.60 / 30.46 | — | 0.54 / 4.26 | 32.27 / 41.53 |
| Output transistor's die collector to its decoupling via | 2.75 | 2.20 | 1.05 | 1.69 | 0.32 | 1.44 | 9.44 |
| Driver's die collector to its decoupling via | 3.01 | 2.19 | 1.05 | 2.09 | 0.23 | 1.46 | 10.03 |
| $R_O$ between the limiter's taps | — | — | — | — | — | 2.68 | 2.68 |
| Outi star to $R_S$'s outi lead (shared) | — | — | 0.58 | 3.00 | — | — | 3.58 |

![Figure 35](figures/fig22_inductance_breakdown.png)

*Figure 35. The branches of Table 27 as stacked bars for the NPN and the PNP half, with each branch's total in nanohenries (`scripts/make_inductance_figure.py`). The colours group the pieces as in Table 27.*

**What the breakdown shows.** Table 27 and Figure 35 give the following picture, branch by branch.
- *The drivers' base circuits.* From the VAS cascode's tap, 22.8 nH lie between the node and each driver's die, the same in both halves. The package and its lead alone hold 8.5 nH: 6.1 nH inside the TO-126, mostly the assumed gold bond wire of 30 µm and 3.7 mm, and 2.5 nH in the 4 mm of lead below the body. This is already above the 6.4 nH at which the KSC3503's half meets the oscillation condition without load by Eq. (64), and comparable to the 11.8 nH with a large load (Table 26). No layout can therefore keep the NPN driver's base circuit below its threshold, and the stopper at each driver's base (Section 5.14) is needed. The board adds 14.4 nH: 1.4 nH in the stopper, 4.1 nH in the traces near the pins, which have no pour beneath them, and 8.8 nH in the trace over the pour up to the VAS tap. Counted from CC1's tap, the far end of the base circuit in Eq. (63), the base circuit holds 19.2 nH; from the stopper's node side, 10.2 nH.
- *The link through $C_B$.* From $C_B$'s pads to each driver's die, the paths hold 29.5 nH and 29.8 nH, equal within 0.2 nH.
- *The drivers' links.* From each driver's die emitter to its output transistor's die base, 34.2 nH lie in each half, equal in both. This is $L_E$ of Eq. (64), which raises the drivers' threshold by $C_E/C_n'$, that is 6–13 times its own value, so it protects the drivers. Over half of it, 18.2 nH, is the 15.55 mm along row D without the pour; the two packages' insides hold 9.1 nH and the two leads 4.4 nH.
- *The output branches.* From each output transistor's die emitter to the star, the NPN half holds 32.3 nH and the PNP half 41.5 nH. From $R_O$'s outi pad to the star, both hold 28.3 nH. The 9.3 nH difference comes from mutual inductance alone. In the NPN half, the current runs through $R_{O1}$ away from the star and back along row O, which cancels part of the inductance. In the PNP half, it runs through $R_{O2}$ towards the star and on along row O, which adds to it. The shifted copies leave no way to remove this difference on one face of the heat sink. In the main loop it amounts to $2\pi \times 7.24\ \mathrm{MHz} \times 9.3\ \mathrm{nH}$ = 0.42 Ω beside $R_S + R_O$ = 48 Ω, or 0.5° of phase by Eq. (60).
- *The collectors.* From each output transistor's die collector to the ground via of its decoupling capacitor, 9.4 nH lie in the path, and 10.0 nH for each driver. Of the 9.4 nH, the package's inside (the tab from the die to the collector post) and the middle lead hold 5.0 nH, which no layout changes. At 300 MHz, 9.4 nH is 18 Ω, so the collectors are not AC grounds at the frequencies where the drivers' loops would oscillate (80 MHz to 1 GHz, Table 26). The third caveat of Section 5.14 therefore applies, and the field-solver study must keep the collectors' paths.
- *The limiter.* The sense loop holds $R_O$'s own path, 2.7 nH, against the 10 nH that Eq. (66) tolerates.
- *The trace from the star to $R_S$.* It holds 3.6 nH outside the loop, in series with $R_S$, which is 0.16 Ω at the crossover.

**What would lower the inductance.** Four levers follow from the breakdown.
- The package's inside and its lead set a floor of 8.5 nH in each driver's base circuit, and only the base stopper deals with it.
- Traces without the pour beneath them dominate the drivers' links and the output branches, with 18–30 nH. They lie in the strip below the pins, which the rails and the rows occupy on the bottom layer. A four-layer board with ground planes on layers 2 and 3 puts a return path beneath them. Section 5.17 finds that it removes about two thirds of the traces' inductance and lowers every branch by 28–66 %, at the price of capacitance to ground.
- The node's traces over the pour, 8.8 nH from the VAS tap to the stopper and 15.5 nH from $C_B$, shrink if the VAS cascodes stand nearer the drivers.
- Mounting the PNP half on the opposite face of a heat-sink bar through the middle of the board would make the halves point-symmetric. Every connection would then be identical, including the output branches, and the joins could be shorter. The mechanics change, because the board then extends on both sides of the bar.

### 5.16 Noise

A piezo stage turns the amplifier's output noise into position noise, and most piezo stages move slowly, so the noise at low frequencies matters as much as the wideband rms value of Table 5. This section refers every noise source of design A to the amplifier's input in closed form, so that the budget shows which parts set the noise and how to lower it. Each group of sources is checked against ngspice's own breakdown, which reports every noise generator separately (`scripts/noise_budget.py`). The section then adds the 1/f noise that the transistor cards leave out, estimated from the data sheets' noise figures, and the excess noise of the resistors that carry DC.

**How the sources reach the input.** Design A has two complementary halves (Figure 3). Each half's input pair turns the input voltage into a current in one collector load $R_C$ (Q1's or Q3's), and the voltage across $R_C$ drives that half's voltage-amplifier transistor. The half's transconductance from its differential input to that collector current is $g_{m1} = 1/[2(r_e + R_E)]$ (Eq. (20)). Here $r_e = V_T/I_C$ is the transistor's emitter resistance, $V_T = kT/q$ = 25.86 mV at 27 °C with Boltzmann's constant $k$, the temperature $T$ and the electron's charge $q$, and $R_E$ = 100 Ω. At the simulated 9.45 mA, $r_e$ = 2.74 Ω and $2(r_e + R_E)$ = 205.5 Ω. A noise current $i_n$ that a source injects at the node of $R_C$ is therefore referred to the half's input as $2(r_e + R_E)\,i_n$. Both halves drive the high-impedance node with equal weight, so a source in one half reaches the output with half the weight of a signal at the amplifier's input. Its spectral density referred to the input is one quarter of its density referred to its own half's input, and the two halves' sources add in power:

$$
S_{\mathrm{in}} = \tfrac{1}{4}\left(S_{\mathrm{half,N}} + S_{\mathrm{half,P}}\right) .
\tag{71}
$$

The groups of sources are as follows, each with its density referred to the input for an ideal source at the input.

*Feedback network.* $R_F$ and $R_G$ act in parallel, $4kT(R_F \parallel R_G)$ with $R_F \parallel R_G$ = 97.5 Ω. With $4kT$ = 1.658 × 10⁻²⁰ J at 27 °C, this is $\sqrt{1.658 \times 10^{-20} \times 97.5}$ = 1.27 nV/√Hz.

*Emitter resistors.* Each pair has two $R_E$ in its differential loop, so each half sees $2 \times 4kTR_E$, and Eq. (71) gives $4kTR_E$ for all four: 1.29 nV/√Hz.

*Input transistors.* The two pairs share both inputs, so their noise was solved with both pairs present (`scripts_archive/noise_derivations/pair_noise_mna.py`). The base shot noise $2qI_B$ of the transistor whose collector drives $R_C$ (Q1, Q3) is referred to the input through the resistance $R_1$, that of the inverting-side transistor (Q2, Q4) through $R_2$, and the collector shot noise $2qI_C$ through $C_1$ and $C_2$:

$$
R_1 = \frac{(R_E + R_s)(\beta + 1) + r_{bb}\left(\beta/2 + 1\right) + R_{\mathrm{inv}} + r_\pi/2}{\beta + 1} , \qquad
R_2 = \frac{\beta\left(2R_{\mathrm{inv}} + r_{bb} - r_e\right)}{2(\beta + 1)} ,
\tag{72}
$$

$$
C_1 = \frac{(R_E + R_s)(\beta + 1) + r_{bb}\left(\beta/2 + 1\right) + R_{\mathrm{inv}} + r_\pi\left(\beta/2 + 1\right)}{\beta(\beta + 1)} , \qquad
C_2 = \frac{2R_{\mathrm{inv}} + r_{bb} + r_\pi}{2(\beta + 1)} .
\tag{73}
$$

Here $\beta$ is the current gain, $r_\pi = \beta r_e$, $r_{bb}$ = 20 Ω is the cards' base resistance, $R_s$ the source resistance at the non-inverting input and $R_{\mathrm{inv}} = R_F \parallel R_G$. Each base resistance's thermal noise $4kTr_{bb}$ enters with a quarter of its power. For Q1, with $\beta$ = 309, $r_\pi$ = 846 Ω and $R_s$ = 0, $R_1 = (100 \times 310 + 20 \times 155.5 + 97.5 + 423)/310$ = 111.7 Ω, close to $R_E + r_{bb}/2$, because Q1's base current returns through the emitter resistors. Likewise $R_2 = 309 \times (195 + 20 - 2.74)/620$ = 105.8 Ω. With $I_B$ = 30.6 µA, Q1's base shot noise gives $\sqrt{2 \times 1.602 \times 10^{-19} \times 30.6\ \mu\mathrm{A}} \times 111.7\ \Omega$ = 0.35 nV/√Hz. The four transistors together give 0.58 nV/√Hz from their base resistances, 0.55 and 0.52 nV/√Hz from the base shot noise of the two sides and 0.20 nV/√Hz from the collector shot noise, 0.98 nV/√Hz in all.

*Tail sources.* The tail's noise current splits equally between the pair's transistors, and only Q1's half reaches $R_C$, so a tail noise current $i_t$ is referred to the half's input as $(r_e + R_E)\,i_t$. For the degenerated tail with its base held by an ideal reference (`scripts_archive/noise_derivations/tail_vas_noise.py`),

$$
i_t^2 = 4kT\left(R_T + r_{bb}\right)\left(\frac{\beta}{D}\right)^2 + 2qI_B\left[\frac{\beta\left(R_T + r_{bb}\right)}{D}\right]^2 + 2qI_C\left(\frac{R_T + r_{bb} + r_\pi}{D}\right)^2 , \qquad D = R_T(\beta + 1) + r_{bb} + r_\pi ,
\tag{74}
$$

with $R_T$ = 66.5 Ω. The three terms are the resistors' thermal noise, the base shot noise, amplified by about $(R_T + r_{bb})/(R_T + r_e)$ = 1.27, and the collector shot noise, divided by the degeneration. For QTN at 19.0 mA with $\beta$ = 311, $r_\pi$ = 423 Ω and $D$ = 21 191 Ω, and QTP alike, the two tails give 1.36 nV/√Hz at the input. The filtered references of Table B add their filter resistors' noise in series with $r_{bb}$; their 100 Ω would add about 1.0 nV/√Hz for each tail (Section 3.2), which the simulation does not include.

*Collector loads.* Each $R_C$ = 100 Ω injects $4kT/R_C$ at its node, so Eq. (71) gives $\tfrac{1}{4}\,(4kT/R_C)\left[2(r_e + R_E)\right]^2 \times 2$ = 1.87 nV/√Hz for RC1 and RC3. RC2 and RC4 carry a current that drives nothing and add no noise.

*Voltage-amplifier stage.* Referred to the node of $R_C$ as a current, Q9's or Q10's noise is

$$
i_v^2 = \frac{4kT\left(R_{EV} + r_{bb}\right)}{R_C^2} + 2qI_B\left(1 + \frac{R_{EV} + r_{bb}}{R_C}\right)^2 + 2qI_C\left(\frac{R_{EV} + R_C + r_{bb} + r_\pi}{R_C\,\beta}\right)^2 ,
\tag{75}
$$

with $R_{EV}$ = 33 Ω, and both stages together give 1.55 nV/√Hz at the input.

*Cascodes.* The base shot noise of the input cascodes Q5 and Q7 leaves the signal current at the node of $R_C$, and that of the VAS cascodes Q11 and Q12 reaches the high-impedance node directly, where it is referred to the input by the whole transconductance $G_m$ of Eq. (21), 26.5 mS. Together they give 0.62 nV/√Hz.

*Output stage.* The drivers draw their base current, 0.14–0.15 mA each, from the node, so its shot noise is referred by $G_m$ like the VAS cascodes' base current: 0.36 nV/√Hz. The other sources of the output stage lie inside the loop and are divided by the loop gain. $R_S$ adds $\sqrt{4kT \times 47\ \Omega}$ = 0.88 nV/√Hz at the output, outside the loop.

The analytical densities are carried to the output through the simulated closed-loop gain $|H(f)|$, 39.98 at 1 kHz, and integrated to give each group's rms contribution. Table 28 compares them with ngspice's breakdown, and Figure 36 shows the spectra.

*Table 28. Design A's noise budget with an ideal source at the input: each group's density referred to the input, analytical (Eqs. (71)–(75)) and from ngspice's noise analysis at 100 kHz, and its rms contribution at the output from 10 Hz to 10 MHz (`scripts/noise_budget.py`). The contributions add in power; the share is that of the total noise power in ngspice.*

| Group | Analytical (nV/√Hz) | ngspice (nV/√Hz) | Analytical rms (µV) | ngspice rms (µV) | Share |
|---|---|---|---|---|---|
| Feedback network $R_F$, $R_G$ | 1.271 | 1.271 | 156.4 | 156.3 | 12.5 % |
| Emitter resistors $R_E$ | 1.287 | 1.288 | 158.4 | 158.4 | 12.8 % |
| Input transistors Q1–Q4 | 0.975 | 0.977 | 120.0 | 121.9 | 7.6 % |
| Tail sources QTN, QTP | 1.361 | 1.373 | 167.5 | 169.4 | 14.6 % |
| Collector loads RC1, RC3 | 1.871 | 1.901 | 230.1 | 234.1 | 28.0 % |
| Voltage amplifier Q9, Q10 | 1.546 | 1.574 | 190.2 | 194.7 | 19.3 % |
| Cascodes Q5, Q7, Q11, Q12 | 0.622 | 0.632 | 76.5 | 87.1 | 3.9 % |
| Output stage and $R_S$ | 0.364 | 0.382 | 44.8 | 52.1 | 1.4 % |
| Total | 3.534 | 3.570 | 434.8 | 442.8 | |

The analytical budget agrees with ngspice within 2 % in every group's density and within 1 % in the total. The rms values of the cascodes and the output stage differ by 12–14 %, because their noise rises near the crossover, where the closed-loop gain alone no longer carries it to the output. The total, 443 µV rms to 10 MHz, is the 0.44 mV of Table 5. A 50 Ω generator into the 50 Ω termination puts 25 Ω at the input and adds 0.64 nV/√Hz of its own; the total then becomes 3.65 nV/√Hz and 454 µV rms.

![Figure 36](figures/fig20_noise_budget.png){.tall}

*Figure 36. Design A's output noise with an ideal source (`scripts/make_noise_figure.py`). (a) The output noise density, with ngspice's breakdown by group (the cascodes, the output stage and $R_S$ in one curve), ngspice's total, the analytical total from Table 28, and the band that the transistors' 1/f noise adds for the two slopes of Eq. (77), 1 and 1.83. (b) The low-frequency end: the white total, the total with the transistors' 1/f noise, and the resistors' excess noise alone (Eq. (78)) for metal-film MELF, thin-film chip and thick-film chip resistors, with the front end at its operating point and $R_F$, $R_G$ with the output held at 100 V DC. (c) Each group's rms contribution from 10 Hz to 10 MHz, ngspice (bars, with the share of the total power) and analytical (marks).*

**1/f noise of the transistors.** The transistor cards carry no flicker noise, so the budget so far is white. The data sheets give the noise figure $NF$ against frequency at 1 mA and below, with a 200 Ω source. For the 2N3904 (onsemi 2N3903/D, Figure 9, p. 5), it reads 12.0 dB at 100 Hz, 5.1 dB at 1 kHz and 2.75 dB on its plateau at 100 kHz at 1 mA, and 7.6 dB at 100 Hz on a 2.6 dB plateau at 0.5 mA. For the 2N3906 (Fairchild data sheet Rev. 1.2.2, Figure 7, printed p. 5), it reads 5.0 dB at 100 Hz and 3.0 dB at 1 kHz on a 2.05 dB plateau at 1 mA. The noise figure above the plateau is excess noise at the input,

$$
S_x = \left(10^{NF/10} - 10^{NF_{\mathrm{p}}/10}\right) 4kTR_{\mathrm{src}} ,
\tag{76}
$$

where $NF_{\mathrm{p}}$ is the plateau's noise figure and $R_{\mathrm{src}}$ = 200 Ω. For the 2N3904 at 1 mA and 100 Hz, Eq. (76) gives $(15.85 - 1.88) \times 3.32 \times 10^{-18}$ = 4.6 × 10⁻¹⁷ V²/Hz, falling as $1/f$ to 1 kHz. At 0.5 mA it gives 1.3 × 10⁻¹⁷ V²/Hz, so the excess grows as $I_C^{1.83}$, which marks it as the base current's flicker noise, the dominant 1/f mechanism of bipolar transistors. For the 2N3906 at 1 mA it gives 5.2 × 10⁻¹⁸ V²/Hz, nine times less. A base noise current flows in the source resistance and the base resistance in series, so the base current's flicker density at 1 mA and 100 Hz is $S_x/(R_{\mathrm{src}} + r_{bb})^2$: 9.6 × 10⁻²² A²/Hz for the 2N3904 and 1.1 × 10⁻²² A²/Hz for the 2N3906.

The design's transistors run at 7–19 mA, beyond the measured range, so the extrapolation is bounded by two slopes:

$$
S_{ib}(f) = S_{ib}(100\ \mathrm{Hz},\ 1\ \mathrm{mA}) \left(\frac{I_C}{1\ \mathrm{mA}}\right)^{\gamma} \frac{100\ \mathrm{Hz}}{f} , \qquad \gamma = 1\ \text{or}\ 1.83 ,
\tag{77}
$$

where $\gamma$ = 1.83 is the 2N3904's measured slope and $\gamma$ = 1 the lower bound. Each transistor's flicker enters the amplifier exactly as its base current's shot noise does, so the budget scales each transistor's base-shot term from Eqs. (72), (74) and (75) by $S_{ib}/(2qI_B)$. The input-referred density then becomes $S_{\mathrm{white}} + A/f$, and the 1/f corner lies at $f_c = A/S_{\mathrm{white}}$. With $\gamma$ = 1 the 1/f noise is 22.5 nV/√Hz at 100 Hz and the corner lies at 4.1 kHz. With $\gamma$ = 1.83 it is 58.7 nV/√Hz at 100 Hz and the corner lies at 27.5 kHz. The 2N3904s dominate: Q10, Q1, Q2 and QTN together set 3.7 kHz of the 4.1 kHz corner with $\gamma$ = 1, and 24.8 kHz of the 27.5 kHz with $\gamma$ = 1.83. The cascodes and drivers, whose data sheets give no noise curves, are left out.

The 1/f noise hardly changes the wideband value. From 10 Hz to 10 MHz it raises the output noise from 443 µV to 444 µV ($\gamma$ = 1) or 451 µV ($\gamma$ = 1.83), by 0.3–1.9 %. At low frequencies it dominates: from 10 Hz to 1 kHz the output noise rises from 4.5 µV white to 20 µV or 51 µV, and from 10 Hz to 100 kHz from 45 µV to 53 µV or 84 µV. Large discrete transistors would have far less 1/f noise per unit current, but the input stage uses small-signal transistors at 7–19 mA, and the flicker of their base current grows faster than the current itself.

**Excess noise of the resistors.** A resistor that carries a direct current shows, besides its thermal noise, a current noise that falls as $1/f$ and grows in proportion to the voltage across it. Following IEC 60195, it is specified as the rms noise voltage in one decade of frequency per volt of DC across the resistor, the noise index $\mathrm{NI}$ in µV/V, or in decibels relative to 1 µV/V; −20 dB is 0.1 µV/V. The figure is not relative to the thermal noise: a resistor with no voltage across it has no excess noise at all. A density $S_{\mathrm{ex}} = c/f$ holds $c \ln 10$ of power in one decade, and that power is $(\mathrm{NI}\,V)^2$ for a DC voltage $V$, so

$$
S_{\mathrm{ex}}(f) = \frac{(\mathrm{NI}\,V)^2}{f \ln 10} .
\tag{78}
$$

Equating this with the thermal noise $4kTR$ gives the corner below which the excess noise exceeds the resistor's own thermal noise,

$$
f_{c,R} = \frac{\mathrm{NI}^2\,V^2}{4kTR \ln 10} = \frac{\mathrm{NI}^2\,P}{4kT \ln 10} ,
\tag{79}
$$

which depends only on the noise index and on the power $P = V^2/R$ that the resistor dissipates. With $4kT \ln 10$ = 3.82 × 10⁻²⁰ J, a noise index of 0.01 µV/V puts the corner at 2.6 kHz per watt.

The noise index depends strongly on the technology. Vishay's metal-film MELF resistors MMB 0207 reach 0.010 µV/V (−40 dB) up to 1 kΩ and 0.011 µV/V at 1.3 kΩ (document 28963, p. 9). Their thin-film chip resistors TNPW e3 have 0.05 µV/V at these values (document 28758, p. 9), and their thick-film chip resistors D/CRCW e3 have 0.5 µV/V in the 0402 size down to 0.2 µV/V in the 2010 size (document 20035, p. 7). Vishay's overview of resistor technologies gives metal film below 0.1 µV/V, thick film below 10 µV/V and metal foil below 0.025 µV/V (document 28771, p. 5). All values are in accordance with IEC 60195.

Each resistor's excess noise reaches the input with the same weight as its thermal noise. For the four $R_E$ that weight is 1/4 each. For $R_C$ and $R_{EV}$, a series voltage acts as a current $v/R_C$ at the node of $R_C$, which gives $(r_e + R_E)^2/R_C^2$ = 1.06. For $R_T$, Eq. (74) gives $(\beta/D)^2 (r_e + R_E)^2/4$ = 0.57. For $R_F$ and $R_G$ the weights are $\left[R_G/(R_F + R_G)\right]^2$ = 6.3 × 10⁻⁴ and $\left[R_F/(R_F + R_G)\right]^2$ = 0.95. $R_F$ and $R_G$ carry DC only when the output holds a DC voltage; at 100 V, 97.5 V lies across $R_F$ and 2.5 V across $R_G$. Made of three 1.3 kΩ parts in series (Table B), $R_F$ has a third of its excess noise power, since each part carries a third of the voltage. Table 29 lists the corners for the three technologies.

*Table 29. Excess noise of the resistors that carry DC, from Eqs. (78)–(79) with the simulated DC voltages (`scripts/noise_budget.py`). "Own corner" is Eq. (79) for the resistor alone with the metal-film MELF noise index (for $R_F$, each of its three parts); the last three columns give the frequency below which the resistor's excess noise exceeds the amplifier's whole white noise at the input, 3.53 nV/√Hz, for each technology. $R_F$ and $R_G$ with the output held at 100 V DC.*

| Resistor | DC voltage | Power | Weight | Own corner, MELF | Amplifier corner, MELF | Thin-film chip | Thick-film chip |
|---|---|---|---|---|---|---|---|
| RE1–RE4, each | 0.95 V | 9.0 mW | 0.25 | 24 Hz | 0.8 Hz | 20 Hz | 490 Hz |
| RC1, RC3, each | 0.94 V | 8.8 mW | 1.06 | 23 Hz | 3.2 Hz | 81 Hz | 2.0 kHz |
| RTN, RTP, each | 1.27 V | 24.1 mW | 0.57 | 63 Hz | 3.2 Hz | 79 Hz | 2.0 kHz |
| REV1, REV2, each | 0.23 V | 1.6 mW | 1.06 | 4 Hz | 0.2 Hz | 5 Hz | 120 Hz |
| Front end in all | | | | | 16 Hz | 410 Hz | 10.2 kHz |
| $R_F$, three 1.3 kΩ parts | 97.5 V | 2.44 W | 6.3 × 10⁻⁴ | 2.6 kHz | 8.3 Hz | 170 Hz | 4.3 kHz |
| $R_G$ | 2.5 V | 62.5 mW | 0.95 | 160 Hz | 21 Hz | 520 Hz | 12.9 kHz |
| Feedback network at 100 V DC | | | | | 29 Hz | 690 Hz | 17.2 kHz |

With the metal-film parts that Table B specifies, the resistors' excess noise matters only below about 30 Hz, even with the output held at 100 V. Figure 36b shows it far below the transistors' 1/f noise. Thin-film chips would move the corners to 0.4–0.7 kHz and thick-film chips to 10–17 kHz, where they would rival the transistors. The resistors that carry DC should therefore be metal-film or thin-film parts, including $R_T$, which Table B leaves open. Splitting a resistor into $n$ equal parts in series divides its excess noise power by $n$.

**Position noise with a piezo stack.** A piezo stage moves by the voltage across its stack, so the output noise above becomes position noise, in proportion to the stack's stroke per volt and filtered by the stack's capacitance behind $R_S$. As a common low-voltage example, take Thorlabs' co-fired stack PC4QM (data sheet DOC-104739 Rev D, p. 1): a drive range of 0 to 150 V, a free stroke of 9.1 µm ± 15 % at 150 V, a capacitance $C_T$ = 650 nF ± 15 % and a dissipation factor below 2.0 %, both at 1 kHz and 1 V rms, a resonance at 115 kHz ± 10 % with 300 mΩ there (no load), an anti-resonance at 170 kHz, and a blocking force of 1000 N at 150 V. It is the current counterpart of the AE0505D08F of the same stroke and length, which Thorlabs discontinued on 7 May 2019 (product page, read on 19 November 2026). Reverse bias may damage it (p. 2), so design A drives it between 0 and +100 V; here it is biased at +50 V.

Near and below its resonance, the stack is the Butterworth–Van Dyke circuit of Eq. (106), and its four values follow from the data sheet. The anti-resonance lies at $f_a = f_r\sqrt{1 + C_m/C_0}$, the low-frequency capacitance is $C_0 + C_m$, the motional branch resonates at $f_r$, and at $f_r$ the stack's impedance is $R_m$ in parallel with $C_0$:

$$
\frac{C_m}{C_0} = \left(\frac{f_a}{f_r}\right)^2 - 1 , \qquad C_0 + C_m = C_T , \qquad L_m = \frac{1}{(2\pi f_r)^2 C_m} , \qquad |Z(f_r)| = \frac{R_m}{\sqrt{1 + (2\pi f_r C_0 R_m)^2}} .
\tag{80}
$$

With the data sheet's values, $C_m/C_0 = (170/115)^2 - 1$ = 1.185, so that $C_0$ = 297 nF and $C_m$ = 353 nF; then $L_m$ = 5.43 µH, $R_m$ = 0.30 Ω and $Q_m = 2\pi f_r L_m/R_m$ = 13.1. The stroke follows the charge on the motional branch, which at low frequency equals that of $C_m$ at the terminal voltage, so the displacement is

$$
x = d\,V_{C_m} ,
\tag{81}
$$

with $V_{C_m}$ the voltage across $C_m$, equal to the terminal voltage at DC, and $d$ the stroke per volt. The data sheet's 9.1 µm at 150 V gives $d$ = 60.7 nm/V on average over the full stroke. Noise, however, moves the stack by picometres around its bias, and for such small excursions the stroke per volt is smaller. The strain of a ferroelectric ceramic has a reversible part, from the lattice and from domain walls that move within their pinning sites, and an irreversible part, from walls that jump between pinning sites, which causes the hysteresis. Below the coercive field the Rayleigh law describes both. Bassiri-Gharb, Trolier-McKinstry and Damjanovic write it for the strain $S$ under a field $E_{ac} = E_0\sin(\omega t)$ as their Eq. (2) (N. Bassiri-Gharb, S. Trolier-McKinstry and D. Damjanovic, J. Appl. Phys. 110, 124104 (2011), p. 124104-1, https://doi.org/10.1063/1.3665410)

$$
S(E_{ac}) = \left(d_{init} + \alpha_d E_0\right)E_{ac} \pm \frac{\alpha_d}{2}\left(E_0^2 - E_{ac}^2\right) \quad \text{and} \quad d(E_0) = d_{init} + \alpha_d E_0 ,
\tag{82}
$$

with the sign + for a descending and − for an ascending field. The reversible coefficient $d_{init}$ is the sum of the lattice's contribution and that of the walls' reversible motion, and the irreversible coefficient $\alpha_d$ stems mostly from the walls' irreversible, hysteretic motion (p. 124104-1); the same paper reports that the strain nonlinearity of PZT ceramics follows the Rayleigh law (p. 124104-4, citing its ref. 9). In a stack, the displacement is the strain times the stack's length $L$, and the field is the voltage over one layer's thickness $t$, so Eq. (82) holds for $x$ against $V$ once $d_{init}$ is multiplied by $L/t$ and $\alpha_d$ by $L/t^2$. Along a branch, Eq. (82) has the slope $d_{init} + \alpha_d E_0 \mp \alpha_d E_{ac}$, which is $d_{init}$ just after each reversal, where $E_{ac} = \pm E_0$, whereas the average slope over the loop is $d(E_0) = d_{init} + \alpha_d E_0$. A full stroke is a large loop, whose average includes the irreversible part. Noise traces a minor loop around the bias with $E_0 \to 0$, and its stroke per volt is the reversible coefficient alone.

The data sheet's curve (p. 2) is the steady loop between 0 and 150 V and holds two reversals. Read by eye, it leaves 150 V on the decreasing branch at about 30–37 nm/V, close to the slope with which it arrives there, and it leaves 0 V on the increasing branch at about 60 nm/V, after arriving there at about 97 nm/V. The reversible coefficient is therefore about 33 nm/V at 150 V and about 60 nm/V at 0 V: it falls with the bias, and the irreversible part shows mainly at low voltage. At the +50 V used here it lies between the two, if it falls steadily with the bias. The results below use 60.7 nm/V in Eq. (81) and scale in proportion to $d$, so they are upper estimates, and the true values lie between 0.54 and 1.0 times them.

Design A drives the stack through $R_S$ = 47 Ω, with 1.25 V at the input for +50.0 V at the output (`scripts/positioning_noise.py`). ngspice's noise analysis gives the white noise at $C_m$ with every generator, including $R_m$, whose thermal noise is the stack's own thermomechanical noise. The 1/f noise of Eq. (77) and the resistors' excess noise of Eq. (78), both referred to the input, reach $C_m$ through the simulated transfer $H(f) = V_{C_m}/V_{\mathrm{in}}$:

$$
S_x(f) = d^2\left[S_{\mathrm{w}}(f) + |H(f)|^2\,\frac{A_\gamma + C_{\mathrm{ex}}}{f}\right] ,
\tag{83}
$$

where $S_{\mathrm{w}}$ is ngspice's white density at $C_m$, $A_\gamma$ the coefficient of $1/f$ in the input-referred density for the slope $\gamma$ of Eq. (77), 5.07 × 10⁻¹⁴ V² for $\gamma$ = 1 and 3.44 × 10⁻¹³ V² for $\gamma$ = 1.83 (the 22.5 and 58.7 nV/√Hz at 100 Hz above), and $C_{\mathrm{ex}}$ = 2.9 × 10⁻¹⁶ V² the excess noise of the metal-film resistors with the output at 50 V.

The stack's capacitance and $R_S$ form a low-pass at $1/(2\pi R_S C_T)$ = 5.2 kHz, where $|H|$ falls from 39.98 to 28.3, so most of the wideband noise of Table 28 never reaches the stack. The white density at $C_m$ is 143 nV/√Hz below 1 kHz, 66 nV/√Hz at 10 kHz and 11 nV/√Hz at 100 kHz. Behind 47 Ω the stack is driven almost as by a current source well above the corner, so its mechanical resonance appears at the anti-resonance, 170 kHz, and not at 115 kHz (Figure 37a). The displacement noise is 8.7 fm/√Hz white; with the 1/f noise it is 55–143 fm/√Hz at 100 Hz and 0.55–1.4 pm/√Hz at 1 Hz. Integrated from 1 Hz, it is 1.2–3.1 pm rms to 100 Hz, 1.5–3.8 pm to 1 kHz and 1.8–4.3 pm to 1 MHz, of which the white noise alone gives 0.27 pm to 1 kHz and 0.91 pm to 1 MHz (Table 30, Figure 37b). The transistors' 1/f noise therefore sets the position noise of a slow stage, just as it sets the voltage noise below the corners of 4–28 kHz above. The stack's own thermomechanical noise, through $R_m$, is 0.004 fm/√Hz, more than three orders of magnitude below the white noise, and the resistors' excess noise has less than 1 % of the transistors' 1/f power.

*Table 30. Position noise of Thorlabs' PC4QM stack driven by design A at +50 V through $R_S$ = 47 Ω, from Eq. (83) with $d$ = 60.7 nm/V (`scripts/positioning_noise.py`): the rms voltage at $C_m$ and the rms displacement, integrated from 1 Hz, white only and with the transistors' 1/f noise for the two slopes of Eq. (77). The displacements are upper estimates: at the +50 V bias the small-signal slope lies between the data sheet's reversal slopes of about 33 and 60 nm/V (Eq. (82)), which puts the true values at 0.54 to 1.0 times these.*

| Band | Voltage at $C_m$, white | With 1/f, $\gamma$ = 1 | With 1/f, $\gamma$ = 1.83 | Displacement, white | With 1/f, $\gamma$ = 1 | With 1/f, $\gamma$ = 1.83 |
|---|---|---|---|---|---|---|
| 1 Hz to 100 Hz | 1.42 µV | 19.4 µV | 50.4 µV | 0.09 pm | 1.18 pm | 3.06 pm |
| 1 Hz to 1 kHz | 4.48 µV | 24.1 µV | 61.8 µV | 0.27 pm | 1.46 pm | 3.75 pm |
| 1 Hz to 10 kHz | 10.8 µV | 28.4 µV | 69.0 µV | 0.65 pm | 1.72 pm | 4.19 pm |
| 1 Hz to 1 MHz | 15.0 µV | 30.4 µV | 70.4 µV | 0.91 pm | 1.84 pm | 4.27 pm |

![Figure 37](figures/fig32_positioning_noise.png)

*Figure 37. Position noise of Thorlabs' PC4QM stack driven by design A at +50 V through $R_S$ = 47 Ω, with the data sheet's 60.7 nm/V, an upper estimate of the small-signal coefficient (Eq. (82)) (`scripts/positioning_noise.py`). (a) The displacement noise density from Eq. (83): ngspice's white noise at $C_m$ (dashed), the same with the transistors' 1/f noise for the two slopes of Eq. (77), and the stack's own thermomechanical noise through $R_m$ (dotted). The vertical line marks $1/(2\pi R_S C_T)$ = 5.2 kHz; the peak near 170 kHz is the stack's mechanical resonance with its terminals driven through 47 Ω. (b) The rms displacement integrated from 1 Hz up to the frequency on the axis.*

The amplifier alone thus moves a 9.1 µm stack by 1.0–4.3 pm rms between 1 Hz and 1 MHz, 1–5 × 10⁻⁷ of its stroke, depending on the slope of the 1/f noise and on the small-signal coefficient. A source at the input with a white density $e_{\mathrm{src}}$ adds $40\,e_{\mathrm{src}}\,d$ to the white floor; 10 nV/√Hz would add 24 fm/√Hz, nearly three times the amplifier's 8.7 fm/√Hz. In practice, therefore, the source that commands the stage, with its own 1/f noise, usually sets the floor, together with the ground and mains pickup of the wiring, which no model here includes.

**What would lower the noise.** The budget points to the following levers, in the order of their share.
- *Collector loads, 28 %.* Their noise referred to the input is $\sqrt{4kT/R_C}\,(r_e + R_E)$ per half, so a larger $R_C$ lowers it in proportion to $1/\sqrt{R_C}$, but $R_C$ also sets the drive to the voltage amplifier (Eq. (19)).
- *Voltage amplifier, 19 %, and tail sources, 15 %.* A current-mirror load in place of the single-ended pick-off would cancel the tail's noise, both white and 1/f, because it splits equally between the pair's transistors; it changes the front end, however. A larger $R_T$ with more headroom on the reference lowers the tail's white noise.
- *Emitter resistors, 13 %, and feedback network, 12 %.* Both are thermal noise, $4kTR_E$ and $4kT(R_F \parallel R_G)$. A smaller $R_E$ raises the transconductance and changes the compensation (Section 3.5); a smaller $R_F$ and $R_G$ costs power, since $R_F$ already dissipates 2.4 W with the output at 100 V.
- *1/f noise.* The 2N3904s set most of it, their data sheet's flicker being nine times the 2N3906's at 1 mA. An NPN type with a lower published flicker would lower the corner, and the mirror load mentioned above would remove the tail's share.

### 5.17 The reference layout on a four-layer board

Section 5.15 found that the traces without a return plane beneath them hold 18–30 nH of the drivers' links and the output branches, because they run in the strip below the pins, where the bottom layer carries the rails and the rows instead of the pour. A four-layer board puts a ground plane beneath every trace. This section quantifies that alternative for the placement and routing of Section 5.15, unchanged, on the four-layer stack-ups that a low-cost prototype fabricator builds as standard. It assigns each layer its job, extends the closed form of Section 5.15 to two planes and checks it against FastHenry. It then weighs the inductance that the planes remove against the capacitance that they add, which the high-impedance node, the drivers' emitters and outi all feel. The geometry is the model of Section 5.15 with the board given as a four-layer stack (`Board4` in `parasitics/packages.py`), and the closed form runs as `scripts/inductance_breakdown.py four`.

**The stack-ups on offer.** JLCPCB publishes its four-layer stack-ups with the dielectric constants of its prepregs and core (stack-up page, read on 8 November 2026, copied to `refs/pcb_rules/`). For a 1.6 mm board with 1 oz outer and 0.5 oz inner copper, four of them have a single prepreg sheet between each outer layer and the plane beneath it, and Table 31 lists them. JLCPCB builds JLC04161H-7628, the one with the thickest prepreg, when no impedance control is ordered. The other three put a thinner prepreg over a thicker core, so that the board stays near 1.6 mm.

*Table 31. JLCPCB's four-layer stack-ups of 1.6 mm with one prepreg sheet per side (stack-up page, read on 8 November 2026). All four have 35 µm outer copper, 15.2 µm inner copper and a core of dielectric constant 4.6. The total includes the copper.*

| Stack-up | Prepreg, thickness, $\varepsilon_r$ | Core | Total |
|---|---|---|---|
| JLC04161H-7628 (built when no impedance control is ordered) | 7628, 0.2104 mm, 4.4 | 1.065 mm | 1.59 mm |
| JLC04161H-2116 | 2116, 0.1164 mm, 4.16 | 1.265 mm | 1.60 mm |
| JLC04161H-3313 | 3313, 0.0994 mm, 4.1 | 1.265 mm | 1.56 mm |
| JLC04161H-1080 | 1080, 0.0764 mm, 3.91 | 1.265 mm | 1.52 mm |

**Which layer carries what.** Figure 38a shows the assignment on the 7628 stack-up.
- *L1* carries everything that the top layer of Section 5.15 carries: the parts, the signal traces, the node and the decoupling capacitor at every collector. Each trace then has its return in L2, one prepreg sheet beneath it.
- *L2* is a ground plane under the whole stage, without a cut. Every ground via of the two-layer layout ends in it, so each decoupling capacitor's loop closes through 0.21 mm of prepreg instead of through the pour 1.5 mm away.
- *L3* is a second ground plane and the return for what L4 carries. Because L2 and L3 are the same net, a signal that passes from L1 to L4 moves its return from one plane to the other, and a ground via beside the signal via carries that return across the core (Eq. (86) below). Every via and lead that is not ground passes L2 and L3 through a clearance hole, 1.2 mm across for a via, 1.4–2.0 mm for the leads of the parts on the heat sink and 1.9 mm for the output connector's centre pin.
- *L4* carries what the bottom layer of Section 5.15 carries below the row of pins: the rails as 4.7 mm strips under the heat sink, the DC rows C0–C2 of QB and QC, the outi row O, and row D with d1 and d2. The pour from $y$ = 9 mm stays as a third ground layer.

No layer is given to the rails. A rail plane at ±120 V would have to be split into a positive and a negative half, and every trace crossing the split would lose its return there. It would not lower any critical inductance either, because the collectors' loops close through the decoupling capacitors and their ground vias (Table 27), not through the rails beyond them. The rails and outi's row O on L4 face L3 across one prepreg sheet, which therefore holds up to 120 V: a field of 0.57 kV/mm across the 0.2104 mm of 7628 and 1.6 kV/mm across the 0.0764 mm of 1080. The prepreg's voltage rating should be confirmed with the fabricator before the rails are routed there.

**Extending the closed form to two planes.** Section 5.15's method carries over with three changes, and a fourth point checks one of its assumptions.

*Two image planes.* A piece on the L1 side is mirrored in L2's upper surface, and a piece on the L4 side in L3's lower surface, as the pour mirrors it in Eq. (70). A horizontal piece gets an opposite image, and a vertical piece an image in the same direction, which adds to it. A lead standing 4 mm above L2 therefore gains inductance from the plane, while each trace loses most of its own. Pieces on opposite sides of the planes get no mutual term, because the planes screen them from each other (Eq. (85)).

*Strips close to their plane.* Eq. (70) places the image on the piece's axis, and that fails where the height above the plane is small against the width. Under a 0.8 mm trace on the 7628 board the image lies 0.42 mm away, closer than the strip is wide, and the filament formula takes away nearly the whole self term. The extended form splits a horizontal piece into $n$ parallel filaments across its width and averages the mutual inductance $M$ of Eq. (70) over every pair of a filament and an image filament:

$$
L_{ii}' = L_{ii} - \frac{1}{n^2}\sum_{a=1}^{n}\sum_{b=1}^{n} M\!\left(l,\ \sqrt{(y_a - y_b)^2 + 4h^2}\right) , \qquad y_a = \left(\frac{a - 1/2}{n} - \frac{1}{2}\right) w ,
\tag{84}
$$

where $l$ and $w$ are the strip's length and width, $n = \lceil 2w/h \rceil$ limited to 4–24, and $h$ is the distance from the strip's lower face to the plane's surface, because at high frequency a thin trace carries its current on the face towards the plane. The mutual terms between two strips are averaged over their filaments in the same way, and thick pieces are split through their thickness as well. Eq. (84) describes perfectly conducting surfaces; at a finite frequency the current penetrates about one skin depth into the trace and into the plane, which the checks below quantify. For a long trace 0.8 mm wide over L2 of the 7628 board, with $h$ = 0.2104 mm, Eq. (84) gives 0.2015 nH/mm, against 0.1917 nH/mm from Hammerstad and Jensen's formulas, 5.1 % more. For the four stack-ups and widths from 0.4 mm to 1.5 mm, the two differ by −4.3 % to +6.4 % (`inductance_breakdown.py four` prints the comparison).

*Screening by the inner planes.* The inner copper is 15.2 µm thick, less than copper's skin depth at the loop's crossover, which is 25 µm at 7 MHz, so it must be shown that the plane still acts as a mirror there. A sheet of conductance $\sigma t$ carries the fraction $\mathrm{j}\omega\mu_0\sigma t/(2k + \mathrm{j}\omega\mu_0\sigma t)$ of the full image current for a field that varies as $e^{-k|z|}$ across it. This follows from the sheet current $\sigma t E = -\mathrm{j}\omega\sigma t A$, which makes $\partial A/\partial z$ jump by $\mathrm{j}\omega\mu_0\sigma t A$ across the sheet, where $A$ is the vector potential along the current. The field of a current at height $h$ above the sheet has $k \approx 1/h$, so the image approaches its full strength above

$$
f_s = \frac{1}{\pi \mu_0 \sigma t h}
\tag{85}
$$

and has the fraction $f/\sqrt{f^2 + f_s^2}$ of it at frequency $f$. With $\sigma$ = 58 MS/m, $t$ = 15.2 µm and $h$ = 0.2104 mm, $f_s = 1/(\pi \times 4\pi\times10^{-7}\ \mathrm{H/m} \times 5.8\times10^{7}\ \mathrm{S/m} \times 15.2\times10^{-6}\ \mathrm{m} \times 2.104\times10^{-4}\ \mathrm{m})$ = 1.37 MHz. At the 7.2 MHz crossover, L2 of the 7628 board therefore provides 98 % of the image, and at the frequencies of the drivers' local oscillations, 80 MHz to 1 GHz (Table 26), all of it. With the 1080 prepreg, $f_s$ = 3.76 MHz, and the image at the crossover has 89 % of its strength. The field that reaches the far side of a plane is reduced by about $f_s/f$, and behind both planes by about its square, so pieces on L1 and L4 couple by a few per cent at the crossover and not at all at the frequencies of local oscillation.

*The return across the core.* Where a signal via passes from L1 to L4, its return passes from L2 to L3 through the nearest ground via. Between two parallel planes, the field of the two vias is the same at every height, because each plane mirrors it, so the pair acts as a two-wire line of length $d$ shorted by the planes:

$$
L_t = \frac{\mu_0}{\pi}\, d \ln\frac{s}{r} ,
\tag{86}
$$

where $d$ is the distance between the planes' outer surfaces, $r$ the via's radius and $s$ the distance between the two vias' centres. The model places the ground via with its pad 0.2 mm from the signal via's pad, so $s$ = 0.4 + 0.2 + 0.4 = 1.0 mm for two standard vias. With $r$ = 0.2125 mm, the 0.4 mm hole plus half of the 25 µm plating, and $d$ = 1.065 + 2 × 0.0152 = 1.095 mm on the 7628 board, $L_t$ = 0.4 nH/mm × 1.095 mm × ln(1.0/0.2125) = 0.68 nH per crossing, and 0.80 nH on the boards with the 1.265 mm core. The leads of the parts on the heat sink cross the planes in the same way, with their own radii and pads.

*Capacitance.* A trace over its plane has the capacitance per unit length that follows from Hammerstad and Jensen's impedance and effective permittivity at height $h$ with the prepreg's $\varepsilon_r$, and a pad counts as a parallel-plate capacitor without fringing:

$$
C' = \frac{\sqrt{\varepsilon_{\mathrm{eff}}}}{c_0 Z_0} , \qquad C_{\mathrm{pad}} = \frac{\varepsilon_0 \varepsilon_r A}{h} ,
\tag{87}
$$

where $Z_0$ and $\varepsilon_{\mathrm{eff}}$ are the trace's characteristic impedance and effective permittivity, $c_0$ the speed of light and $A$ the pad's area. On the two-layer board, copper without the pour beneath it is counted as if the pour were there, which gives an upper bound. These capacitances are closed-form estimates; no field solver has been run on them.

**The checks against FastHenry.** Three kinds of check were run with FastHenry at 100 MHz, with filaments for the skin effect and the planes meshed at a node spacing near the prepreg's thickness. Table 32 lists the results.
- *Small structures whose current returns through the planes*, as the closed form assumes (`scripts/four_layer_checks.py`). Structure A is a plane transition: a 6 mm trace 0.8 mm wide on L1, a via through clearance holes in L2 and L3 down to L4, a 6 mm trace on L4 and a via from its far end up to L3. The return flows back in L3 to a ground via at distance $s$ from the signal via, up through it to L2, and back in L2 to the port, which spans the gap between the start of the L1 trace and L2 beneath it. Structure B is a lead loop standing on L2: a 3 mm trace on L1, a lead 4 mm up, a bar of 2.29 mm, a lead down, a 3 mm trace and a via into L2. Structure C is a microstrip stub, a 12 mm trace on L1 that ends in a via into L2.
- *Whole loops of the layout closed through the planes* (`scripts/loop_fasthenry.py`). The NPN driver's input loop runs from the VAS tap along the base circuit to the driver's die, through a 0.6 mm link that stands for the base-emitter junction, down the emitter's bond wire, post and lead, and through a 1.6 mm trace to a ground via; the port spans the gap from the VAS tap to L2. It is the base circuit of Eq. (63) with the emitter grounded at its pin. Each half's output loop runs from the decoupling capacitor's ground via through the capacitor, the collector's path and the die, through a link from collector to emitter, along the emitter's path through $R_O$, the plane transition and row O to the star, and through a 1 mm stub on L4, where the port spans the gap to L3. The return runs in the planes and passes between them through the ground via beside each signal via. The closed form is summed over the same pieces, the links, stub and ground via included.
- *Single branches with one port across them* (`scripts/branch_fasthenry.py`), with the planes, or the two-layer board's pour, as patches that reach 6 mm beyond the branch (30 mm for the two-layer driver base) and a ground via beside each signal via. The planes then carry only the currents that the branch induces in them.

*Table 32. The closed form (Eqs. (69), (70) and (84)–(86)) against FastHenry at 100 MHz. The node spacing is that of the planes in FastHenry; at the transition A, FastHenry gives 3.319 nH, 3.305 nH and 3.304 nH at 0.21 mm, 0.15 mm and 0.10 mm on the 7628 board and 2.261 nH and 2.257 nH at 0.15 mm and 0.10 mm on the 1080 board, and at the stub C on the 1080 board 1.206 nH and 1.211 nH at 0.15 mm and 0.10 mm. The two-layer board's pour is meshed at 1.5 mm.*

| Structure, loop or branch | Board | Node spacing | FastHenry | Closed form | Closed form against FastHenry |
|---|---|---|---|---|---|
| *Return through the planes* | | | | | |
| A, plane transition, $s$ = 1.0 mm | 7628 | 0.10 mm | 3.304 nH | 3.125 nH | −5.4 % |
| A, $s$ = 1.0 mm, planes without clearance holes | 7628 | 0.15 mm | 3.176 nH | 3.125 nH | −1.6 % |
| A, $s$ = 2.0 mm | 7628 | 0.21 mm | 3.603 nH | 3.429 nH | −4.8 % |
| B, lead loop on L2 | 7628 | 0.21 mm | 4.461 nH | 4.894 nH | +9.7 % |
| C, microstrip stub | 7628 | 0.21 mm | 2.425 nH | 2.413 nH | −0.5 % |
| A, $s$ = 1.0 mm | 1080 | 0.10 mm | 2.257 nH | 1.863 nH | −17.5 % |
| A, $s$ = 1.0 mm, planes without clearance holes | 1080 | 0.15 mm | 2.066 nH | 1.863 nH | −9.8 % |
| A, $s$ = 2.0 mm | 1080 | 0.15 mm | 2.588 nH | 2.222 nH | −14.1 % |
| B, lead loop on L2 | 1080 | 0.15 mm | 3.880 nH | 4.266 nH | +9.9 % |
| C, microstrip stub | 1080 | 0.10 mm | 1.211 nH | 1.055 nH | −12.9 % |
| The NPN driver's input loop | 7628 | 0.21 mm | 19.17 nH | 19.91 nH | +3.9 % |
| Output loop, NPN half | 7628 | 0.21 mm | 14.84 nH | 16.34 nH | +10.1 % |
| Output loop, PNP half | 7628 | 0.21 mm | 14.86 nH | 16.34 nH | +10.0 % |
| *One port across the branch, planes carrying induced currents only* | | | | | |
| Driver base, from the VAS tap | 7628 | 0.21 mm | 20.67 nH | 14.19 nH | −31.4 % |
| $C_B$ to the driver's base | 7628 | 0.21 mm | 23.11 nH | 16.77 nH | −27.4 % |
| Driver's emitter to the output base | 7628 | 0.21 mm | 23.79 nH | 21.64 nH | −9.0 % |
| Output emitter to the star, NPN | 7628 | 0.21 mm | 20.60 nH | 14.15 nH | −31.3 % |
| Output emitter to the star, PNP | 7628 | 0.21 mm | 28.06 nH | 14.15 nH | −49.6 % |
| Output collector to its decoupling | 7628 | 0.21 mm | 6.84 nH | 6.81 nH | −0.4 % |
| Driver base, from the VAS tap | two layers | 1.5 mm | 25.29 nH | 22.84 nH | −9.7 % |
| Driver's emitter to the output base | two layers | 1.5 mm | 32.28 nH | 34.24 nH | +6.1 % |
| Output emitter to the star, NPN | two layers | 1.5 mm | 30.36 nH | 32.27 nH | +6.3 % |
| Output collector to its decoupling | two layers | 1.5 mm | 8.38 nH | 9.44 nH | +12.7 % |

Table 32 holds four results.
- *The method holds where the current returns through the planes.* On the 7628 board, the closed form lies within −5.4 % to +9.7 % of FastHenry on the structures A–C and within +3.9 % to +10.1 % on the layout's loops closed through the planes: 19.17 nH against 19.91 nH for the driver's input loop, and 14.84 nH and 14.86 nH against 16.34 nH for the two halves' output loops, which FastHenry thus finds equal within 0.02 nH, as the closed form does. The transition's shortfall comes from the clearance holes: without them, FastHenry comes within 1.6 % of the closed form, so the holes add 0.13 nH per crossing (3.305 nH against 3.176 nH at 0.15 mm), which Eq. (86) leaves out.
- *On the thinnest prepreg, the closed form falls short.* On the 1080 board it lies 13 % below FastHenry on the stub and 18 % below on the transition, with the planes' node spacing refined to 0.10 mm. Two effects add up. The clearance holes add 0.20 nH per crossing (2.261 nH against 2.066 nH at 0.15 mm). And Eq. (84) puts the current on the facing surfaces, whereas at 100 MHz it penetrates about one skin depth, $\delta$ = 6.6 µm, into the trace and into the plane, which adds roughly $\delta/h$ to a trace's inductance: 3 % over the 0.2104 mm of 7628 and 9 % over the 0.0764 mm of 1080. The stub shows this effect alone. FastHenry gives 2.425 nH and 1.211 nH, against 2.30 nH and 1.08 nH from Hammerstad and Jensen for its trace, which, like Eq. (84), is the limit of perfectly conducting surfaces. The thin prepregs therefore gain even less than Table 33 shows.
- *The return's path decides.* With one port across a branch, the planes carry only induced currents, which must close within the planes, and they recover only part of the image's benefit. On the 7628 board, FastHenry then gives 20.7 nH for the driver base, 23.1 nH for the link through $C_B$, 23.8 nH for the driver's link, and 20.6 nH and 28.1 nH for the two halves' output branches, against the closed form's 14.2 nH, 16.8 nH, 21.6 nH and 14.2 nH. These values are what a branch holds when its return does not flow in the planes beneath it. The closed form's values hold when each loop's ground connections sit at the ends of its branches and the return flows in the planes between them, as in the closed loops above: CC1 and CC2 at the node, the decoupling capacitor's ground via at each collector, and the output connector's shell in front of $R_S$. Keeping those ground connections at the branches' ends is therefore part of the four-layer design.
- *On two layers the closed form holds where the pour plays no part.* For the two-layer branches that run without the pour beneath them, the closed form lies 6–13 % above FastHenry, the uniform current's excess that Section 5.15 expected. For the driver base, which leaves the pour at $y$ = 9 mm, the floating pour gives 2.5 nH more than the closed form (25.29 nH against 22.84 nH), while in free space the two agree within 0.4 % (28.41 nH against 28.30 nH at 1 kHz).

**What the planes remove.** Table 33 gives the critical branches on the two-layer board and on the four stack-ups, and Table 34 breaks the 7628 board's branches down as Table 27 does for the two-layer board. Figure 38b shows the totals.

*Table 33. The critical branches in nanohenries on the two-layer board and on the four stack-ups of Table 31, same placement and routing, from Eq. (69) with Eqs. (84)–(86) (`scripts/inductance_breakdown.py four`). The last column is the 7628 board with the planes cut out beneath the node's copper, which changes only the branches through bp and bn. Where the halves differ, the entry gives NPN / PNP.*

| Branch | Two layers | 7628 | 2116 | 3313 | 1080 | 7628, cut out under the node |
|---|---|---|---|---|---|---|
| Driver base, from the VAS tap to the die | 22.84 | 14.19 | 12.72 | 12.40 | 11.93 | 20.10 |
| $C_B$ to the driver's die base | 29.53 / 29.75 | 16.77 | 14.35 / 14.36 | 13.83 | 13.07 | 26.53 / 26.54 |
| Driver's die emitter to the output transistor's die base | 34.24 | 21.64 / 21.66 | 20.02 / 20.04 | 19.62 / 19.64 | 19.04 / 19.06 | 21.64 / 21.66 |
| Output transistor's die emitter to the outi star | 32.27 / 41.53 | 14.15 | 12.01 | 11.54 | 10.85 | 14.15 |
| Output transistor's die collector to its decoupling via | 9.44 | 6.81 | 6.57 | 6.53 | 6.46 | 6.81 |
| Driver's die collector to its decoupling via | 10.03 | 7.26 | 7.00 | 6.95 | 6.87 | 7.26 |
| $R_O$ between the limiter's taps | 2.68 | 1.35 | 1.28 | 1.27 | 1.25 | 1.35 |
| Outi star to $R_S$'s outi lead (shared) | 3.58 | 1.75 | 1.46 | 1.38 | 1.25 | 1.75 |

*Table 34. Breakdown of the 7628 board's critical branches in nanohenries, grouped as in Table 27 (`scripts/inductance_breakdown.py four`). "Plane transition" is Eq. (86), and "Parts" is the part's own current path: the stopper in the base branches, $R_O$ in the output branch and the decoupling capacitor in the collector branches. The PNP half's entries agree within 0.02 nH.*

| Branch | Inside the package | Lead, body to board | Via or through-hole | Plane transition | Trace over L2 | Trace over L3 | Parts | Total |
|---|---|---|---|---|---|---|---|---|
| Driver base, from the VAS tap to the die | 6.36 | 3.12 | — | — | 4.05 | — | 0.66 | 14.19 |
| $C_B$ to the driver's die base | 6.36 | 3.12 | — | — | 6.63 | — | 0.66 | 16.77 |
| Driver's die emitter to the output transistor's die base | 9.33 | 5.18 | 0.24 | 1.36 | 1.78 | 3.08 | 0.67 | 21.64 |
| Output transistor's die emitter to the outi star | 3.66 | 2.76 | 0.14 | 0.68 | 0.61 | 5.05 | 1.25 | 14.15 |
| Output transistor's die collector to its decoupling via | 2.82 | 2.66 | 0.10 | — | 0.48 | — | 0.74 | 6.81 |
| Driver's die collector to its decoupling via | 3.18 | 2.69 | 0.10 | — | 0.54 | — | 0.74 | 7.26 |

![Figure 38](figures/fig23_four_layer.png){.tall}

*Figure 38. The reference layout on a four-layer board (`scripts/make_four_layer_figure.py`). (a) The 7628 stack-up of Table 31 in cross-section, with the dielectrics to scale and the copper drawn six times thicker, and what each layer carries. (b) The critical branches of Table 33 on the two-layer board and on the four stack-ups, NPN half unless marked; the hatched bars are the 7628 board with the planes cut out beneath the node. (c) The capacitance of the main nets to ground (Table 35, Eq. (87)), with the same hatched variant for the node bp and bn, and the 56 pF at outi at which the output transistors' input resistance turns negative with a large load (Eqs. (35) and (62)).*

The breakdown gives the following picture.
- *Every branch falls*, by 28 % (the collectors) to 66 % (the PNP half's output branch). The driver base falls from 22.8 nH to 14.2 nH, the link through $C_B$ from 29.5 nH to 16.8 nH, the drivers' links from 34.2 nH to 21.6 nH, the output branches from 32.3 nH and 41.5 nH to 14.2 nH, the collectors from 9.4 nH to 6.8 nH, the sense loop from 2.7 nH to 1.35 nH and the trace from the star to $R_S$ from 3.6 nH to 1.75 nH.
- *The traces lose about two thirds*, more than the half that Section 5.15 expected. In the driver's base circuit, the traces' 12.9 nH on two layers (4.1 nH without the pour and 8.8 nH over it, Table 27) become 4.05 nH over L2. In the output branch, the traces hold 5.7 nH instead of 25.6 nH and 30.5 nH, and the plane transition adds 0.7 nH.
- *The halves become equal.* The output branches hold 14.15 nH in both halves. On two layers the PNP half held 9.3 nH more, through the mutual inductance between $R_{O2}$ and row O, which carry the current in the same direction there (Section 5.15). On four layers they lie on opposite sides of the planes, which screen them from each other (Eq. (85)), and each piece couples mainly to its own image. FastHenry confirms the equality on the closed output loops, 14.84 nH and 14.86 nH (Table 32).
- *The packages set the floor.* In the driver's base circuit, the package's inside and its lead hold 9.5 nH of the 14.2 nH, two thirds. The plane even adds 0.9 nH to them, because a vertical piece's image adds to it: the lead from body to board rises from 2.47 nH to 3.12 nH and the package's inside from 6.09 nH to 6.36 nH. The floor lies above the 6.4 nH at which the KSC3503's half meets the oscillation condition without load (Eq. (64)), so the base stopper remains necessary on four layers.
- *Thinner prepregs gain little.* From 7628 to 1080, the driver base falls by another 2.3 nH, to 11.9 nH, and the output branch by another 3.3 nH, to 10.9 nH. The traces' share is already small on the 7628 board, and the thinner prepregs come with the thicker core, which lengthens every plane transition from 0.68 nH to 0.80 nH (Eq. (86)).
- *The collectors stay inductive.* At 300 MHz, the collectors' 6.8 nH is still 12.8 Ω, against 18 Ω on two layers, so Section 5.14's caveat that the collectors are not AC grounds where the drivers would oscillate still holds.

**What the planes add.** A plane one prepreg sheet away multiplies the capacitance of every trace and pad to ground: for the main nets of Figure 38c, by 3.1–3.9 times on the 7628 board and by 6.2–8.4 times on the 1080 board, and for the drivers' base pins, which are mostly pads, by 5.6 and 13 times, against the two-layer board's upper bounds. Three places in the circuit feel it.

The first is the node. The capacitance of its copper adds to the node's capacitance of Eq. (31):

$$
C_{\mathrm{node}} = C_{C1} + C_{C2} + C_{\mu,11} + C_{\mu,12} + C_{\mu,13} + C_{\mu,14} + C_{bp} + C_{bn} + C_{b13} + C_{b14} ,
\tag{88}
$$

where $C_{bp}$ and $C_{bn}$ are the capacitances of bp's and bn's copper to ground from Eq. (87), and $C_{b13}$ and $C_{b14}$ those of the drivers' base pins behind their stoppers, which a stopper of a few tens of ohms does not separate from the node at the crossover. On two layers they come to 9.4 pF, an upper bound, of which 0.4 pF are the base pins, and on the 7628 board to 30.6 pF. Even with CC1 and CC2 removed, the 7628 board then gives $C_{\mathrm{node}}$ = 7.43 pF + 30.61 pF = 38.0 pF, and by Eq. (23) the slew rate falls to 2278 V/µs × 13.43/38.04 = 804 V/µs, below the 1257 V/µs that a full-power 2 MHz sine needs (Eq. (1)). On the thinner prepregs, the node's copper holds 47–63 pF and the slew rate falls to 433–566 V/µs. A four-layer board with the planes beneath the node therefore cannot meet the specification. Cutting the planes out beneath the node's copper, L2 under its traces and pads on L1 and L3 above its rows C0 and C2 on L4, leaves the far plane across the core as the reference. The node's copper then holds 12.6 pF on the 7628 board: 6.3 pF for bp, 4.2 pF for bn and 2.1 pF for the drivers' base pins, over which the planes remain. With CC1 = CC2 = 0, $C_{\mathrm{node}}$ = 20.0 pF, the slew rate is 1531 V/µs, and the loop gain at 2 MHz is 2.6 instead of 3.9 (scaled as in Table F). Extending the cut-out beneath the base pins leaves them 0.46 pF and lowers $C_{\mathrm{node}}$ to 18.3 pF, for 0.3 nH more in each driver's base circuit. The cut-out costs inductance where it matters most: the driver base rises from 14.2 nH to 20.1 nH and the link through $C_B$ from 16.8 nH to 26.5 nH, although both stay below the two-layer board's 22.8 nH and 29.5 nH. The closed form takes the cut-out to be wide enough that L2's edges do not matter. A two-dimensional field solution (Table 39) puts that width at about 3 mm for the node's traces of 0.4–0.8 mm, a clearance of 1.1–1.3 mm on either side, of the order of the distance to the far plane, and there confirms the closed form as an upper bound within 4 %.

The two-layer board shares the problem. Its estimated 9.4 pF already exceeds the 6 pF of CC1 and CC2. With both capacitors kept, $C_{\mathrm{node}}$ would be 22.8 pF and the slew rate 1342 V/µs; with both removed, 16.8 pF and 1821 V/µs, with a loop gain at 2 MHz of 3.1. On either board, the copper takes over the role of CC1 and CC2, which become trims, to be fitted only if the built board's margin calls for them. The simulation below finds margins above 61° without them on every board (Table 36), and every millimetre of node copper that the layout saves raises the slew rate.

The second place is the drivers' emitters. The copper of d1 and d2, together with the output transistors' base pins behind their stoppers (b15, b16), adds to the capacitance that the drivers' emitters drive, Eq. (35):

$$
C_{\mathrm{eq}} \approx C_{\mu,15} + C_{\mu,16} + C_{d1} + C_{d2} + C_{b15} + C_{b16} + \frac{1}{2\pi f_{T,\mathrm{out}} R_S} \cdot \frac{R_S}{R_S + X_L} .
\tag{89}
$$

These nets hold 7.6 pF on two layers and 28.0 pF on the 7628 board, against the 62.5 pF of the output transistors' collector-base capacitances. On the 7628 board with the cut-out and CC1 = CC2 = 0, the node's larger capacitance more than offsets them in Eq. (36): $f_{os}$ = 153.7 MHz × 19.985/90.475 = 34.0 MHz without load and 153.7 MHz × 19.985/143.93 = 21.3 MHz with 10 nF, against the design's 33.1 MHz and 17.8 MHz. Because the larger node capacitance also lowers the crossover, to 5.1 MHz and 4.8 MHz, the output stage's lag at the crossover falls from 12.9° and 22.0° to 8.5° and 12.8°, and the phase margin rises (Table 36). The planes also lower the drivers' links from 34.2 nH to 21.6 nH, which Eq. (64) counts as protection of the drivers. With the boards' capacitances and CC1 = CC2 = 0, the ratio $C_E/C_n'$ of Eq. (64) falls by at most 17 % from its design value, 5.9 for the NPN half and 6.9 for the PNP half: to 5.1 and 6.0 on the 7628 board with the cut-out and to 4.9 and 5.8 on two layers, with the drivers' base pins counted in $C_n'$, which bounds the ratio from below. A stopper of a few tens of ohms therefore keeps the drivers' threshold at hundreds of nanohenries (Table 26).

The third place is outi. Its copper holds 5.8 pF on two layers and 22.4 pF on the 7628 board, against the 56 pF at which the output transistors' input resistance turns negative with a large load (Eqs. (35) and (62)). By Eq. (62) without $r_b$, the pair's input resistance with a large load is +19.6 Ω at 100 MHz and +3.5 Ω at 400 MHz on the 7628 board, against +40.9 Ω and +28.7 Ω on two layers. The 1080 board's 48.8 pF would leave only +2.0 Ω and +0.2 Ω.

*Table 35. The boards' capacitance to ground and what it does to design A's loop in closed form (`scripts/four_layer_loop_effects.py`, from the closed-form capacitances of Eq. (87)). Every board column has CC1 = CC2 = 0; the design column is the circuit without board, with CC1 = CC2 = 3 pF. The crossover, the loop gain at 2 MHz and the slew rate scale with $1/C_{\mathrm{node}}$ as in Table F; $f_{os}$ follows from Eq. (36) with $C_{\mathrm{eq}}$ from Eq. (89), and the output stage's lag is $\arctan(f_c/f_{os})$, which reproduces Table E's 12.9° and 22.1° for the design within 0.1°. The output pair's input resistance is Eq. (62) without $r_b$, with $R_S$ = 47 Ω and $f_{T,\mathrm{out}}$ = 60.5 MHz; the design column uses the 15 pF at outi of Section 5.14. Table 36 compares the slew rate and the loop gain with the simulation.*

| Quantity | Design, no board | Two layers | 7628 | 7628, cut out | 2116, cut out | 3313, cut out | 1080, cut out |
|---|---|---|---|---|---|---|---|
| Node's traces and pads, $C_{bp} + C_{bn}$ | — | 9.0 pF | 28.5 pF | 10.4 pF | 10.1 pF | 10.2 pF | 10.2 pF |
| Drivers' base pins, $C_{b13} + C_{b14}$ | — | 0.4 pF | 2.1 pF | 2.1 pF | 3.5 pF | 4.0 pF | 5.0 pF |
| $C_{\mathrm{node}}$, Eq. (88) | 13.4 pF | 16.8 pF | 38.0 pF | 20.0 pF | 21.0 pF | 21.6 pF | 22.6 pF |
| Slew rate, Eq. (23) | 2278 V/µs | 1821 V/µs | 804 V/µs | 1531 V/µs | 1454 V/µs | 1415 V/µs | 1353 V/µs |
| Loop gain at 2 MHz, no load | 3.9 | 3.1 | 1.4 | 2.6 | 2.5 | 2.4 | 2.3 |
| Drivers' emitters, $C_{d1} + C_{d2} + C_{b15} + C_{b16}$ | — | 7.6 pF | 28.0 pF | 28.0 pF | 43.7 pF | 49.5 pF | 59.9 pF |
| $f_{os}$, no load / 10 nF, Eq. (36) | 33.1 / 17.8 MHz | 36.8 / 20.9 MHz | 64.6 / 40.6 MHz | 34.0 / 21.3 MHz | 30.5 / 20.3 MHz | 29.7 / 20.1 MHz | 28.4 / 19.8 MHz |
| Output stage's lag, no load / 10 nF | 12.9° / 22.0° | 9.4° / 15.4° | 2.4° / 3.6° | 8.5° / 12.8° | 9.0° / 12.8° | 9.0° / 12.6° | 9.0° / 12.2° |
| outi's copper | 15 pF (assumed) | 5.8 pF | 22.4 pF | 22.4 pF | 35.4 pF | 40.2 pF | 48.8 pF |
| Output pair's input resistance, 100 / 400 MHz, large load | +28.8 / +8.3 Ω | +40.9 / +28.7 Ω | +19.6 / +3.5 Ω | +19.6 / +3.5 Ω | +8.3 / +0.9 Ω | +5.5 / +0.6 Ω | +2.0 / +0.2 Ω |

**Design A with the boards' capacitance, simulated.** Table 35 scales the design's figures with $1/C_{\mathrm{node}}$ and charges the output stage through Eq. (36). To check both, the boards' capacitances were added to design A's netlist as capacitors to ground (`scripts/board_capacitance_sim.py`). bp's copper and the NPN driver's base pin go to bp, bn's copper and the PNP driver's base pin to bn, each driver's emitter net together with its output transistor's base pin (b15, b16) to d1 and d2, the output emitters' copper (e15, e16) to the emitters ahead of $R_O$, and outi's copper to outi. The stoppers are not in the netlist; a picofarad behind a few tens of ohms would add a pole at gigahertz. The netlist holds no lead or trace inductance either, so the runs test the loop, not the followers' local stability, for which Section 5.14 and Table 35's input resistances stand. Each case repeats the runs behind Table 5 with $R_S$ = 47 Ω: the loop gain without load and with 300 pF, 1 nF and 10 nF, the closed-loop response, the ±100 V step and the full-power 2 MHz sine. Table 36 lists the results and Figure 39 plots them against $C_{\mathrm{node}}$.

*Table 36. Design A simulated with the boards' capacitance to ground (`scripts/board_capacitance_sim.py`), with the 47 Ω series resistor, ±120 V rails and the current limiter, as in Table 5. The capacitances are those of Table 35. The slew rate gives both edges of the ±100 V step without load, and $\lvert T(2\ \mathrm{MHz})\rvert$ is the loop gain without load; the closed form of Table 35 follows in brackets. The crossover and the bandwidth are read at the first point of the 50-point-per-decade sweeps where $\lvert T \rvert < 1$ or the gain is 3 dB down, so values 4.7 % apart can stand for the same crossing. The last column gives the full-power 2 MHz sine into 300 pF: the fundamental's amplitude and the THD.*

| Board and compensation | $C_{\mathrm{node}}$, Eq. (88) | Slew rate, ±100 V step, no load | $\lvert T(2\ \mathrm{MHz})\rvert$, no load | Crossover, no load / 10 nF | Phase margin, 0 pF to 10 nF | Small-signal bandwidth, no load / 300 pF | 2 MHz into 300 pF, full input |
|---|---|---|---|---|---|---|---|
| No board (the design), CC1 = CC2 = 3 pF | 13.4 pF | 2252–2272 V/µs (2278) | 3.61 (3.90) | 7.24 / 6.61 MHz | 53.1–61.0° | 13.2 / 11.0 MHz | 98.3 V, 0.48 % |
| Two layers, CC1 = CC2 = 3 pF | 22.8 pF | 1383–1386 V/µs (1342) | 2.16 (2.30) | 4.37 / 4.17 MHz | 71.6–75.2° | 6.0 / 5.5 MHz | 88.7 V, 2.08 % |
| Two layers, CC1 = CC2 = 0 | 16.8 pF | 1833–1843 V/µs (1821) | 2.90 (3.12) | 5.75 / 5.50 MHz | 61.6–68.0° | 9.6 / 8.3 MHz | 95.6 V, 1.45 % |
| 7628, planes beneath the node, CC1 = CC2 = 0 | 38.0 pF | 844–863 V/µs (804) | 1.30 (1.38) | 2.63 / 2.63 MHz | 80.3–81.9° | 3.2 / 3.0 MHz | 69.5 V, 2.33 % |
| 7628, cut out, CC1 = CC2 = 0 | 20.0 pF | 1549–1550 V/µs (1531) | 2.44 (2.62) | 5.01 / 4.57 MHz | 66.7–70.3° | 7.6 / 6.6 MHz | 92.3 V, 1.97 % |
| 7628, cut out, CC1 = CC2 = 3 pF | 26.0 pF | 1213 V/µs (1177) | 1.89 (2.02) | 3.80 / 3.63 MHz | 73.8–76.6° | 5.3 / 4.6 MHz | 84.8 V, 2.22 % |
| 2116, cut out, CC1 = CC2 = 0 | 21.0 pF | 1462–1467 V/µs (1454) | 2.30 (2.49) | 4.57 / 4.37 MHz | 67.1–71.2° | 7.3 / 6.3 MHz | 91.2 V, 2.09 % |
| 3313, cut out, CC1 = CC2 = 0 | 21.6 pF | 1422–1427 V/µs (1415) | 2.24 (2.42) | 4.57 / 4.37 MHz | 67.0–71.0° | 6.9 / 6.0 MHz | 90.5 V, 2.13 % |
| 1080, cut out, CC1 = CC2 = 0 | 22.6 pF | 1356–1363 V/µs (1353) | 2.14 (2.32) | 4.37 / 4.17 MHz | 67.9–71.5° | 6.6 / 5.8 MHz | 89.3 V, 2.20 % |

![Figure 39](figures/fig24_board_capacitance.png)

*Figure 39. Design A simulated with the boards' capacitance (Table 36, `scripts/make_board_capacitance_figure.py`), against the node capacitance of Eq. (88). (a) The slew rate of the ±100 V step without load, both edges, with the closed form of Eq. (23) scaled from the design's 2278 V/µs (dashed) and the 1257 V/µs that a full-power 2 MHz sine needs (Eq. (1)). (b) The lowest phase margin over loads of 0 pF, 300 pF, 1 nF and 10 nF, with the 50° aim. (c) The small-signal bandwidth without load, with benchmark 1's 10 MHz. (d) The THD of the full-power 2 MHz sine into 300 pF. The colours are Figure 38's boards; circles have CC1 = CC2 = 0, squares CC1 = CC2 = 3 pF, and the triangle is the 7628 board with the planes beneath the node.*

The simulation bears out the closed form's scaling:
- *The slew rate follows $1/C_{\mathrm{node}}$.* The simulated steps agree with Eq. (23) within 1.3 % on the two-layer board and on the four boards with the cut-out, all without CC1 and CC2, within 3.3 % where the capacitors are kept, and within 7.3 % on the 7628 board with the planes beneath the node; the simulation is slightly the faster on every board.
- *So does the loop gain at 2 MHz.* The simulated $\lvert T(2\ \mathrm{MHz})\rvert$ lies 5–8 % below the scaled value on every board, as the design's 3.61 lies 7 % below Table F's 3.9, so its ratio to the design's value follows $1/C_{\mathrm{node}}$ within 2.1 %. The crossover follows within the sweep's steps.
- *The margin rises.* On every board the lowest margin over the four loads lies above the design's 53.1°: at 61.6° on two layers without CC1 and CC2, 66.7° on the 7628 board with the cut-out and 67.0–67.9° on the thinner prepregs. The larger node capacitance lowers the crossover faster than the drivers' emitter nets lower $f_{os}$, so the output stage's lag at the crossover falls on every board, as the lags of Table 35 foretell.

What Table 35 does not show is what the lower crossover and slew rate cost:
- *Bandwidth and settling.* The small-signal bandwidth without load falls from 13.2 MHz to 9.6 MHz on two layers without CC1 and CC2 and to 6.6–7.6 MHz on the four-layer boards with the cut-out, below benchmark 1's 10 MHz (Table 5) on every board. The ±100 V step into 300 pF still does not overshoot, but it settles to 1 % in 174 ns on two layers and 208 ns on the 7628 board with the cut-out, against the design's 141 ns.
- *Distortion at full power.* A full-power 2 MHz sine needs 1257 V/µs at its zero crossings (Eq. (1)). The design reaches that with 56 % of its slew rate and distorts by 0.48 % into 300 pF. On two layers without CC1 and CC2 the sine needs 69 % of the slew rate and distorts by 1.45 %; on the 7628 board with the cut-out, 81 % and 1.97 %, with 92.3 V of fundamental instead of 98.3 V; on the thinner prepregs, 86–93 % and 2.1–2.2 %. Keeping CC1 and CC2 on the 7628 board with the cut-out puts the slew rate below the requirement, and with the planes beneath the node the amplifier delivers only 69.5 V of fundamental.

Design A thus keeps its stability on these boards with room to spare, but loses part of what the stability was bought for: the node's copper acts as compensation capacitors that cannot be removed. The next paragraphs explain why each figure falls by as much as it does, show what a different pole arrangement and a larger front end win back and how a prototype can be trimmed, and draw the rules for the layout.

**Why the copper costs so much.** Three mechanisms act at once, and each accounts for part of Table 36.

*The node's copper is long rather than wide.* On the two-layer board, the 9.4 pF of Table 35 are 8.7 pF of trace on about 160 mm of bp and bn (100 mm and 62 mm), 0.3 pF of pads and 0.4 pF of the drivers' base pins (`scripts_archive/node_trace_lengths.py`). The node must reach the VAS taps, CC1 and CC2, $C_B$, the two limiters, the drivers' stoppers and QB, which sits on the heat sink between the output transistors (Section 3.1). QB's collector alone runs about 45 mm back to the NPN driver's stopper and holds 2.2 pF. The limiters' runs hold 1.2 pF and 0.8 pF, $C_B$'s two runs 0.8 pF each, and the runs from the VAS taps to the stoppers 1.1 pF each. Over the pour, 1.53 mm below, a trace holds 44 pF/m at 0.3 mm width and 66 pF/m at 1 mm by Hammerstad and Jensen's formula, so narrowing the traces gains little; only shorter runs, or less ground beneath them, help (below).

*The copper over-compensates the loop.* With $G_m$ unchanged, Eq. (22) lowers the crossover in proportion to $1/C_{\mathrm{node}}$, while Eq. (36) raises the output stage's pole in proportion to $C_{\mathrm{node}}/C_{\mathrm{eq}}$. The ratio $f_{os}/f_c$, which sets the output stage's lag at the crossover, therefore grows as $C_{\mathrm{node}}^2/C_{\mathrm{eq}}$: by $1.251^2/1.122$ = 1.39 times on two layers and by $1.488^2/1.448$ = 1.53 times on the 7628 board with the cut-out. Here 1.251 and 1.488 are the boards' $C_{\mathrm{node}}$ over the design's 13.43 pF, and 1.122 and 1.448 their $C_{\mathrm{eq}}$ of Eq. (89) without load, 70.1 pF and 90.5 pF, over the design's 62.5 pF. Hence the higher margins of Table 36. The closed-loop bandwidth falls for two reasons. The crossover drops by 21 % and 31 %, and the higher margin removes the peaking that put the design's −3 dB point at 13.2/7.24 = 1.82 times its crossover (Section 3.5), against 9.6/5.75 = 1.67 and 7.6/5.01 = 1.52 times on the two boards.

*The slew rate is a charge balance.* Eq. (23) holds whatever the poles are. The VAS still delivers 32 mA, so 16.8 pF and 20.0 pF slew at 1840 V/µs and 1550 V/µs.

*The distortion loses its cancellation.* Section 5.10 traced design A's 0.48 % to two third-harmonic terms of opposite sign that nearly cancel: the VAS's compression (Eq. (50)) and the node's voltage-dependent junction capacitance (Eq. (47)). The board changes both. The node current that the full-power sine needs at its fundamental, $I_1 = \omega V A_1$ with $A_1$ from Eq. (48), grows with the copper, whereas each VAS half idles at 7.0 mA and so stays in class A only up to about 14 mA of node current. Beyond that, the off-going half cuts off near the current's peaks, and the VAS's third harmonic grows steeply. The copper itself is linear, so it leaves the junctions' third-harmonic current unchanged and only dilutes it against the fundamental. Table 37 recomputes both terms with each board's copper added to Eq. (47) and with each case's own loop gain at 6 MHz (`scripts/board_distortion_model.py`), and compares them with the third harmonic of the simulated waveforms. Where the VAS term dominates, the two agree within 0.2 percentage points, and the simulated third harmonic lies at +16° to +36° against the fundamental, the VAS's sign as Section 5.10 defines it. In the design, the remainder of the cancellation, 0.10 % predicted against 0.34 % simulated, lies within the model's accuracy, as it did in Section 5.10. The loop cannot help: $\lvert 1 + T(6\ \mathrm{MHz})\rvert$ is 0.91–1.15 in every case, so the distortion at 2 MHz is set by the front end alone.

*Table 37. The two third-harmonic terms of Section 5.10 (Eqs. (47)–(50)) with the boards' node copper added, at the amplitude of each simulated full-power 2 MHz sine into 300 pF (`scripts/board_distortion_model.py`). The node current is the fundamental that the sine needs, $\omega V A_1$; the drive is the amplitude per side of Eq. (50) over the converter's 9.36 mA. The VAS term is a third of the VAS current's third harmonic, and the junction term is $\lvert A_3 \rvert/(3A_1)$, each divided by the case's $\lvert 1 + T(6\ \mathrm{MHz})\rvert$; the two have opposite signs. The simulated third harmonic is read at the load, with its phase $\arg(X_3) - 3\arg(X_1)$ as in `scripts/harmonic_phases.py`.*

| Case | $C_{\mathrm{node}}$, Eq. (88) | Amplitude at outi | Node current at 2 MHz | Drive per side | VAS current's third harmonic | VAS term | Junction term | $\lvert 1 + T(6\ \mathrm{MHz})\rvert$ | Predicted third harmonic | Simulated third harmonic (phase) | THD |
|---|---|---|---|---|---|---|---|---|---|---|---|
| No board (the design) | 13.4 pF | 99.9 V | 17.4 mA | 0.37 | −3.8 % | 1.11 % | 1.02 % | 1.15 | 0.10 % | 0.34 % (+52°) | 0.48 % |
| Two layers, CC1 = CC2 = 0 | 16.8 pF | 97.0 V | 21.0 mA | 0.48 | −6.4 % | 2.05 % | 0.82 % | 1.04 | 1.23 % | 1.41 % (+36°) | 1.45 % |
| 7628, cut out | 20.0 pF | 93.8 V | 24.0 mA | 0.59 | −7.3 % | 2.51 % | 0.66 % | 0.97 | 1.85 % | 1.92 % (+29°) | 1.97 % |
| 1080, cut out | 22.6 pF | 90.7 V | 26.1 mA | 0.66 | −7.5 % | 2.72 % | 0.56 % | 0.91 | 2.16 % | 2.14 % (+25°) | 2.20 % |
| 7628, planes beneath the node | 38.0 pF | 70.6 V | 33.9 mA | 0.94 | −6.8 % | 2.42 % | 0.17 % | 0.94 | 2.25 % | 2.27 % (+16°) | 2.33 % |

**What a different pole arrangement can win back.** Multiplying Eq. (22) by Eq. (36) removes the node's capacitance:

$$
f_c\, f_{os} = \frac{\beta\, G_m\, f_{T,\mathrm{drv}}}{2\pi\, C_{\mathrm{eq}}} .
\tag{90}
$$

The node's capacitance thus decides only how the product of Eq. (90) splits between the crossover and the output stage's pole. A given margin fixes the ratio $r = f_{os}/f_c$, 33.1 MHz/7.59 MHz = 4.36 for the design without load (Table E), and Eq. (36) then gives

$$
f_c = \frac{f_{T,\mathrm{drv}}\, C_{\mathrm{node}}}{r\, C_{\mathrm{eq}}} ,
\tag{91}
$$

reached with the transconductance $G_m = 2\pi f_c C_{\mathrm{node}}/\beta$ of Eq. (22). Eliminating $C_{\mathrm{node}}$ with Eq. (23), $SR = I_{\mathrm{net}}/C_{\mathrm{node}}$, gives

$$
f_c \cdot SR = \frac{f_{T,\mathrm{drv}}\, I_{\mathrm{net}}}{r\, C_{\mathrm{eq}}} .
\tag{92}
$$

For the design, Eq. (92) gives $153.7\ \mathrm{MHz} \times 32.2\ \mathrm{mA}/(4.36 \times 62.45\ \mathrm{pF}) = 1.82 \times 10^{16}\ \mathrm{V/s^2}$, against $7.59\ \mathrm{MHz} \times 2278\ \mathrm{V/\mu s} = 1.73 \times 10^{16}\ \mathrm{V/s^2}$ from Table E and Section 3.2. Three conclusions follow. First, the node's copper costs no bandwidth at a given margin if $G_m$ grows with it; on two layers, Eq. (91) even allows $7.59\ \mathrm{MHz} \times 1.251/1.122$ = 8.5 MHz at the design's margin, with $G_m$ raised 1.39 times (not simulated). Second, the board capacitance that does cost bandwidth is the drivers' emitter copper in $C_{\mathrm{eq}}$, which lowers the product of Eq. (92) by 11 % on two layers and by 31 % on the 7628 board. Third, no arrangement of the poles restores the slew rate, which Eq. (23) ties to the current, or the distortion, which the loop does not reach (Table 37).

Table 38 and Figure 40 test this on the two-layer board and on the 7628 board with the cut-out, both without CC1 and CC2, with three adjustments of the front end (`scripts/pole_rearrangement_sim.py` and `scripts/vas_idle_sweep.py`). RB1 is trimmed again for 50 mA wherever the VAS's idle current changes, because QB carries it (Section 3.1).
- *$G_m$ alone.* The input pairs' emitter resistors are lowered so that $G_m$ grows by $k = C_{\mathrm{node}}/13.43\ \mathrm{pF}$: by Eq. (20), $r_e + R_E$ = 102.8 Ω/$k$, so $R_E$ = 79.4 Ω on two layers and 66.3 Ω on the 7628 board (nearest E96 values 78.7 Ω and 66.5 Ω), with every current unchanged. Both boards then cross at 7.24 MHz as the design does, the loop gain at 2 MHz is 3.61–3.62, and the bandwidth is 13.2 MHz again. The margins, 55.8–62.2° and 56.0–61.2°, lie slightly above the design's, because $f_{os}$ grew with the copper (Eq. (36)). This costs no power. The slew rate stays at 1840 V/µs and 1550 V/µs, however, and the distortion falls only from 1.45 % to 1.38 % and from 1.97 % to 1.82 %.
- *The whole front end scaled.* With $R_E$, $R_C$, $R_{EV}$ and $R_T$ all divided by $k$, the tail current, the VAS currents and $G_m$ grow with $k$. The slew rate returns to 2217–2259 V/µs and the bandwidth to 13.2 MHz, and the distortion falls to 0.73 % and 1.00 %. It falls no further because the VAS's idle current grows by only 1.20 and 1.37 times instead of $k$: by Eq. (19) it is the difference between the drop across $R_C$, which the scaling leaves unchanged, and Q9's emitter-base voltage, which rises with the current, divided by $R_{EV}$.
- *The tail current raised by a further 6 %.* Lowering $R_T$ by another 6 % raises the VAS's idle current by about a quarter, to 10.3 mA and 11.8 mA, for the same reason. The distortion then falls to 0.29 % and 0.27 %, below the design's 0.48 %, and the slew rate rises to 2457–2482 V/µs. The copper is why this beats the design: it dilutes the junction term (Table 37), so the VAS has less to cancel. Section 5.10's model, with the converter and the VAS scaled together, places the cancellation at a VAS idle current of about 9.5 mA on two layers and 11.6 mA on the 7628 board; the simulations find the third harmonic changing sign between 8.3 mA and 10.3 mA and between 11.8 mA and 14.5 mA.

The current has a price. Each VAS cascode dissipates 1.17 W on two layers and 1.35 W on the 7628 board instead of 0.79 W, each input cascode 1.43 W and 1.69 W instead of 1.08 W, and the amplifier draws 26.9 W and 28.5 W at idle instead of 24.5 W. The VAS cascodes' floating heat sinks sit on the node (Section 3.2), so larger ones add some of the capacitance they serve. The distortion's minimum is also narrow (Figure 40). On the 7628 board, a VAS idle current of 9.6 mA gives 1.00 %, 11.8 mA gives 0.27 % and 14.5 mA gives 0.36 %. With the drift of 0.9 %/K found in Section 3.2, the trim of Table G should therefore sit slightly above the minimum, where the third harmonic has the capacitance's sign and the distortion rises slowly, from 0.36 % to 0.46 % between 14.5 mA and 17.5 mA. The gain margins of every adjusted front end stay at 13.9–16.9 dB, against the design's 14.8–17.0 dB.

*Table 38. Design A on the two-layer board and on the 7628 board with the node cut out, both with CC1 = CC2 = 0, with its front end adjusted as described above (`scripts/pole_rearrangement_sim.py`, collected by `scripts/compensation_table.py`). $R_E$, $R_C$, $R_{EV}$ and $R_T$ are the input pairs' emitter resistors, the collector loads, the VAS emitter resistors and the tail resistors (Section 3.2). A resistor $R_t$ from emitter to emitter of each input pair, with $R_E$ = 100 Ω, gives the same results as the lowered $R_E$ it replaces (Eq. (93)). The slew rate gives both edges of the ±100 V step without load, the margin covers loads of 0 pF to 10 nF, and the settling is to 1 % on the step into 300 pF. The last column gives the full-power 2 MHz sine into 300 pF, with its third harmonic and that harmonic's phase. Read on the sweeps' grids as in Table 36.*

| Board and front end | $R_E$ / $R_C$ / $R_{EV}$ / $R_T$ | Tail / VAS idle current | Idle power | Slew rate | Crossover, no load | Phase margin | Bandwidth, no load / 300 pF | Settling, 300 pF | THD at 2 MHz (third harmonic, phase) |
|---|---|---|---|---|---|---|---|---|---|
| No board (the design) | 100 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 2252–2272 V/µs | 7.24 MHz | 53.1–61.0° | 13.2 / 11.0 MHz | 139–141 ns | 0.48 % (0.34 %, +52°) |
| Two layers, the design's front end | 100 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1833–1843 V/µs | 5.75 MHz | 61.6–68.0° | 9.6 / 8.3 MHz | 174 ns | 1.45 % (1.41 %, +36°) |
| Two layers, $R_E$ lowered (or $R_t$ = 770 Ω) | 79.4 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1836–1845 V/µs | 7.24 MHz | 55.8–62.2° | 13.2 / 10.5 MHz | 157–159 ns | 1.38 % (1.34 %, +44°) |
| Two layers, front end scaled by 1.25 | 79.9 / 79.9 / 26.4 / 53.2 Ω | 23.6 / 8.3 mA | 26.0 W | 2240–2259 V/µs | 7.24 MHz | 56.1–62.5° | 13.2 / 10.5 MHz | 142–143 ns | 0.73 % (0.66 %, +47°) |
| Two layers, scaled, $R_T$ 6 % lower | 79.9 / 79.9 / 26.4 / 50.0 Ω | 25.1 / 10.3 mA | 26.9 W | 2457–2481 V/µs | 7.24 MHz | 56.2–62.6° | 13.2 / 10.5 MHz | 135 ns | 0.29 % (0.14 %, −111°) |
| 7628 cut out, the design's front end | 100 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1549–1550 V/µs | 5.01 MHz | 66.7–70.3° | 7.6 / 6.6 MHz | 208–210 ns | 1.97 % (1.92 %, +29°) |
| 7628 cut out, $R_E$ lowered (or $R_t$ = 393 Ω) | 66.3 / 100 / 33 / 66.5 Ω | 19.0 / 7.0 mA | 24.5 W | 1552–1554 V/µs | 7.24 MHz | 56.0–61.2° | 13.2 / 10.5 MHz | 175–177 ns | 1.82 % (1.78 %, +43°) |
| 7628 cut out, front end scaled by 1.49 | 67.2 / 67.2 / 22.2 / 44.7 Ω | 28.0 / 9.6 mA | 27.5 W | 2217–2250 V/µs | 6.92 MHz | 56.4–62.9° | 13.2 / 10.5 MHz | 144–145 ns | 1.00 % (0.95 %, +46°) |
| 7628 cut out, scaled, $R_T$ 6 % lower | 67.2 / 67.2 / 22.2 / 42.0 Ω | 29.7 / 11.8 mA | 28.5 W | 2434–2482 V/µs | 7.24 MHz | 56.5–61.7° | 13.2 / 10.5 MHz | 138 ns | 0.27 % (0.11 %, +32°) |

![Figure 40](figures/fig25_board_compensation.png)

*Figure 40. Design A on the two-layer board (grey) and on the 7628 board with the node cut out (blue), against the VAS's idle current (`scripts/make_compensation_figure.py`, from Tables 36 and 38 and `scripts/vas_idle_sweep.py`). (a) The THD of the full-power 2 MHz sine into 300 pF. (b) The slew rate of the ±100 V step without load, the mean of both edges, with the 1257 V/µs of Eq. (1). Circles: the design's front end on each board. Triangles: $G_m$ raised alone by lowering $R_E$; in (b) they lie behind the circles, at the same slew rate. Squares: the front end scaled by $k$, then the tail current raised in steps of 6 % of $R_T$. In (a), filled squares have a third harmonic with the VAS's sign and open squares one with the capacitance's (Section 5.10). The diamond is the design without board.*

**Adjusting the poles on a prototype.** The two adjustments that matter can be made trimmable, so that a prototype is tuned on its own board rather than on estimates of its copper.
- *The crossover, with one trimmer per input pair.* A resistor $R_t$ from emitter to emitter of an input pair lies in parallel with the pair's two emitter resistors for the differential signal, but it carries no DC, because both emitters sit at the same voltage while the pair is balanced. Eqs. (20) and (21) then become

$$
G_m = \frac{2}{2 r_e + \left(2 R_E \parallel R_t\right)} \cdot \frac{R_C}{R_{EV} + r_{e9}} ,
\tag{93}
$$

so that $R_t$ raises $G_m$ above its value with $R_E$ alone without moving the tail current, the VAS currents or the slew rate. The $R_t$ that matches a lowered $R_E$ follows from $2R_E \parallel R_t = 2(r_e + R_E)/k - 2r_e$: with $R_E$ = 100 Ω, it is 770 Ω on two layers and 393 Ω on the 7628 board. Simulated with these values (`scripts/hvamp_sim.py`, option `ree`), both boards reproduce the rows of Table 38 with the lowered $R_E$ in every column. A 5 kΩ trimmer in series with 270 Ω spans $R_t$ from 270 Ω to 5.27 kΩ, which by Eq. (93) sets $G_m$ between 1.04 and 1.71 times the design's value; $R_E$ is then chosen for the lowest $G_m$ wanted. The two pairs need equal $R_t$, so that the halves stay symmetric (Section 3): a dual trimmer, or two trimmers set equal with an ohmmeter before power-up. The trimmer's thermal noise appears in parallel with $2R_E$ and lowers the emitter resistors' contribution to the noise of Section 5.16.
- *The VAS's idle current, with the tail references.* Table G already trims it through the ±10 V tail references, and Figure 40 shows that the same trim sets the distortion's minimum and part of the slew rate. Because QB carries the VAS's idle current, RB1 is trimmed again afterwards, and RCA after it (Section 3.6).
- *The compensation capacitors.* Footprints for CC1 and CC2 remain, for C0G parts of 0.5–3 pF rated for 250 V, should the built board's margin fall short. A capacitor only lowers the crossover, which $R_t$ can then raise again.

On the bench, the crossover is set with the small-signal response rather than with a full loop-gain measurement. Section 3.5 relates the margin to the closed loop's peaking and a small step's overshoot: 1.5 dB and 18 % at 50°, and 0.3 dB and 9 % at 60°. Measured without load and with 1 nF, where Table 36 finds the lowest margins, an overshoot of about 10 % on a step of a few volts marks the design's margin. With a network analyser, the loop gain itself can be measured by injecting through a resistor of a few tens of ohms in series with $R_F$ at outi, where the impedance looking into $R_F$, about 4 kΩ, is far above outi's.

**Layout rules for the node.** Table 38 shows that every picofarad kept off the node saves front-end current, and the analysis above sorts the nets by what their capacitance costs.
- *The node: bp, bn and the drivers' base pins.* Its capacitance costs slew rate and distortion, and bandwidth unless $G_m$ grows with it. Its runs should be short: removing about 3.4 pF of the two-layer node's 9.4 pF, for example QB's 45 mm run and the limiters' runs, would return $C_{\mathrm{node}}$ to the design's 13.4 pF without CC1 and CC2, and the design's front end would need no change. Coupling to nets that follow the node, namely the drivers' emitters, the output emitters and outi, does not count (Section 3.5), whereas coupling to the rails and to ground counts in full, so the node's runs belong beside their followers rather than beside the rails.
- *The ground beneath the node.* Removing the pour or the plane beneath the node's runs is the direct remedy, and Table 39 and Figure 41 give its effect from a two-dimensional field solution of a trace's cross-section (`scripts/pour_cutout_2d.py`). The solution agrees with Hammerstad and Jensen's microstrip within 1.1 % and changes by less than 0.3 % when its finest grid spacing is halved. On the two-layer board, the pour 1.53 mm below holds only part of a thin trace's capacitance, the rest being fringing to the pour around it. A cut-out 10 mm wide beneath a 0.4 mm trace lowers its capacitance from 47.9 pF/m to 26.1 pF/m, by 46 %, and one 20 mm wide lowers it by 57 %; with no pour at all, the trace keeps 14–20 pF/m to an enclosure 10–40 mm away. On the 7628 board, L2 lies 0.21 mm below and holds most of the capacitance. Cutting L2 out over 3 mm beneath a 0.4 mm trace lowers 126 pF/m to 53.7 pF/m, within 3.5 % of the 51.9 pF/m that the far plane L3 leaves, and a 0.8 mm trace falls from 203 pF/m to 70.4 pF/m. Eq. (87) counts a trace over the cut-out as a microstrip over the far plane alone, 54.2 pF/m and 70.2 pF/m, which the field solution confirms as an upper bound within 4 % once the cut-out is 3 mm wide or more; at 1 mm, L2's edges keep 72.0 pF/m and 113 pF/m.
- *What a cut-out costs.* The ground beneath a trace is also the return path of every loop that runs along it. The node itself carries little current, but the drivers' base circuits run along it from the VAS taps, and on the 7628 board the cut-out raises the driver base from 14.2 nH to 20.1 nH and the link through $C_B$ from 16.8 nH to 26.5 nH (the paragraph on the node above); the base stoppers of Section 5.14 cover that. The ground must stay beneath every loop that carries the output current or the rails' decoupling current, and beneath the drivers' links and the output emitters, whose inductance counts (Section 5.14) and whose capacitance costs little at these low-impedance nodes. On two layers, Eq. (87) counts the node's copper outside the pour, QB's run among it, as if it lay over the pour, an upper bound.
- *The drivers' emitters.* Their copper enters $C_{\mathrm{eq}}$ (Eq. (89)), which is the board capacitance that lowers the bandwidth at a given margin (Eq. (92)). It is worth keeping short, but the ground beneath it stays, for the sake of the drivers' links.
- *The VAS cascodes' heat sinks.* They float at the node's potential (Section 3.2), so their capacitance to the surroundings adds to the node, and a scaled front end's larger heat sinks add more.

*Table 39. Capacitance to ground per metre of one top-layer trace, 35 µm thick, with the ground cut out over a width $W$ centred beneath it, from a two-dimensional field solution (`scripts/pour_cutout_2d.py`), in pF/m. Two layers: 1.53 mm of FR-4 ($\varepsilon_r$ = 4.2) over the pour. 7628: JLCPCB's stack-up of Table 31, with L2 cut out and L3 kept. The trace and the ground sit in a grounded enclosure 50 mm to either side and 20 mm above and below the board; the two-layer trace with no pour at all depends on it, and enclosures of 25 mm/10 mm and 100 mm/40 mm give 20.3 pF/m and 14.1 pF/m for the 0.4 mm trace instead of 16.8 pF/m. The last column is Eq. (87): Hammerstad and Jensen's microstrip over the pour (two layers) or over the far plane (7628, cut out).*

| Board and trace width | $W$ = 0 (ground kept) | 1 mm | 2 mm | 3 mm | 5 mm | 10 mm | 20 mm | 40 mm | No ground beneath | Eq. (87) |
|---|---|---|---|---|---|---|---|---|---|---|
| Two layers, 0.4 mm | 47.9 | — | — | 39.7 | 33.9 | 26.1 | 20.5 | 17.6 | 16.8 | 47.4 |
| Two layers, 0.8 mm | 61.0 | — | — | 48.5 | 40.1 | 29.7 | 22.7 | 19.1 | 18.1 | 60.4 |
| 7628, 0.4 mm | 126.0 | 72.0 | 57.4 | 53.7 | 52.1 | 51.9 | 51.9 | — | — | 54.2 |
| 7628, 0.8 mm | 202.8 | 112.9 | 77.7 | 70.4 | 67.6 | 67.1 | 67.1 | — | — | 70.2 |

::: side
![Figure 41](figures/fig26_pour_cutout.png)

*Figure 41. The trace capacitances of Table 39 against the width $W$ of the ground cut out beneath the trace (`scripts/make_cutout_figure.py`). Blue: the two-layer board's pour. Red: the 7628 board's L2, with L3 kept. Solid lines: 0.4 mm trace; dashed lines: 0.8 mm trace. The dotted line is the two-layer 0.4 mm trace with no pour at all, in the 50 mm/20 mm enclosure.*

:::

**Which stack-up.** Of the four stack-ups, JLC04161H-7628 suits this stage best. It has the lowest capacitance, and the thinner prepregs lower the critical branches by at most 3.7 nH more by the closed form, which the checks of Table 32 show to be optimistic on thin prepregs, while they raise every capacitance by 1.5–2.2 times, lengthen every plane transition, weaken the inner planes' screening at the crossover (Eq. (85)) and put up to 1.6 kV/mm on the prepreg. With the cut-out, the node's traces and pads hold about the same on all four, but the drivers' base pins, over which the planes remain, add 2.1 pF on the 7628 board and 5.0 pF on the 1080 board (Table 35), and the simulated slew rate falls from 1550 V/µs to 1360 V/µs (Table 36). The node, the drivers' emitters and outi thus all favour the thickest prepreg. It is also the stack-up that JLCPCB builds when no impedance control is ordered.

**What a four-layer board does for this amplifier.** With the 7628 stack-up and ground planes on L2 and L3, a four-layer board
- lowers every critical inductance by 28–66 % and makes the two halves' output branches equal;
- needs each loop's ground connections at the ends of its branches, so that the return flows in the planes beneath them; a branch without that return keeps up to twice the closed form's value (Table 32);
- leaves the packages' floor of 9.5 nH in each driver's base circuit, so the base stoppers stay;
- needs the planes cut out beneath the node, without which the node's capacitance pushes the slew rate below the specification. With the cut-out, the drivers' base circuits hold 20.1 nH instead of 22.8 nH, 12 % less, where inductance matters most;
- adds 20 pF at the drivers' emitters and 17 pF at outi, which the loop's margin and the output transistors' damping tolerate on this stack-up;
- still leaves 12.6 pF on the node, with which design A, without CC1 and CC2, keeps margins of 66.7–70.3° but slews at 1550 V/µs, has 7.6 MHz of bandwidth and distorts by 1.97 % at full power at 2 MHz, against 2250–2270 V/µs, 13.2 MHz and 0.48 % without board (Table 36). Scaling the front end by 1.49 and trimming its tail current wins all three back, 13.2 MHz, 2430–2480 V/µs and 0.27 %, for 4.0 W more at idle (Table 38).

The largest gains thus fall on the output branches and the drivers' links, where Section 5.14 found the inductance harmless or even protective, while the drivers' base circuits gain little. The price, the node's capacitance, is paid in slew rate, bandwidth and distortion at full power, which the two-layer board pays too, to a lesser degree. A front end scaled with the node, or a smaller node, pays it back (Table 38). The planes also bear on the limit of about 0.3 nH that the input and feedback returns may share with the rails' returns (Eq. (67)), which this section has not quantified.

### 5.18 The cable to the load

The load rarely sits at the amplifier's terminals. A piezo actuator or a modulator is reached through a cable, which the amplifier drives through its 47 Ω series resistor $R_S$. The cable's capacitance adds to the load (Table 1), and its inductance forms a resonance with the load's capacitance that the loop cannot correct, because it lies beyond $R_S$, outside the loop. This section works out what the cable's characteristic impedance and length do, examines every kind of cable that came into question, the unsuitable ones included, and collects what the documents of commercial amplifiers say about the output and its cable.

**What sets $R_S$.** $R_S$ = 47 Ω was chosen for the loop's margin with capacitive loads (Table 6) and for the load's corner of 11.3 MHz into 300 pF (Eq. (5)), not to match a 50 Ω cable; that it lies near 50 Ω is a coincidence. Falco Systems' application note on 50 Ω says the same of high-voltage amplifiers in general: their output resistor is there mainly to prevent overshoot with capacitive loads, it need not be 50 Ω, and it is not meant to set up a 50 Ω system free of reflections, which their output current could not support (W. M. van Spengen, "High voltage amplifiers and the ubiquitous 50 Ohm: caveats and benefits", v1.0, September 2017, pp. 4–5). The same note names the one benefit of a resistor equal to the cable's impedance: a reflection from the load is absorbed when it returns, after a single round trip (p. 4).

**The cable as a transmission line.** A cable of characteristic impedance $Z_0$ in which waves travel at the velocity $v$ has, from $Z_0 = \sqrt{L'/C'}$ and $v = 1/\sqrt{L'C'}$, the capacitance and inductance per metre

$$
C' = \frac{1}{v Z_0} , \qquad L' = \frac{Z_0}{v} = Z_0^2\, C' .
\tag{94}
$$

At equal velocity, a cable of higher impedance thus has proportionally less capacitance and more inductance. Driven from the amplifier through $R_S$ and loaded by $C_L$ at its far end, a lossless cable of length $\ell$ delivers to the load

$$
\frac{V_L}{V_{\mathrm{amp}}} = \left[\cos\theta + \mathrm{j}\frac{Z_0}{Z_L}\sin\theta + R_S\left(\frac{\mathrm{j}\sin\theta}{Z_0} + \frac{\cos\theta}{Z_L}\right)\right]^{-1} ,
\tag{95}
$$

where $\theta = \omega\ell/v$ is the cable's electrical length and $Z_L = 1/(\mathrm{j}\omega C_L)$ the load's impedance. Eq. (95) follows from the cable's chain matrix, which relates the voltage and current at its input to those at the load and has $\cos\theta$ on its diagonal and $\mathrm{j}Z_0\sin\theta$ and $\mathrm{j}\sin\theta/Z_0$ off it, with the source $V_{\mathrm{amp}}$ behind $R_S$ (`scripts/cable_options.py`). Table 40 evaluates it for five coaxial cables, with the impedances and capacitances per metre of their makers' data sheets or of published tables.

**Why a cable of higher impedance resonates with the load.** A cable behaves as a plain capacitance only while it is shorter than about a fortieth of the wavelength in it (Apex Microtechnology, application note AN19U, p. 9), which is 0.5 m at 10 MHz in solid polyethylene. Beyond that, its inductance counts as well. For a cable still much shorter than a wavelength, $\cos\theta \approx 1$ and $\sin\theta \approx \theta$, and Eq. (95) reduces to a series inductance $\ell L'$ feeding the load together with the cable's own capacitance $\ell C'$:

$$
\frac{V_L}{V_{\mathrm{amp}}} \approx \frac{1}{1 - \omega^2 L C + \mathrm{j}\omega R_S C} , \qquad L = \ell L' , \quad C = C_L + \ell C' .
\tag{96}
$$

This is a second-order low pass with the natural frequency and damping

$$
f_0 = \frac{1}{2\pi\sqrt{LC}} , \qquad \zeta = \frac{R_S}{2}\sqrt{\frac{C}{L}} ,
\tag{97}
$$

which peaks for $\zeta < 1/\sqrt{2}$, by $1/(2\zeta\sqrt{1 - \zeta^2})$ at $f_0\sqrt{1 - 2\zeta^2}$. A 300 pF load is much larger than the cable's own capacitance, so $C \approx C_L$, while $L$ grows with $Z_0$ by Eq. (94). A cable of higher impedance thus puts more inductance in series with the same load and gets less damping from the same $R_S$. Setting $\zeta = 1/\sqrt{2}$ in Eq. (97) gives the longest cable that does not peak:

$$
\ell_{\max} = \frac{R_S^2\, C_L}{2L' - R_S^2\, C'} .
\tag{98}
$$

With $R_S$ = 47 Ω and 300 pF it is 2.4 m for RG-58, where the short-cable approximation reaches its limit, 1.1 m for RG-59, 0.99 m for RG-62 (93 Ω), 0.69 m for RG-63 (125 Ω) and 0.47 m for RG-114 (185 Ω). For 2 m of RG-114, for example, $L$ = 2 × 729 nH = 1.46 µH and $C$ = 300 pF + 43 pF = 343 pF, so Eq. (97) gives $f_0 = 1/(2\pi\sqrt{1.46\ \mu\mathrm{H} \times 343\ \mathrm{pF}})$ = 7.1 MHz and $\zeta = 23.5\ \Omega \times \sqrt{343\ \mathrm{pF}/1.46\ \mu\mathrm{H}}$ = 0.36. The response therefore peaks by $1/(2 \times 0.36 \times \sqrt{1 - 0.36^2})$ = 1.49, or 3.5 dB, at 6.1 MHz. The exact Eq. (95) also gives 3.5 dB, and Eqs. (96) and (97) agree with it within 0.2 dB for every cable of Table 40 up to 2 m. Figure 42 shows the response for the five cables at four lengths. At 5 m the cables are no longer short compared with a wavelength at 10–20 MHz, and the response also shows the cable's own standing waves. RG-58, whose impedance $R_S$ nearly matches, does not peak at any length.

**A long cable with a matched source.** Terminating a cable here means a series resistor at the amplifier equal to $Z_0$, a source termination. A resistor across the load equal to $Z_0$ would need 2 A at 100 V with a 50 Ω cable and is out of the question, and the 47 Ω of $R_S$ already terminates a 50 Ω cable at its source. Where a cable of higher impedance must be long, making $R_S$ equal to $Z_0$ removes its resonance. With $R_S = Z_0$, the bracket of Eq. (95) factors as $(\cos\theta + \mathrm{j}\sin\theta)(1 + Z_0/Z_L)$, and at any length

$$
\frac{V_L}{V_{\mathrm{amp}}} = \frac{e^{-\mathrm{j}\omega\ell/v}}{1 + \mathrm{j}\omega Z_0 C_L} ,
\tag{99}
$$

a delay and a first-order low pass with the time constant $Z_0 C_L$, as if $R_S = Z_0$ fed the load directly. The −3 dB frequency into 300 pF is then 10.6 MHz for 50 Ω, 7.1 MHz for 75 Ω, 5.7 MHz for 93 Ω, 4.2 MHz for 125 Ω and 2.9 MHz for 185 Ω. The current that the amplifier must supply at the cable's resonances is bounded by $V_{\mathrm{amp}}/Z_0$: 2.0 A, 1.3 A, 1.1 A, 0.80 A and 0.54 A per 100 V. A higher impedance thus trades bandwidth into a capacitive load for current, and no impedance gives 10 MHz into 300 pF within this amplifier's current. A long cable also adds its capacitance at the signal frequency: at 2 MHz behind 47 Ω, 5 m of RG-58 draws 0.98 A per 100 V and 5 m of RG-62 0.69 A, against 0.37 A for 300 pF alone. Full power at 2 MHz therefore needs the amplifier within a metre or two of the load, whatever the cable.

*Table 40. Coaxial cables between the amplifier and 300 pF, from Eq. (95) with an ideal source (`scripts/cable_options.py`). The capacitance per metre is the maker's (RG-58: Belden 8259; RG-59: Belden 8241; RG-62: Belden 9269) or a published table's (RG-63: everything RF, 10 pF/ft; RG-114: Wiremasters, 6.5 pF/ft, which everything RF gives as 7 pF/ft); the inductance follows from Eq. (94), and the longest cable that does not peak behind 47 Ω from Eq. (98). For each length the entries are the −3 dB frequency at the load, the peaking and the current per 100 V at 2 MHz, behind 47 Ω. The last column has $R_S = Z_0$ (Eq. (99)): the −3 dB frequency and the bound on the current. Without cable, 47 Ω and 300 pF give 11.3 MHz, no peaking and 0.37 A.*

| Cable | $Z_0$ | $C'$ | $L'$, Eq. (94) | $\ell_{\max}$, Eq. (98) | 1 m behind 47 Ω | 2 m behind 47 Ω | 5 m behind 47 Ω | $R_S = Z_0$, any length |
|---|---|---|---|---|---|---|---|---|
| RG-58 | 50 Ω | 101 pF/m | 253 nH/m | 2.4 m | 11.8 MHz, 0 dB, 0.50 A | 11.9 MHz, 0 dB, 0.62 A | 11.0 MHz, 0 dB, 0.98 A | 10.6 MHz, 2.0 A |
| RG-59 | 75 Ω | 66.9 pF/m | 376 nH/m | 1.1 m | 14.3 MHz, 0 dB, 0.46 A | 13.1 MHz, 0.4 dB, 0.55 A | 9.4 MHz, 2.1 dB, 0.82 A | 7.1 MHz, 1.3 A |
| RG-62 | 93 Ω | 44.3 pF/m | 383 nH/m | 0.99 m | 14.9 MHz, 0 dB, 0.43 A | 13.3 MHz, 0.8 dB, 0.49 A | 9.4 MHz, 3.0 dB, 0.69 A | 5.7 MHz, 1.1 A |
| RG-63 | 125 Ω | 32.9 pF/m | 514 nH/m | 0.69 m | 14.9 MHz, 0.3 dB, 0.42 A | 12.3 MHz, 2.0 dB, 0.47 A | 8.3 MHz, 4.7 dB, 0.64 A | 4.2 MHz, 0.80 A |
| RG-114 | 185 Ω | 21.3 pF/m | 729 nH/m | 0.47 m | 13.9 MHz, 1.3 dB, 0.41 A | 10.8 MHz, 3.5 dB, 0.45 A | 7.1 MHz, 6.6 dB, 0.60 A | 2.9 MHz, 0.54 A |

![Figure 42](figures/fig27_cable_resonance.png)

*Figure 42. The voltage at a 300 pF load fed through five coaxial cables from the 47 Ω series resistor, at four lengths (Eq. (95), `scripts/make_cable_figure.py`): (a) 0.5 m, (b) 1 m, (c) 2 m and (d) 5 m. The dashed curve is the 47 Ω and 300 pF of Eq. (5) without cable, and the grey lines mark 0 dB and −3 dB. A cable of higher impedance carries more inductance per metre (Eq. (94)), which resonates with the load (Eqs. (96) and (97)); RG-58, nearly matched to 47 Ω, does not peak.*

**Connectors and adapters.** A coaxial connector or adapter is a short piece of line of nearly its own impedance, a few centimetres long against wavelengths of 20 m and more in this band, so it acts as a small capacitance with a small series inductance. Eq. (94) gives its capacitance as $\ell/(vZ_0)$ and its inductance as $\ell Z_0/v$. For a 50 Ω section filled with PTFE ($\varepsilon_r$ = 2.07, so that $v = c/\sqrt{\varepsilon_r}$ = 0.695 $c$), that is 0.96 pF and 2.4 nH per centimetre of length. Measured values agree. Kim et al. fitted a BNC barrel with two male ends as 2 pF, a BNC tee with one male and two female ends as 3 pF, a tee with three male ends as 7 pF, and 1 m of their coaxial cable as 98 pF (B. S. Kim et al., arXiv:1108.5006, p. 4 and the captions of Figs. 4 and 5, fitted between 1 Hz and 10 kHz, p. 3). A connector or adapter at either end of the cable thus adds 1–7 pF, at most 2.3 % of the 300 pF and the capacitance of up to 7 cm of RG-58. Its inductance, below 20 nH even for the 7 pF tee taken as 50 Ω line, has at most about 1 Ω of reactance at 10 MHz, against the 47 Ω of $R_S$. The connectors therefore change none of the results of this section, whereas the cable does: every metre of RG-58 adds 101 pF, every metre of RG-62 44 pF, and the cable's length sets the resonances and the overload of Eqs. (100)–(103). Bare wire leads are different, because what matters there is their inductance. From Eq. (110), a pair of wires has $L' = Z_c/c$ = 0.8–1.2 µH per metre for spacings of 4–10 times the wire diameter, so 10 cm of such leads to the piezo resonates with 300 pF at 26–32 MHz, above the amplifier's band but close enough to keep them as short as the connectors.

**A long cable left unterminated.** A cable of any impedance can also be left behind the 47 Ω without a matching resistor. That raises three questions: whether the amplifier stays stable, how much current it must supply, and what reaches the load. The telegrapher's equation answers all three. A capacitor $C_L$ behaves like an open-circuited stub of electrical length $\theta_L = \arctan(\omega C_L Z_0)$, because such a stub has the input impedance $-\mathrm{j}Z_0\cot\theta_L = 1/(\mathrm{j}\omega C_L)$. The cable and its load thus form one open stub of electrical length $\Theta = \theta + \theta_L$, with the input impedance

$$
Z_c = -\mathrm{j} Z_0 \cot\Theta , \qquad \Theta = \frac{\omega\ell}{v} + \arctan(\omega C_L Z_0) .
\tag{100}
$$

$Z_c$ is a pure reactance. It is capacitive while $\Theta < \pi/2$, zero at $\Theta = \pi/2$, where the cable's input looks like a short, and infinite at $\Theta = \pi$, where it looks open, and the pattern repeats every $\pi$. Along an open stub, the voltage varies as the cosine of the electrical distance from its open end, so the load, at the distance $\theta_L$ from that end, receives $\cos\theta_L/\cos\Theta$ times the voltage at the cable's input. With the amplifier at outi a source $V_{\mathrm{th}}$ behind its closed-loop output impedance $Z_o$, the cable's input receives $V_{\mathrm{th}} Z_c/(Z_o + R_S + Z_c)$, and the load

$$
\frac{V_L}{V_{\mathrm{th}}} = \frac{-\mathrm{j} Z_0\cos\theta_L}{(R_S + Z_o)\sin\Theta - \mathrm{j} Z_0\cos\Theta} .
\tag{101}
$$

With $Z_0 = R_S$ and $Z_o \approx 0$, Eq. (101) reduces to $\cos\theta_L = 1/\sqrt{1 + (\omega C_L Z_0)^2}$, the magnitude of Eq. (99), with no resonance at any length. With $Z_0 > R_S$, the load's voltage peaks where the cable's input looks like a short, $\Theta = \pi/2$, at $(Z_0/R_S)\cos\theta_L$ times the amplifier's.

*Stability.* The amplifier is linear and stable without load, so outi carries $V_{\mathrm{th}}(R_S + Z_c)/(Z_o + R_S + Z_c)$, and the loaded amplifier's poles are the zeros of $Z_o + R_S + Z_c$. A passive cable and load has $\mathrm{Re}\,Z_c \ge 0$ on the $\mathrm{j}\omega$ axis, and a lossless one $\mathrm{Re}\,Z_c = 0$. A pole can therefore reach the $\mathrm{j}\omega$ axis, and the amplifier oscillate, only at a frequency where $\mathrm{Re}\,Z_o = -(R_S + \mathrm{Re}\,Z_c)$. If

$$
\mathrm{Re}\,Z_o(\mathrm{j}\omega) + R_S > 0 \quad \text{at every frequency} ,
\tag{102}
$$

no such frequency exists. Because the amplifier is stable with a short cable, and a cable's length can grow from there without a pole crossing the axis, no passive cable and load of any length, impedance or reflection can then make it oscillate. This is the counterpart of an RF amplifier's unconditional stability. The simulated output impedance (`scripts/cable_stability.py`: the input grounded, 1 A injected into outi, $R_S$ open at its far end) has its most negative real part, −3.3 Ω, at 6.9 MHz near the crossover, so the left side of Eq. (102) never falls below 43.7 Ω (Figure 43c). In the impedance plane of Figure 43a, the only load that could make the amplifier oscillate at each frequency, $-(R_S + Z_o)$, stays at least 43.7 Ω inside the half-plane that no passive load reaches. Simulated loop gains with eight cables left unterminated bear this out (Table 41). Among them are 21.8 m of RG-58, whose input looks like a short at 2 MHz, and 2.25 m of RG-114, whose input looks like a short near the crossover. All eight keep margins of 53.0–63.9° and gain margins of 13.1–19.4 dB, with a single crossing of unity each.

*Overload.* The current that the amplifier supplies is $V/|Z_o + R_S + Z_c|$, so a load needs more than the limiter's $I_{\mathrm{lim}}$ wherever

$$
\left| Z_c + R_S + Z_o \right| < \frac{V(f)}{I_{\mathrm{lim}}} , \qquad V(f) = \min\!\left(100\ \mathrm{V},\ \frac{SR}{2\pi f}\right) ,
\tag{103}
$$

a disc in the impedance plane centred at $-(R_S + Z_o)$; $V(f)$ is the full-power envelope, the amplitude that the slew rate $SR$ allows at each frequency. With $I_{\mathrm{lim}}$ = 0.9 A and $SR$ = 2250 V/µs, the disc's radius is 111 Ω at 2 MHz, 80 Ω at 5 MHz and 40 Ω at 10 MHz (Figure 43a). At full power and 2 MHz, any cable whose input reactance lies within ±100 Ω therefore overloads the amplifier. With 300 pF, Eqs. (100) and (103) put that at 2 MHz between 4.3 m and 39 m for RG-58, between 7.8 m and 40 m for RG-62 and between 9.3 m and 29 m for RG-114. Below these lengths the cable is a moderate capacitance, and near the length at which its input looks open the current falls again (Figure 43b). The simulations bear this out (Table 41, Figure 43d). At full power and 2 MHz, 5 m of RG-58 drives the current to the limiter, 0.84 A, and delivers 81 V with 10 % distortion, and 21.8 m clips the current at 1.17 A and delivers 32 V with 48 %. The NPN output transistor then dissipates 23–24 W instead of 14 W, which, sustained, is the short-circuit case of Section 5.13.

A sweep of 16 lengths of RG-58 at 2 MHz and full power checks the band of Figure 43b along that frequency (Table 42, Figure 44). Where the linear current stays below 0.7 A, the simulation follows Eqs. (100), (101) and (103): at 1 m, 2 m, 42 m and 46.6 m the peak current agrees within 0.02 A and the amplitude at the load within 1.6 %, with 0.36–0.64 % distortion. From 3 m to 39 m the limiter holds the current at 0.70–1.29 A, the amplitude at the load falls to 24–98 V and the distortion rises to 2.8–98 %, so the simulated band of overload begins between 2 m and 3 m and ends between 39 m and 42 m. Eq. (103) puts it at 4.3–39.3 m with $I_{\mathrm{lim}}$ = 0.9 A and at 2.6–41.0 m with 0.7 A. Distortion thus begins where the linear current reaches about 0.7 A, the onset of the current limiter, and the contours of Figure 43b, drawn at 0.9 A, mark lengths that certainly overload; drawn at 0.7 A, they would mark where distortion begins. At 46.6 m, where the cable's input looks open, the amplifier supplies only 15 mA and its NPN output transistor dissipates 8 W, yet the load receives 97 V, because the cable then works as a resonant transformer.

*Ringing.* A cable of higher impedance than $R_S$ rings at the load. For 5 m of RG-114, the cable's input looks like a short at 4.55 MHz, where $\theta_L = \arctan(2\pi \times 4.55\ \mathrm{MHz} \times 300\ \mathrm{pF} \times 185\ \Omega)$ = 1.01 rad and Eq. (101) gives a peak of $(185/47)\cos(1.01)$ = 2.1, or +6.4 dB (Table 40: 6.6 dB, read at the response's maximum). At full power and 2 MHz it delivers 120 V for the 100 V commanded. A step of 10 V overshoots by 48 % at the load and settles to 1 % in 722 ns, against 4.9 % and 142 ns without cable, 8.6 % and 231 ns through RG-58 and 30 % and 336 ns through RG-62. That is the cable's own resonance outside the loop, not instability.

Stability is therefore no reason to terminate a cable. A cable of higher impedance than $R_S$ rings with the load unless $R_S$ is raised to match it, and the match costs the bandwidth of Eq. (99). A cable of any impedance overloads the amplifier at the lengths at which its input looks like a short at a frequency that needs a large amplitude. A 50 Ω cable is already matched by the 47 Ω.

*Table 41. Design A with 300 pF at the end of cables left unterminated behind $R_S$ = 47 Ω (`scripts/cable_stability.py`). The loop gain was run with each cable as a lossless line (crossover and phase margin read as in Table 36, and the gain margin); the step of ±5 V at the output and the full-power 2 MHz sine with each cable as a ladder of 0.1 m sections. The step is read at the load: overshoot and settling to 1 %. The sine gives the load's amplitude and THD, the peak current in $R_S$ and the NPN output transistor's dissipation. 21.8 m of RG-58 looks like a short at 2 MHz, and 2.25 m of RG-114 near the crossover.*

| Cable | Crossover | Phase margin | Gain margin | Step of 10 V at the load | 2 MHz at full power: load amplitude, THD | Peak current | NPN output transistor |
|---|---|---|---|---|---|---|---|
| None | 7.24 MHz | 55.2° | 14.8 dB | 4.9 %, 142 ns | 98.3 V, 0.48 % | 0.37 A | 14.4 W |
| RG-58, 1 m | 7.24 MHz | 53.0° | 19.4 dB | — | 98.7 V, 0.53 % | 0.49 A | 17.6 W |
| RG-58, 5 m | 6.61 MHz | 56.2° | 17.9 dB | 8.6 %, 231 ns | 81.4 V, 10.4 % | 0.84 A | 23.4 W |
| RG-58, 21.8 m | 6.31 MHz | 58.7° | 13.1 dB | — | 32.1 V, 48 % | 1.17 A | 23.9 W |
| RG-58, 5 m, no load | 6.92 MHz | 53.2° | 13.6 dB | — | — | — | — |
| RG-62, 5 m | 6.31 MHz | 58.4° | 13.5 dB | 30 %, 336 ns | — | — | — |
| RG-114, 2.25 m | 6.61 MHz | 55.1° | 16.1 dB | — | — | — | — |
| RG-114, 5 m | 6.61 MHz | 63.9° | 13.7 dB | 48 %, 722 ns | 120.4 V, 0.65 % | 0.60 A | 20.1 W |

![Figure 43](figures/fig28_cable_impedance_map.png){.tall}

*Figure 43. A cable left unterminated behind $R_S$ = 47 Ω (`scripts/make_cable_stability_figure.py`, from `scripts/cable_stability.py`). (a) The impedance plane of the cable's input, $Z_c$. Passive cables and loads lie in the right half-plane, and a lossless cable with a capacitive load on its imaginary axis. The curve in the left half-plane is $-(R_S + Z_o)$ from 10 kHz to 1 GHz, the only load at each frequency that would make the amplifier oscillate; it stays at least 43.7 Ω from the axis (Eq. (102)). The shaded discs are the loads that need more than 0.9 A at the full-power envelope (Eq. (103)) at 2, 5 and 10 MHz, and the markers give 300 pF behind 5 m and 21.8 m of RG-58 at 2 MHz. (b) Cable length against frequency: inside each contour the full-power envelope needs more than 0.9 A into 300 pF. The contours are Eqs. (100) and (103) evaluated on a grid of 400 lengths by 400 frequencies with the simulated $Z_o$ of panel (c), not a sweep of simulations; the simulations of Table 41 check single points of it, and the sweep of Figure 44 checks it along 2 MHz for RG-58. The kink near 3.6 MHz is where the envelope leaves 100 V. (c) The simulated closed-loop output impedance at outi and the left side of Eq. (102). (d) The simulated current in $R_S$ over the last periods of the full-power 2 MHz sine into 300 pF behind 1 m and 21.8 m of RG-58, against the limiter's 0.9–1.2 A.*

*Table 42. Design A at full power, 2 MHz, into 300 pF at the end of RG-58 behind $R_S$ = 47 Ω, against the cable's length (`scripts/cable_length_sweep.py`; the sine of Table 41, with the cable as a ladder of 0.1 m sections). The linear current and amplitude follow from Eqs. (100), (101) and (103) with the simulated $Z_o$; the simulation gives the peak current in $R_S$, the amplitude and THD across the load, and the NPN output transistor's dissipation. 21.8 m looks like a short at the cable's input, and 46.6 m like an open.*

| Length of RG-58 | Linear current | Simulated peak current | Linear amplitude at the load | Simulated amplitude at the load, THD | NPN output transistor |
|---|---|---|---|---|---|
| 1 m | 0.50 A | 0.49 A | 99.0 V | 98.7 V, 0.53 % | 17.6 W |
| 2 m | 0.62 A | 0.61 A | 99.4 V | 99.0 V, 0.64 % | 20.6 W |
| 3 m | 0.75 A | 0.70 A | 99.7 V | 97.7 V, 2.8 % | 23.4 W |
| 4 m | 0.87 A | 0.77 A | 100.1 V | 91.1 V, 5.9 % | 24.0 W |
| 5 m | 0.99 A | 0.84 A | 100.5 V | 81.4 V, 10 % | 23.4 W |
| 6 m | 1.10 A | 0.88 A | 101.0 V | 73.8 V, 16 % | 23.3 W |
| 8 m | 1.33 A | 1.06 A | 101.9 V | 58.5 V, 36 % | 22.8 W |
| 12 m | 1.72 A | 0.97 A | 103.8 V | 48.3 V, 49 % | 24.2 W |
| 17 m | 2.05 A | 1.21 A | 105.5 V | 24.5 V, 98 % | 22.9 W |
| 21.8 m | 2.15 A | 1.17 A | 105.7 V | 32.1 V, 48 % | 23.9 W |
| 27 m | 2.01 A | 1.15 A | 104.3 V | 37.3 V, 75 % | 23.9 W |
| 32 m | 1.66 A | 1.29 A | 102.0 V | 65.0 V, 16 % | 25.1 W |
| 36 m | 1.27 A | 1.29 A | 100.2 V | 63.7 V, 13 % | 28.0 W |
| 39 m | 0.93 A | 1.07 A | 99.1 V | 79.6 V, 15 % | 23.5 W |
| 42 m | 0.57 A | 0.55 A | 98.4 V | 96.8 V, 0.46 % | 17.7 W |
| 46.6 m | 0.004 A | 0.015 A | 98.3 V | 97.0 V, 0.36 % | 8.0 W |

![Figure 44](figures/fig31_length_sweep.png)

*Figure 44. The overload contour of Figure 43b checked along 2 MHz (`scripts/make_length_sweep_figure.py`, from `scripts/cable_length_sweep.py`): design A at full power into 300 pF at the end of RG-58 behind $R_S$ = 47 Ω, against the cable's length. Shaded: the lengths at which the linear current exceeds 0.9 A, the band inside the RG-58 contour of Figure 43b at 2 MHz. (a) The current in $R_S$: linear, from Eqs. (100) and (103) with the simulated $Z_o$ (line), and the simulated peak (markers). (b) The amplitude across the load: linear, 100 V times $|V_L/V_{\mathrm{th}}|$ of Eq. (101) (line), and simulated (markers). (c) The simulated THD across the load.*

**Loads that are not a pure capacitance, and series termination.** A piezo is a capacitance only away from its mechanical resonances; near one, it absorbs power and its impedance swings through a resistance. A resistor in series with the load at the far end of the cable, a series termination at the load, is the usual way to damp a cable that rings. Both change the load that the cable transforms, and the analysis above extends to them once the load is described by its reflection on the cable instead of by a capacitance.

Along the cable, with $z$ the distance from the amplifier's end and $\beta = \omega/v$, the lossless telegrapher's equation has the solution $V(z) = A\,e^{-\mathrm{j}\beta z} + B\,e^{\mathrm{j}\beta z}$ and $I(z) = (A\,e^{-\mathrm{j}\beta z} - B\,e^{\mathrm{j}\beta z})/Z_0$, a wave travelling to the load and one travelling back. A load $Z_L$ at $z = \ell$ requires $V(\ell) = Z_L I(\ell)$, which fixes the ratio of the two waves at the load, $B\,e^{\mathrm{j}\theta}/(A\,e^{-\mathrm{j}\theta}) = \Gamma_L$ with $\theta = \beta\ell$. At the cable's input, $V(0) = A(1 + \Gamma_c)$ and $I(0) = A(1 - \Gamma_c)/Z_0$, and therefore

$$
\Gamma_L = \frac{Z_L - Z_0}{Z_L + Z_0} , \qquad \Gamma_c = \Gamma_L\, e^{-2\mathrm{j}\theta} , \qquad Z_c = Z_0\,\frac{1 + \Gamma_c}{1 - \Gamma_c} ,
\tag{104}
$$

where $\Gamma_L$ is the load's reflection coefficient on the cable and $\Gamma_c$ the reflection coefficient at the cable's input. At the amplifier's end, the Thevenin voltage drives the cable through $Z_s = R_S + Z_o$, so that $V_{\mathrm{th}} = Z_s I(0) + V(0) = (A/Z_0)\left[(Z_s + Z_0) - \Gamma_c(Z_s - Z_0)\right]$. With the source's reflection coefficient $\Gamma_s = (Z_s - Z_0)/(Z_s + Z_0)$, this gives $A = V_{\mathrm{th}}(1 - \Gamma_s)/[2(1 - \Gamma_s\Gamma_c)]$, and with $V(\ell) = A\,e^{-\mathrm{j}\theta}(1 + \Gamma_L)$ the current into the cable and the voltage at the load are

$$
I(0) = \frac{V_{\mathrm{th}}}{Z_s + Z_0}\cdot\frac{1 - \Gamma_c}{1 - \Gamma_s\Gamma_c} , \qquad
\frac{V_L}{V_{\mathrm{th}}} = \frac{(1 - \Gamma_s)(1 + \Gamma_L)\,e^{-\mathrm{j}\theta}}{2\,(1 - \Gamma_s\Gamma_c)} .
\tag{105}
$$

For the capacitor, $\Gamma_L = (1 - \mathrm{j}\omega C_L Z_0)/(1 + \mathrm{j}\omega C_L Z_0) = e^{-2\mathrm{j}\theta_L}$, so that $\Gamma_c = e^{-2\mathrm{j}\Theta}$, and Eqs. (104) and (105) become Eqs. (100) and (101). The factor $1/(1 - \Gamma_s\Gamma_c)$ holds the cable's resonances: a wave reflected at the load returns to the amplifier's end, is reflected there by $\Gamma_s$ and adds to the next. The resonances are weak wherever $|\Gamma_s\Gamma_L|$ is small, so a match at either end removes them. Eqs. (104) and (105) hold for any load; with loss, $\mathrm{j}\theta$ becomes $(\alpha + \mathrm{j}\beta)\ell$, and the cable reduces $|\Gamma_c|$ to $|\Gamma_L|\,e^{-2\alpha\ell}$.

Figure 45 shows the circuit and the three loads compared here, on RG-62 and at 2 MHz unless stated: (a) the 300 pF of the rest of the note; (b) a series termination at the load, $R_T$ = 93 Ω in series with 300 pF; and (c) a piezo. In every case $R_S$ sits at the amplifier's end of the cable, between outi and the cable, and the load at its far end. A case called unterminated keeps $R_S$ = 47 Ω there and adds nothing at the load's end, and a series termination at the source raises $R_S$ to 93 Ω. Near a mechanical resonance, a piezo is commonly represented by the Butterworth–Van Dyke circuit: its clamped capacitance $C_0$ in parallel with a motional branch of resistance $R_m$, inductance $L_m$ and capacitance $C_m$, which stand for the resonator's loss, mass and stiffness. Its impedance is

$$
Z_L = \left[\mathrm{j}\omega C_0 + \left(R_m + \mathrm{j}\omega L_m + \frac{1}{\mathrm{j}\omega C_m}\right)^{-1}\right]^{-1} ,
\tag{106}
$$

with the series resonance $f_s = 1/(2\pi\sqrt{L_m C_m})$, at which the motional branch is the resistance $R_m$ alone, the parallel resonance $f_p = f_s\sqrt{1 + C_m/C_0}$, at which the motional branch resonates with $C_0$, and the mechanical quality factor $Q_m = 2\pi f_s L_m/R_m$. The piezo used here is an illustration, not a particular part (Table 43). Its clamped capacitance, $C_0$ = 300 pF, equals the capacitive load of the rest of the note; $C_m/C_0$ = 0.1 gives a moderate coupling; $f_s$ = 2 MHz puts the resonance at the frequency of the full-power tests; and $Q_m$ = 30 stands for a transducer loaded by its medium. These give $L_m = 1/[(2\pi f_s)^2 C_m]$ = 211.1 µH, $R_m = 2\pi f_s L_m/Q_m$ = 88.42 Ω and $f_p$ = 2.098 MHz. At $f_s$, Eq. (106) reduces to $Z_L = R_m/(1 + \mathrm{j}2\pi f_s C_0 R_m)$ = 79.6 − j26.5 Ω, since $2\pi f_s C_0 R_m$ = 0.333. In the simulation the piezo is the four elements `CL lnd 0 3e-10`, `RM lnd bm1 88.4194`, `LM bm1 bm2 0.000211086` and `CM bm2 0 3e-11` at the end of the cable (node `lnd`), or at `out` without cable. For a real piezo, the four values follow from a measured impedance curve: $C_0 + C_m$ from the capacitance well below $f_s$, $C_m/C_0 = (f_p/f_s)^2 - 1$ from the two resonances, $L_m$ from $f_s$ and $C_m$, and $R_m = 1/\mathrm{Re}\,Y_L(f_s)$, the inverse of the real part of the admittance at $f_s$. A piezo with several modes adds one motional branch per mode in parallel.

*Table 43. The illustrative piezo of Figure 45c, the Butterworth–Van Dyke circuit of Eq. (106), as simulated in `scripts/general_load_sim.py` and computed in `scripts/make_general_load_figure.py`. The first four values were chosen and the others follow from them; the piezo is not a particular part.*

| Quantity | Value | Chosen or derived |
|---|---|---|
| Clamped capacitance $C_0$ | 300 pF | chosen, equal to the capacitive load of the rest of the note |
| Motional capacitance $C_m$ | 30 pF | chosen, $C_m/C_0$ = 0.1 for a moderate coupling |
| Series resonance $f_s$ | 2.000 MHz | chosen, the frequency of the full-power tests |
| Mechanical quality factor $Q_m$ | 30 | chosen, a transducer loaded by its medium |
| Motional inductance $L_m$ | 211.1 µH | $1/[(2\pi f_s)^2 C_m]$ |
| Motional resistance $R_m$ | 88.42 Ω | $2\pi f_s L_m/Q_m$ |
| Parallel resonance $f_p$ | 2.098 MHz | $f_s\sqrt{1 + C_m/C_0}$ |
| Effective coupling $k_{\mathrm{eff}}^2$ | 0.091 | $1 - (f_s/f_p)^2 = C_m/(C_0 + C_m)$ |
| Impedance at $f_s$ | 79.6 − j26.5 Ω | $R_m/(1 + \mathrm{j}2\pi f_s C_0 R_m)$, from Eq. (106) |
| Smallest $\lvert Z_L \rvert$ | 80.4 Ω at 1.990 MHz | Eq. (106) |
| Largest $\lvert Z_L \rvert$ | 796 Ω at 2.107 MHz | Eq. (106) |
| Reflection on RG-62 at $f_s$ | $\Gamma_L$ = −0.05 − j0.16, $S$ = 1.41 | Eq. (104) |

![Figure 45](figures/fig30_load_models.png)

*Figure 45. The circuit of the general-load analysis (`scripts/make_load_models_schematic.py`). Top: the amplifier as its Thevenin voltage $V_{\mathrm{th}}$ behind its closed-loop output impedance $Z_o$ at outi, the series resistor $R_S$ (47 Ω, or 93 Ω for a series termination at the source), and the cable of characteristic impedance $Z_0$, velocity $v$ and length $\ell$, ending in the load $Z_L$. Bottom: the three loads. (a) 300 pF. (b) A series termination at the load, $R_T$ = 93 Ω in series with 300 pF. (c) The illustrative piezo, the Butterworth–Van Dyke circuit of Eq. (106) with the values of Table 43.*

*Stability.* The argument of Eq. (102) used only $\mathrm{Re}\,Z_c \ge 0$. A passive load has $|\Gamma_L| \le 1$, a cable keeps or reduces it, $|\Gamma_c| \le |\Gamma_L|$, and Eq. (104) gives $\mathrm{Re}\,Z_c = Z_0(1 - |\Gamma_c|^2)/|1 - \Gamma_c|^2$, which is not negative for $|\Gamma_c| \le 1$. Eq. (102) therefore covers any passive load at the end of any cable, a piezo's resonances and a series resistor at either end included, and the amplifier stays stable with all of them. The simulated loop gains of Table 44 bear this out: all eight cases keep phase margins of 55.2–60.3° and gain margins of 13.5–15.9 dB, each with a single crossing of unity. The piezo keeps the margins of 300 pF alone, 55.2° without cable and 58.4° behind 5 m of RG-62, because its motional branch has 8.9 kΩ of reactance at the 7.24 MHz crossover, against 73 Ω for $C_0$, and leaves $C_0$ alone in the loop.

*The largest current over all lengths.* In the plane of $\Gamma_c$, every passive cable and load lies within the unit circle, and a cable of length $\ell$ turns the load's $\Gamma_L$ clockwise by $2\theta$ on a circle of radius $|\Gamma_L|$ (Eq. (104)). A cable whose length is not fixed can thus present any point of that circle (Figure 46a). The disc of Eq. (103), mapped by Eq. (104), covers the side of low impedance, and a circle that reaches into it overloads the amplifier at the lengths that turn $\Gamma_c$ there. In the impedance plane, the circle $|\Gamma_c| = |\Gamma_L|$ passes through $Z_0/S$ and $Z_0 S$ on the real axis, with the voltage standing-wave ratio $S = (1 + |\Gamma_L|)/(1 - |\Gamma_L|)$; it is centred at $Z_0(S^2 + 1)/(2S)$ and has the radius $Z_0(S^2 - 1)/(2S)$. The smallest $|Z_s + Z_c|$ on it is the distance from $-Z_s$ to the centre less the radius. Since that distance is at least $\mathrm{Re}\,Z_s + Z_0(S^2 + 1)/(2S)$, the worst length draws at most

$$
|I(0)|_{\max} = \frac{V_{\mathrm{th}}}{\left|Z_s + Z_0\,\frac{S^2 + 1}{2S}\right| - Z_0\,\frac{S^2 - 1}{2S}} \le \frac{V_{\mathrm{th}}}{\mathrm{Re}\,Z_s + Z_0/S} ,
\tag{107}
$$

with equality when $Z_s$ is real; with $\mathrm{Im}\,Z_o$ = 0.75 Ω at 2 MHz, the two sides agree to three digits. No length of cable then overloads the amplifier if

$$
R_S + \mathrm{Re}\,Z_o + \frac{Z_0}{S} > \frac{V(f)}{I_{\mathrm{lim}}} ,
\tag{108}
$$

which is 111 Ω at 2 MHz. A capacitor reflects fully, $S = \infty$, and Eq. (108) then asks for $R_S + \mathrm{Re}\,Z_o$ above 111 Ω. The 47 Ω falls short, which is why every cable of Figure 43b overloads at some length; with RG-62, the worst length, 23.7 m, draws 2.15 A (Figure 46b). Behind 47 Ω, Eq. (108) requires $S$ < 1.44, or $|\Gamma_L|$ < 0.18, on RG-62, and behind 93 Ω $S$ < 4.99, or $|\Gamma_L|$ < 0.67 (Figure 46a).

*Series termination at the load.* A resistor $R_T$ in series with $C_L$ at the end of the cable makes $Z_L = R_T + 1/(\mathrm{j}\omega C_L)$. With $R_T = Z_0$, $Z_L - Z_0 = 1/(\mathrm{j}\omega C_L)$ and $Z_L + Z_0 = 2Z_0 + 1/(\mathrm{j}\omega C_L)$, so that Eq. (104) gives

$$
\Gamma_L = \frac{1}{1 + 2\mathrm{j}\omega C_L Z_0} , \qquad |\Gamma_L| = \frac{1}{\sqrt{1 + (2\omega C_L Z_0)^2}} .
\tag{109}
$$

The resistor absorbs the reflection only where $2\omega C_L Z_0$ exceeds about 1, above $1/(4\pi C_L Z_0)$ = 2.85 MHz for RG-62 and 300 pF. That covers the resonances of a short cable: 5 m of RG-62 with 300 pF looks like a short at its input at 5.92 MHz, where Eq. (109) gives $|\Gamma_L|$ = 0.43. The step of 10 V at the load then overshoots by 0.8 % instead of 30 % and settles to 1 % in 132 ns instead of 336 ns, with a rise from 10 % to 90 % in 62 ns instead of 37 ns (Table 44, Figure 46c), and the response at the load no longer peaks (Figure 46d). It does not cover the band of full power. At 2 MHz, $|\Gamma_L|$ = 0.82 and $S$ = 10.0, so Eq. (107) still draws 1.79 A at the worst length, 24.3 m, and more than 0.9 A from 9.3 m on (Figure 46b); the simulation at 24.4 m holds the current at 0.88 A with 14 % distortion (Table 44). The resistor also costs bandwidth. Across the capacitor, $V_C = V_L/(1 + \mathrm{j}\omega R_T C_L)$, and behind 5 m of RG-62 the response falls by 3 dB at 5.73 MHz, against 6.05 MHz for the same resistance at the amplifier's end. Far above, a capacitor at the end of a cable terminated at the load is charged by the incident current $V_{\mathrm{th}}/(Z_s + Z_0)$ alone, whereas one at the end of a cable matched at the source is charged by twice the incident current $V_{\mathrm{th}}/(2Z_0)$, because the wave reflects at it. Finally, $R_T$ carries the load's current and dissipates $(\omega C_L V_C)^2 R_T/2$ = 6.6 W at 100 V and 2 MHz, at the load.

*Series termination at the source.* $R_S = Z_0$ makes $\Gamma_s$ nearly zero, so the wave reflected at the load is absorbed at the amplifier's end. The response at the load is then that of Eq. (99), without peaking (Figure 46d), and the step settles in 137 ns without overshoot (Table 44). Eq. (107) bounds the current for any load and any length by $V_{\mathrm{th}}/(Z_0 + \mathrm{Re}\,Z_o)$, which is 1.08 A at 100 V for RG-62. That is still above 0.9 A at the worst lengths, from 12.4 m on at 2 MHz (Figure 46b). The simulation at 23.8 m holds the current at 0.88 A with 18 % distortion, and $R_S$ dissipates 31 W, because at that length nearly all of the amplifier's voltage lies across it (Table 44). A cable whose $Z_0$ exceeds $V/I_{\mathrm{lim}} - \mathrm{Re}\,Z_o$, 111 Ω at 2 MHz, could not overload the amplifier at any length when matched at the source, at the bandwidth of Eq. (99).

*A piezo near its resonance.* On RG-62, the illustrative piezo is nearly matched at its series resonance: Eq. (104) gives $\Gamma_L$ = −0.05 − j0.16, $|\Gamma_L|$ = 0.17 and $S$ = 1.41 at 2 MHz, within the bound of Eq. (108) for 47 Ω. Across the resonance, $\Gamma_L$ sweeps a loop from the capacitive edge of the chart through its centre and out towards $f_p$, where $|Z_L|$ peaks at 796 Ω (Figure 46a); away from the resonance, the piezo reflects fully like any capacitor. Near $f_s$ the cable therefore barely transforms the piezo, and the current at 100 V stays between 0.56 A and 0.89 A at any length (Eq. (107), Figure 46b). The piezo itself sets that current. Without cable, it draws 0.78 A at 100 V, and $|Z_L/(Z_s + Z_L)|$ = 0.65 leaves 65 V across it, while $R_S$ dissipates $|I|^2 R_S/2$ = 14 W and the motional resistance, which stands for the power that the piezo dissipates and radiates, 24 W. Behind 5 m of RG-62, the voltage across the piezo dips by 3.5 dB at its series resonance (Figure 46d). In the simulation, the current limiter already flattens the current's peaks at 0.70 A, where the drop across the NPN output transistor's 1 Ω emitter resistor approaches the limiter transistor's base-emitter voltage. The piezo then receives 61.6 V with 4.6 % distortion without cable, and 60.9 V with 11 % behind 5 m of RG-62 (Table 44). At a piezo's series resonance, the full-power envelope is thus limited by the piezo's own current rather than by the cable, and the measured $R_m$ belongs in Eq. (106) before a full-power drive near $f_s$ is planned.

A series resistor at the load thus removes a cable's ringing, at slightly more cost in bandwidth than the same resistor at the source, but it neither prevents the overload at the worst lengths nor avoids the dissipation. Near its resonance, a resonant load changes the current more than the cable does. Eqs. (104)–(108) need only the load's impedance, measured or modelled, to place any load and cable in Figure 46a and to bound the current, and Eq. (102) keeps the amplifier stable with all of them.

*Table 44. Design A with loads that are not a pure capacitance and with series termination at either end, on RG-62 (`scripts/general_load_sim.py`). Read as Table 41: the loop gain with the cable as a lossless line, and the step of ±5 V at the output and the full-power 2 MHz sine with the cable as a ladder of 0.1 m sections. The step and the load's amplitude are read across the load's capacitance ($C_L$, or $C_0$ of the piezo); the sine also gives the peak current in $R_S$, the power dissipated in $R_S$ and the NPN output transistor's dissipation. At 2 MHz, 23.8 m of RG-62 with 300 pF looks like a short at its input, and 24.4 m with 93 Ω in series with 300 pF presents the lowest input impedance, $Z_0/S$.*

| Load at the far end, cable | $R_S$ at the amplifier | Crossover | Phase margin | Gain margin | Step of 10 V at the load | 2 MHz at full power: load amplitude, THD | Peak current | Dissipated in $R_S$ | NPN output transistor |
|---|---|---|---|---|---|---|---|---|---|
| Piezo, no cable | 47 Ω | 7.24 MHz | 55.2° | 14.8 dB | — | 61.6 V, 4.6 % | 0.70 A | 12.7 W | 13.0 W |
| Piezo, 5 m | 47 Ω | 6.31 MHz | 58.4° | 13.5 dB | — | 60.9 V, 11.2 % | 0.75 A | 14.3 W | 14.3 W |
| 300 pF, 5 m | 47 Ω | 6.31 MHz | 58.4° | 13.5 dB | 30 %, 336 ns | — | — | — | — |
| 93 Ω in series with 300 pF, 5 m | 47 Ω | 6.92 MHz | 57.7° | 15.8 dB | 0.8 %, 132 ns | — | — | — | — |
| 300 pF, 5 m | 93 Ω | 6.61 MHz | 60.0° | 15.4 dB | 0.0 %, 137 ns | — | — | — | — |
| 300 pF, 23.8 m | 47 Ω | 6.31 MHz | 57.5° | 13.9 dB | — | 42.8 V, 57 % | 1.22 A | 16.3 W | 24.5 W |
| 93 Ω in series with 300 pF, 24.4 m | 47 Ω | 6.61 MHz | 59.4° | 15.8 dB | — | 75.6 V, 14 % | 0.88 A | 20.0 W | 24.9 W |
| 300 pF, 23.8 m | 93 Ω | 6.61 MHz | 60.3° | 15.9 dB | — | 70.4 V, 18 % | 0.88 A | 31.1 W | 16.3 W |

![Figure 46](figures/fig29_general_load.png){.tall}

*Figure 46. Loads that are not a pure capacitance, and series termination, on RG-62 (`scripts/make_general_load_figure.py`, from `scripts/general_load_sim.py` and `scripts/cable_stability.py`). (a) The plane of the reflection coefficient at the cable's input, $\Gamma_c$, for $Z_0$ = 93 Ω at 2 MHz. Every passive load lies inside the unit circle, with a short at its left end and an open at its right. Shaded: the inputs at which the full-power envelope, 100 V, needs more than 0.9 A with $R_S$ = 47 Ω at the amplifier (Eq. (103)); dashed outline: the same with $R_S$ = 93 Ω at the amplifier. A cable turns the load's $\Gamma_L$ clockwise on its dashed circle as its length grows (Eq. (104)), and the crosses mark the worst length, $\Gamma_c = -|\Gamma_L|$. 300 pF lies on the unit circle itself; the solid curve is the piezo's $\Gamma_L$ from 1.5 to 2.6 MHz. (b) The current at 100 V and 2 MHz against the length of RG-62, from Eqs. (104) and (105) with the simulated $Z_o$. The markers give the simulated peak currents of Table 44, which the current limiter holds below the linear current from about 0.7 A (the square at 24.4 m and the triangle at 23.8 m both lie at 0.88 A). (c) The simulated step of 10 V across the load's capacitance behind 5 m of RG-62. (d) $|V_C/V_{\mathrm{th}}|$ behind 5 m of RG-62 from Eq. (105), across the load's capacitance ($C_L$, or $C_0$ of the piezo), without the amplifier's own closed-loop response. The piezo coincides with 300 pF behind $R_S$ = 47 Ω except at its resonance, and the dotted curve is 300 pF without cable. Panels (b)–(d) share the legend below them: each case names $R_S$, at the amplifier's end of the cable, and the load at its far end.*

**Open balanced lines: ladder line, window line and twin-lead.** An open two-wire line has the least capacitance per metre of all. The questions are whether it radiates, what field it leaves around it, and what its inductance does. Ari and Giri give the impedance of two round wires of diameter $d$ at the centre spacing $D$ in air as (N. Ari and D. V. Giri, Sensor and Simulation Note 301, 1987, p. 6, Figure 1)

$$
Z_c = 120 \cosh^{-1}\!\left(\frac{D}{d}\right) \approx 120 \ln\!\left(\frac{2D}{d}\right) \quad (D \gg d) ,
\tag{110}
$$

in ohms, with $120\ \Omega = \eta_0/\pi$. With their $D$ written $s$ here, the spacing for a given impedance is $s = d\cosh(Z_0/120\ \Omega)$: 5.0 mm for a 300 Ω line of 0.81 mm wire (20 AWG), 21.7 mm for 450 Ω with 1.02 mm wire (18 AWG) and 152 mm for 600 Ω with 2.05 mm wire (12 AWG). In air, Eq. (94) gives 11.1, 7.4 and 5.6 pF/m and 1.00, 1.50 and 2.00 µH/m. A flat twin-lead's polyethylene web changes these figures by some tens of per cent, which does not change the conclusions below.

*Radiation.* Storer and King derived the radiation resistance of a balanced two-wire line with any termination by integrating the Poynting vector over a large sphere (J. E. Storer and R. King, Proc. IRE 39, 1408–1412 (1951), Eq. (5)). Ianconescu and Vulfin rewrite their result for a lossless line in terms of the load's reflection coefficient and show the two to be identical with the attenuation set to zero (R. Ianconescu and V. Vulfin, arXiv:1701.04878v3 (2018), p. 6, Eq. (36)):

$$
r_{\mathrm{rad}} = 60\ \Omega\, (kd)^2 \left[1 - \mathrm{sinc}(4kL)\right] \frac{1 + |\Gamma|^2}{\left|1 - \Gamma e^{-4\mathrm{j}kL}\right|^2} .
\tag{111}
$$

In their notation, $d$ is the spacing of the wires, the line runs from $z = -L$ to $z = L$, $k$ is the wavenumber, $\Gamma = (Z_L - Z_0)/(Z_L + Z_0)$ is the load's reflection coefficient, $\mathrm{sinc}(x) = \sin x/x$, and $r_{\mathrm{rad}} \equiv P_{\mathrm{rad}}/|I(-L)|^2$ refers the radiated power to the rms current at the generator (their Eq. (35)). In this note's symbols, their $d$ is $s$ and their $2L$ is $\ell$. For a line much shorter than a wavelength, $k\ell \ll 1$, the bracket is $1 - \mathrm{sinc}(2k\ell) \approx (2k\ell)^2/6$ and $e^{-2\mathrm{j}k\ell} \approx 1$. A capacitive load reflects fully, $|\Gamma| = 1$, and $|1 - \Gamma|^2 = 4Z_0^2/(Z_0^2 + |Z_L|^2)$. Eq. (111) then becomes

$$
r_{\mathrm{rad}} \approx 20\ \Omega\, (ks)^2 (k\ell)^2 \left(1 + \frac{|Z_L|^2}{Z_0^2}\right) ,
\tag{112}
$$

and the radiated power is $P_{\mathrm{rad}} = r_{\mathrm{rad}} I_0^2/2$ for a current of amplitude $I_0$. Eq. (112) has a simple reading. Its first term is a small loop of area $s\ell$, formed by the two wires and the load; its second is the electric dipole of the wires' opposite charges, $\pm C'V$ per metre at the spacing $s$, which carry the load's voltage $V = I_0|Z_L|$. That second term is the power $10\ \Omega \times k^4 (c\,p)^2$ of an electric dipole of moment $p = C'V s\ell$. For 3 m of the 300 Ω line at 2 MHz with 100 V across 300 pF, $I_0$ = 0.377 A, $k$ = 0.0419 m⁻¹ and $|Z_L|$ = 265 Ω. Eq. (111) then gives $r_{\mathrm{rad}}$ = 2.0 × 10⁻⁸ Ω (Eq. (112): 2.4 × 10⁻⁸ Ω) and $P_{\mathrm{rad}}$ = 1.4 nW, against the 18.9 VA of reactive power that the load circulates. At 10 MHz with the same 0.377 A (20 V), the line radiates 0.70 µW, and the 600 Ω line, with 30 times the spacing, radiates 0.99 µW at 2 MHz and 0.72 mW at 10 MHz (Table 45). A short balanced line therefore radiates nothing that matters.

*Common-mode current.* These figures assume equal and opposite currents in the two wires. Where the line is driven from a single-ended amplifier with its return wire grounded at both ends, or where any second path joins the amplifier's ground to the load's, part of the return current flows elsewhere. That common-mode part radiates as a short wire with uniform current $I_{\mathrm{cm}}$, whose end charges $\pm I_{\mathrm{cm}}/(\mathrm{j}\omega)$ form an electric dipole of moment $I_{\mathrm{cm}}\ell/\omega$. The electric-dipole power of Eq. (112), $10\ \Omega \times k^4 (c\,p)^2$ with $c\,p = I_{\mathrm{cm}}\ell/k$, gives the radiation resistance

$$
R_{\mathrm{cm}} = 20\ \Omega\, (k\ell)^2 = 80\pi^2 \left(\frac{\ell}{\lambda}\right)^2 \Omega .
\tag{113}
$$

For 3 m at 2 MHz, Eq. (113) gives $R_{\mathrm{cm}}$ = 0.32 Ω, and 10 mA of common-mode current radiates 16 µW, four orders of magnitude more than the line's balanced current. A balanced line therefore belongs with a balanced drive, such as the bridge of Section 5.9.

*The field around the line.* What distinguishes an open line from a coaxial cable is the field it leaves around itself, which a coax keeps between its conductors. At a distance $r$ from the line, with $s \ll r \ll \ell$, the wires' charges $\pm C'V_0$ per metre set up the potential $(C'V_0/2\pi\varepsilon_0)\ln(r_2/r_1)$, where $r_1$ and $r_2$ are the distances to the two wires. For $r \gg s$ this is $C'V_0 s\cos\phi/(2\pi\varepsilon_0 r)$, a two-dimensional dipole, and the two opposite currents give the matching magnetic field by the same superposition. The field's magnitude is the same in every direction around the line:

$$
|E| = \frac{C' V_0\, s}{2\pi\varepsilon_0 r^2} , \qquad |H| = \frac{I_0\, s}{2\pi r^2} .
\tag{114}
$$

At 10 cm from the 300 Ω line with 100 V and 0.377 A at 2 MHz, the field is 9.9 V/m and 30 mA/m, which induces $\omega\mu_0|H|A$ = 0.47 mV in a victim loop of 10 cm². The 600 Ω line, with 30 times the spacing, leaves 152 V/m, 0.91 A/m and 14 mV. That matters beside photodiodes and other sensitive inputs, and it falls as $1/r^2$, to a hundredth at 1 m.

*Inductance.* The decisive limit is the line's inductance. An open line has four to eight times the inductance per metre of RG-58, so by Eq. (98) it may be only 0.34 m (300 Ω), 0.22 m (450 Ω) or 0.17 m (600 Ω) long behind 47 Ω before it peaks into 300 pF. At 1 m it peaks by 2.5–5.1 dB, and at 3 m by 6.5–9.5 dB (Table 45). Matching the source to 300–600 Ω (Eq. (99)) removes the peak but leaves 0.9–1.8 MHz into 300 pF. The same numbers show why a short open line serves a small load well. For example, 10 cm of the 300 Ω line feeding a 10 pF Pockels cell put 100 nH in series with 11.1 pF, a resonance at 151 MHz, with a one-way delay of 0.33 ns.

*Table 45. Open two-wire lines in air (Eq. (110)) between the amplifier and 300 pF (`scripts/balanced_line_fields.py`). The radiated power is Eq. (111) for 3 m, with 100 V across the load at 2 MHz (0.377 A) and the same 0.377 A at 10 MHz (20 V). The field is Eq. (114) at 10 cm, at 2 MHz with 100 V and 0.377 A, with the EMF in a victim loop of 10 cm². The response at the load is Eq. (95) behind 47 Ω: the −3 dB frequency and the peaking.*

| Line | Spacing $s$ | $C'$ / $L'$, Eq. (94) | $\ell_{\max}$, Eq. (98) | 0.1 m | 1 m | 3 m | Radiated, 3 m: 2 MHz / 10 MHz | At 10 cm: $E$, $H$, EMF |
|---|---|---|---|---|---|---|---|---|
| 300 Ω, 0.81 mm wire | 5.0 mm | 11.1 pF/m / 1.00 µH/m | 0.34 m | 13.2 MHz, 0 dB | 12.5 MHz, 2.5 dB | 7.9 MHz, 6.5 dB | 1.4 nW / 0.70 µW | 9.9 V/m, 30 mA/m, 0.47 mV |
| 450 Ω, 1.02 mm wire | 21.7 mm | 7.4 pF/m / 1.50 µH/m | 0.22 m | 14.2 MHz, 0 dB | 10.7 MHz, 4.0 dB | 6.5 MHz, 8.3 dB | 22 nW / 14 µW | 29 V/m, 0.13 A/m, 2.1 mV |
| 600 Ω, 2.05 mm wire | 152 mm | 5.6 pF/m / 2.00 µH/m | 0.17 m | 15.1 MHz, 0 dB | 9.5 MHz, 5.1 dB | 5.7 MHz, 9.5 dB | 0.99 µW / 0.72 mW | 152 V/m, 0.91 A/m, 14 mV |

**Two coaxial cables for the bridge.** The bridge of Section 5.9 drives a floating load from both ends. With a coaxial cable from each side, each side drives its own cable, and the pair forms a shielded balanced line of twice the coax's impedance. Each side then charges its own cable's full capacitance to the shield: 66.9 pF/m with two 75 Ω RG-59, a balanced pair of 150 Ω, and 44.3 pF/m with two RG-62, which is therefore the better pair. Each side's resonance is that of Figure 42 with the side's own $R_S$, with the floating load counted twice, because its middle is a virtual ground. Doubling $C$ in Eq. (97) lowers $f_0$ by $\sqrt{2}$ and raises $\zeta$ by $\sqrt{2}$. Conoptics' drivers for modulators with a lumped capacitance use this arrangement, two coaxial cables driving the modulator push-pull (Electro-Optic Components and Systems, product specifications, 2009, p. 4), and its 750 Vpp Model 302RM is specified with two 3 m RG-62 cables (M302RM manual, 2016, p. 3).

**Twinax.** A shielded pair is the one-cable form of the same balanced line. Ari and Giri give the line parameters of two wires of radii $r_1$ and $r_2$, at the distances $D_1$ and $D_2$ from the axis of a circular shield of radius $r_s$ and at the angle $\theta_{1,2}$ to each other (Note 301, p. 10, Figure 10, for $r_i \ll D_{1,2}$ and $r_i \ll r_s - D_i$). The diagonal and off-diagonal elements of their inductance matrix are

$$
L'_{1,1} = \frac{\mu_o}{2\pi} \ln\!\left(\frac{r_s^2 - D_1^2}{r_s\, r_1}\right) ,
\tag{115}
$$

$$
L'_{1,2} = \frac{\mu_o}{2\pi} \ln\!\left\{\frac{D_1}{r_s}\sqrt{\frac{(D_1 D_2)^2 + r_s^4 - 2 D_1 D_2 r_s^2 \cos\theta_{12}}{(D_1 D_2)^2 + D_1^4 - 2 D_2 D_1^3 \cos\theta_{12}}}\right\} ,
\tag{116}
$$

and their characteristic-impedance matrix is $(\tilde Z_{c\,i,j}) = (c/\sqrt{\varepsilon_r})(L'_{i,j})$, with $c = 1/\sqrt{\mu_o\varepsilon_o}$. A twinax is the symmetric pair, $D_1 = D_2 = s/2$, $\theta_{12} = \pi$, $r_1 = r_2 = d/2$ and $r_s = D/2$, in this note's symbols of wire diameter $d$, centre spacing $s$ and shield diameter $D$. With $\cos\theta_{12} = -1$, the root of Eq. (116) becomes $(r_s^2 + D_1^2)/(2D_1^2)$, so that $L'_{1,2} = (\mu_o/2\pi)\ln[(r_s^2 + D_1^2)/(2D_1 r_s)]$. The differential mode carries $+I$ in one wire and $-I$ in the other, so its impedance is $2(\tilde Z_{c\,1,1} - \tilde Z_{c\,1,2})$, which Eqs. (115) and (116) give, with $\mu_o c/\pi$ = 120 Ω, as

$$
Z_{\mathrm{diff}} = \frac{120\ \Omega}{\sqrt{\varepsilon_r}} \ln\!\left[\frac{2s}{d} \cdot \frac{1 - (s/D)^2}{1 + (s/D)^2}\right] .
\tag{117}
$$

In antiphase drive each wire's charge per metre is the differential capacitance $C'_{\mathrm{diff}} = 1/(vZ_{\mathrm{diff}})$ times the full voltage between the wires, which is twice the voltage of either side. Each side therefore charges, per metre,

$$
C'_{\mathrm{side}} = 2\, C'_{\mathrm{diff}} = \frac{2}{v Z_{\mathrm{diff}}} ,
\tag{118}
$$

as much as a single coaxial cable of half the differential impedance. Belden's 100 Ω twinax 9207 checks Eq. (117). Its 20 AWG conductors of 0.036 in (0.91 mm), each insulated to 0.083 in (2.1 mm) of polyethylene and taken as touching, lie under polyethylene of 0.236 in (5.99 mm) over the pair, with a velocity of 66 %, so that $\varepsilon_r$ = 2.30 (data sheet, revision 0.535, p. 1). Eq. (117) gives (120 Ω/1.515) × ln[(2 × 2.11/0.914) × (1 − 0.124)/(1 + 0.124)] = 101 Ω, against the specified 100 Ω. Ari and Giri's capacitance matrix gives 78.7 pF/m for one conductor against the other and the shield, against the specified 75.5 pF/m. In antiphase drive, Eq. (118) gives about 100 pF/m per side, as much as RG-58. Twinax is thus a shielded and balanced cable for the bridge, and the bridge's two 47 Ω resistors nearly match its differential impedance of 100 Ω, so a long run is source-matched. Its capacitance per side, however, is that of RG-58, and its UL rating of 300 V covers the 141 V rms between its conductors at full swing (p. 2). Conoptics uses twinax for its 100 Ω and 50 Ω balanced-line modulator drivers of 25–100 MHz (2009 specifications, p. 4).

**Triax with a driven inner shield.** A triaxial cable adds a second shield around a coax, and driving the inner shield, the guard, at the signal's voltage removes the signal conductor's capacitance to it, as in electrometers. For a full-power drive it does not help. Belden 9222, a triax of the RG-58 type, has 101 pF/m between its centre conductor and the inner shield, 50 Ω, a velocity of 66 % and a rating of 1400 V rms (data sheet, revision 0.481, pp. 1–2); the capacitance between its two shields is not specified. The shields are separated only by the inner jacket of 0.177 in (4.50 mm), over an insulation of 0.12 in (3.0 mm) and the inner braid. For a polyethylene jacket ($\varepsilon_r$ = 2.3, assumed) over a braid 0.3–0.4 mm thick (assumed), the coaxial capacitance $2\pi\varepsilon_0\varepsilon_r/\ln(b/a)$, with $a$ = 1.82–1.92 mm and $b$ = 2.25 mm, comes to 0.61–0.82 nF/m, six to eight times the signal pair's. Whatever drives the guard must charge that capacitance: for 2 m at 2 MHz with 100 V, it must supply 1.5–2.1 A, against the 0.25 A that a plain coax's 202 pF draw. To cancel the signal conductor's capacitance, the guard must also follow the load's voltage rather than the amplifier's. Driven from outi, it differs from the load by the divider of $R_S$ and $C_L$, $|\mathrm{j}\omega R_S C_L/(1 + \mathrm{j}\omega R_S C_L)|$, which is 0.17 of the voltage at 2 MHz and 0.66 at 10 MHz, and that fraction of the 101 pF/m remains. A driven guard thus hands the cable's charging current to a second, larger driver rather than removing it.

**The cables compared.** Table 46 collects every cable considered here against this amplifier's 47 Ω output and a 300 pF load.

*Table 46. The cables of this section against the 47 Ω output and a 300 pF load. The capacitance is the one that each driven side charges per metre; the response follows from Eqs. (95) and (98) (Tables 40 and 45).*

| Cable | Capacitance charged per side | Behind 47 Ω into 300 pF | Assessment |
|---|---|---|---|
| RG-58, 50 Ω coax | 101 pF/m | no peaking at any length; nearly matched by $R_S$ | usable up to 1–2 m; the most capacitance per metre; at full power and 2 MHz, overloads between 4.3 m and 39 m (Eq. (103)) |
| RG-59, 75 Ω coax | 66.9 pF/m | peaks beyond 1.1 m; 0.4 dB at 2 m | usable up to about 1 m |
| RG-62, 93 Ω coax | 44.3 pF/m | peaks beyond 0.99 m; 0.8 dB at 2 m | the best single cable up to 1–2 m; at full power and 2 MHz, overloads between 7.8 m and 40 m |
| RG-63, 125 Ω, and RG-114, 185 Ω coax | 32.9 and 21.3 pF/m | peak beyond 0.69 m and 0.47 m; 2.0 dB and 3.5 dB at 2 m | only with $R_S = Z_0$, and then 4.2 MHz and 2.9 MHz into 300 pF; RG-114 at full power and 2 MHz overloads between 9.3 m and 29 m |
| Two RG-59 or two RG-62, for the bridge | 66.9 or 44.3 pF/m | each side as in Figure 42, with the load doubled | shielded; two RG-62 make the better pair |
| 100 Ω twinax (Belden 9207), for the bridge | about 100 pF/m (Eq. (118)) | source-matched by the two 47 Ω resistors | shielded and balanced in one cable, with the capacitance of RG-58 |
| Open line, 300–600 Ω | 11.1–5.6 pF/m single-ended; 22–11 pF/m per side in a bridge | peaks beyond 0.34–0.17 m | negligible radiation, but 10–150 V/m at 10 cm; short runs to small loads, with a balanced drive |
| Triax with a driven inner shield (Belden 9222) | 101 pF/m on the signal; 0.61–0.82 nF/m on the guard (estimate) | — | hands the charging current to a larger guard driver; no gain at full power |

**What the documents of commercial amplifiers say.** The documents collected for this section, the manuals, data sheets and application notes of commercial high-voltage amplifiers and modulator drivers (`refs/commercial_amplifiers/`, with their sources in its README), treat the cable in one of three ways. None of them terminates the cable at a lumped capacitive load.
- *The cable counts as load and must be short.* Trek's data sheet for its 2200 series states that the supplied cable's 30.8 pF/ft must be counted as part of the load and lowers the slew rate and the large-signal bandwidth, that the cable should be kept short, and that it may be cut short and continued with two loose leads (data sheet, p. 2, footnote 2). Pendulum's A400 manual counts about 100 pF/m of coaxial cable in the load and describes how the slew rate falls as the load's capacitance grows (manual, p. 3, printed p. 2). Tabor specifies its 9100A/9200A with a source impedance of 0.1 Ω and states that up to 100 pF of load has minimal effect on the bandwidth, whereas 1 nF reduces the full-power bandwidth to 100 kHz (data sheet, p. 2). NF specifies the output impedance of its HSA42011 as $[0.19 + 0.0155\sqrt{f}\,(1 + \mathrm{j})]$ Ω (specifications, p. 1), the impedance of a closed loop, which rises with frequency.
- *A series resistor for stability, with the cable kept short.* Falco Systems puts a series resistance of about 200 Ω in the output of the WMA-300A, asks for coaxial cable no longer than 3 m to limit radio emission, and notes that the cable's 100 pF per metre can dominate a small load (user manual, p. 2). Its application note gives the reasons for such a resistor quoted above (pp. 4–5).
- *A matched line where the load or the pulse calls for it.* Berkeley Nucleonics' PVX-4140 pulse generator is series-terminated in the 75 Ω of the RG-59 cable supplied with it, and its manual recommends the shortest possible cable (operation manual, web edition, Section 4.1). Conoptics' wideband modulator drivers use 100 Ω and 50 Ω balanced lines on twinax, and its drivers for lumped loads two coaxial cables push-pull (2009 specifications, p. 4).

In the published literature, Müller drove an 82 pF modulator through 25 cm of RG-58 and recommends a low-capacitance cable such as RG-63 for longer runs (Rev. Sci. Instrum. 76, 084701 (2005), https://doi.org/10.1063/1.1988272; arXiv:physics/0506050, p. 2). His amplifier's bandwidth is about 1 MHz (p. 2), and with 82 pF a metre of RG-63 resonates near 20 MHz, far above that band, whereas with 300 pF behind 47 Ω at 10 MHz it peaks (Table 40).

**What this means for the amplifier.** $R_S$ stays at 47 Ω, which the loop sets. The amplifier belongs within about a metre of the load, connected by a low-capacitance 93 Ω cable such as RG-62, which halves the cable's share of the load against RG-58 and does not peak up to 1 m; RG-58 is the choice where a 50 Ω cable is wanted, up to about 2 m. For the bridge, two RG-62 cables serve best, and a 100 Ω twinax is the one-cable alternative, nearly source-matched by the two 47 Ω resistors. A long single-ended run of RG-58 needs no termination beyond the 47 Ω and cannot make the amplifier oscillate (Eq. (102)), but at full power and 2 MHz it overloads the amplifier between 4.3 m and 39 m (Eq. (103)); a long run of a cable of higher impedance needs $R_S$ raised to that impedance and accepts the bandwidth of Eq. (99). A series resistor at the load damps a ringing cable at slightly more cost in bandwidth than the same resistor at the source, does not prevent the overload at full power and dissipates up to 6.6 W at the load (Eq. (109)); a piezo near its series resonance draws a current set by its motional resistance, which reaches the limiter's onset without any cable (Table 44). Open balanced lines suit only short runs to small loads, and a driven triax guard does not pay at full power.

### 5.19 A digital protection supervisor

Section 5.13 found that the output stage does not survive a sustained short and needs a shutdown that estimates each output transistor's dissipation and acts within about 1 ms. This section plans that shutdown as a supervisor in the firmware of a small microcontroller, together with the parts around it, and works out what the supervisor must sample. Slow, averaged signals suffice: the current that each output transistor draws from its rail and the output voltage, both averaged over some 10–20 µs and sampled at tens of kilosamples per second. No converter has to resolve the 2 MHz drive. The threshold and the averaging time are set in the firmware, so the section gives their cases rather than fixed values. Figure 47 shows the supervisor; the circuit has not been built or simulated.

![Figure 47](figures/fig33_supervisor_flow.png)

*Figure 47. The recommended protection supervisor (`scripts/flow_supervisor.py`). Each output transistor's collector current, averaged by a shunt and the transistor's local decoupling, reaches a slow multiplexed converter through a difference amplifier for the rail's common-mode voltage and an anti-alias filter; the output voltage at outi reaches it through a divider and the same filter, and the rails and the heat-sink temperature through dividers and a thermistor. The firmware estimates each transistor's dissipation (Eq. (120)), averages it, compares the larger estimate with the threshold, applies a rule for second breakdown and watches the rails and the heat sink. An enable line, held by a watchdog and broken by a heat-sink thermostat, switches the VAS cascodes off. The threshold, the averaging time and the rule's contour are left open.*

**The time scales of heat and second breakdown.** The supervisor acts on two dangers that Section 5.13 quantified. The junction temperature follows the dissipation through the transistor's thermal impedance, and Eq. (56) averages the dissipation with a time constant $\tau$ of 0.2–1 ms. Second breakdown limits pulses at high voltage that last about 1 ms or longer, whereas the MJE15034's sister parts show no such limit below their current ratings for pulses of 0.1 ms (Table 21), and the specified load's stresses at high voltage last about 100 ns per edge (Section 5.5). The supervisor therefore needs information on time scales from about 10 µs to 1 ms and nothing faster. Its converter can be slow, and it does not have to resolve the drive waveform or its harmonics.

**The dissipation of an output transistor.** The upper, NPN output transistor carries the current $i_N$ from the positive rail $V_R$ = 120 V through its emitter resistor $R_O$ = 1 Ω to outi, where the voltage is $v_o$; the lower, PNP one carries $i_P$ to the negative rail. Averaged over a time, written $\langle\cdot\rangle$, the upper transistor dissipates

$$
P_N = \langle (V_R - v_o - R_O\, i_N)\, i_N \rangle = V_R \langle i_N \rangle - \langle v_o\, i_N \rangle - R_O \langle i_N^2 \rangle ,
\tag{119}
$$

and the lower one $P_P = V_R\langle i_P\rangle + \langle v_o\, i_P\rangle - R_O\langle i_P^2\rangle$. The first term of Eq. (119) is the power that the rail delivers through the transistor. The class-AB stage splits the output current between the two rails, each transistor carrying one sign of it plus the idle current, so $\langle i_N\rangle$ and $\langle i_P\rangle$ are averages of the rectified output current, available on the rail side at fixed potentials. The second term is the power that the transistor passes on to outi. It is the only term that needs $v_o$ and the current at the same instant, and for a capacitive load driven symmetrically it reduces to the small power in the output network.

**The load's reactive power misses a short.** A simpler quantity, the reactive power of the load from its rectified voltage and current, does not measure this dissipation, because it scales with the voltage across the load, not with the voltage across the transistor. In a short at the output connector the load voltage is zero and so is the reactive power, while the conducting transistor dissipates up to 75 W (Eq. (54)). A 10 V sine at 2 MHz into 3 nF draws the same 0.377 A peak as full power into 300 pF, so each transistor dissipates the same 12.7 W, yet the load's reactive power is 1.9 var against 18.9 var at full power. The rectified current is the right signal, but taken on the supply side and multiplied by the voltage across the transistor.

**Slow estimates from averaged signals.** The supervisor measures the averaged collector currents $\bar i_N$ and $\bar i_P$ and the averaged output voltage $\bar v_o$, all averaged over the same window of some 10–20 µs, together with the rails. At each sample it forms

$$
\hat P_N = (V_R - \bar v_o)\, \bar i_N , \qquad \hat P_P = (V_R + \bar v_o)\, \bar i_P ,
\tag{120}
$$

averages each estimate with the time constant $\tau$ of Eq. (56), and compares the larger with the threshold $P_{th}$. A variant drops the voltage channel and uses $V_R\, \bar i$ for both transistors, the rail voltage times the rectified current. Multiplying averages instead of averaging the product loses one quantity: the average of a product is the product of the averages plus the covariance of the two signals over the window, so that, by Eqs. (119) and (120),

$$
\hat P_N - P_N = \mathrm{cov}(v_o, i_N) + R_O \langle i_N^2 \rangle , \qquad \hat P_P - P_P = -\mathrm{cov}(v_o, i_P) + R_O \langle i_P^2 \rangle .
\tag{121}
$$

When the drive is slower than the window, as for shorts, slow scans and most of a step into a large stack, $v_o$ and the currents hardly change within it, the covariance is small, and the estimate follows the instantaneous dissipation. When the drive is faster than the window, the averages are averages over a period, and Eq. (121) gives the covariance over one period. Its sign and size depend on the waveform; Table 47 collects the cases worked out below.

**The size of the covariance error.** *Sine drive.* With a capacitor $C_L$ behind $R_S$ driven by a sine of amplitude $V_a$, frequency $f$ and offset $V_{dc}$, the output current is $i_o = I_p\cos\theta$ with $I_p = 2\pi f C_L V_a$, the upper transistor carries it for $\lvert\theta\rvert < \pi/2$, and outi is at $v_o = V_{dc} + V_a\sin\theta + R_S\, i_o$. The load voltage is in quadrature with the current and averages out against it; only the drop across $R_S$ does not. Integrating Eqs. (119) and (120) over a period in the class-B split gives

$$
P_N = (V_R - V_{dc})\, \frac{I_p}{\pi} - (R_S + R_O)\, \frac{I_p^2}{4} , \qquad \hat P_N = (V_R - V_{dc})\, \frac{I_p}{\pi} ,
\tag{122}
$$

and the same with $V_R + V_{dc}$ for the lower transistor. For every sine, at any amplitude, offset and frequency, the estimate therefore reads high by $(R_S + R_O)\, I_p^2/4$ and never low. At full power into 300 pF at 2 MHz, $I_p$ = 2π × 2 MHz × 300 pF × 100 V = 0.377 A, and Eq. (122) gives a true dissipation of 120 V × 0.377 A/π − 48 Ω × (0.377 A)²/4 = 14.40 W − 1.71 W = 12.69 W against a reading of 14.40 W. Added to the simulated 14.4 W and 12.8 W of Table A, the 1.71 W makes the NPN read 16.1 W and the PNP 14.5 W.

*Shorts and resistive loads.* In a short behind $R_S$, outi is at $R_S$ times the current, so $v_o$ is high when the transistor conducts and the covariance is positive. With a 40 V command, 0.851 A flows at $V_{CE}$ = 79.1 V; the transistor dissipates 67.4 W and the estimate reads 68.1 W. A resistive load draws its current in phase with $v_o$, and the estimate again reads high.

*Two-level drive.* A square wave between $V_1$ and $V_2$ that spends the fraction $D$ of its time at $V_2$ moves the charge $Q = C_L\,(V_2 - V_1)$ through each transistor per period, on the rising edge through the upper one and on the falling edge through the lower one. With transitions at a constant current $I_t$, Eqs. (119) and (120) give the energies per period

$$
E_N = Q\left(V_R - \frac{V_1 + V_2}{2} - (R_S + R_O)\, I_t\right) , \qquad \hat E_N = Q\, (V_R - \bar v_o) ,
\tag{123}
$$

with $\bar v_o = V_1 + D\,(V_2 - V_1)$, and the same with $V_R + \ldots$ for the lower transistor. By Eq. (123), at 50 % duty the averaged output voltage equals the mean level of the transitions and the estimate is exact apart from the $R_S$ term; away from 50 %, one transistor reads high and the other low. For a stack driven between 0 and 100 V with slow transitions of 50 mA, the larger estimate is 0.75, 1.01 and 1.28 times the larger true dissipation at duties of 5 %, 50 % and 95 %; for bipolar drive between −100 V and +100 V it is 1.02–1.78 (Figure 48). The worst two-level case is drive between 0 and 113 V with a vanishing duty: the hotter, lower transistor conducts at the mean level of 56.5 V while $\bar v_o$ tends to zero, and the ratio tends to 120 V/(120 V + 56.5 V) = 0.68.

![Figure 48](figures/fig34_supervisor_estimate.png)

*Figure 48. The larger of the two slow estimates divided by the larger true dissipation, against the duty of two-level drive faster than the averaging, with transitions at 50 mA (`scripts/supervisor_estimates.py`, Eqs. (120) and (123)): stack drive between 0 and 100 V and bipolar drive between −100 V and +100 V, with the averaged output voltage (solid) and with the rail voltage alone (dashed). The horizontal lines mark the floor for two-level drive, 0.68, and the floor for any waveform, 0.515 (Eq. (124)).*

*Any waveform.* For a load without a DC path, such as a capacitor, a piezo stack or an open cable, both transistors move the same charge $Q$ per period. The hotter one dissipates at most $(V_R + V_{max})\,Q$, because its $V_{CE}$ never exceeds $V_R + V_{max}$, where $V_{max}$ = 113 V is the clipping level; the larger estimate is $(V_R + \lvert\bar v_o\rvert)\,Q \ge V_R\, Q$. Hence

$$
\frac{\max(\hat P_N, \hat P_P)}{\max(P_N, P_P)} \ge \frac{V_R}{V_R + V_{max}} = \frac{120\ \mathrm{V}}{233\ \mathrm{V}} = 0.515 .
\tag{124}
$$

The bound of Eq. (124) holds for the variant with the rail voltage alone as well, for each transistor and for any load. Only contrived drive approaches it. Among 200,000 random piecewise-linear waveforms the smallest ratio was 0.75, and a long dwell near −113 V followed by many small fast cycles near +113 V gives 0.92, 0.67 and 0.60 with 10, 100 and 1000 cycles (`scripts_archive/supervisor_estimate_checks.py`). The variant without the voltage channel reads 0.72 in ordinary stack drive and over-reads a resistive load at high output: a 1 kΩ load at +100 V DC reads 18.0 W where the NPN dissipates 3.0 W (Table 47). The averaged output voltage is therefore worth its channel, and the rule for second breakdown needs it anyway.

*Table 47. The slow estimates against the true dissipation (`scripts/supervisor_estimates.py`, class-B split plus the idle current; the second row with the simulated dissipation of Table A). Rows marked "ratio" give the larger estimate divided by the larger true dissipation, for drive faster than the averaging.*

| Case | True dissipation | Averaged output voltage, Eq. (120) | Rail voltage only | Load's reactive power |
|---|---|---|---|---|
| Full power, 300 pF at 2 MHz, closed form, Eq. (122) | 12.69 W | 14.40 W | 14.40 W | 18.9 var |
| Full power, 300 pF at 2 MHz, simulated | 14.4 W (NPN), 12.8 W (PNP) | 16.1 W, 14.5 W | 16.1 W, 14.5 W | 18.9 var |
| 10 V at 2 MHz into 3 nF | 12.69 W | 14.40 W | 14.40 W | 1.9 var |
| Short behind $R_S$, 40 V command | 67.4 W | 68.1 W | 102.1 W | 0 |
| 1 kΩ at +100 V DC, NPN with the idle current | 3.0 W | 3.0 W | 18.0 W | 0 |
| Stack drive, 0 to 100 V, duty 5 %, 50 %, 95 % (ratio) | — | 0.75, 1.01, 1.28 | 0.72 | — |
| Bipolar drive, ±100 V, duty 5 %, 50 %, 95 % (ratio) | — | 1.78, 1.02, 1.78 | 1.02 | — |
| Worst two-level drive (ratio) | — | 0.68 | 0.68 | — |
| Worst waveform, Eq. (124) (ratio) | — | 0.515 | 0.515 | — |

**The threshold and its temperature dependence.** Two conditions bound the threshold. First, it must protect: a transistor that runs at its steady limit, $(T_{J,max} - T_C)/R_{\theta JC}$ = (150 °C − 60 °C)/(2.5 K/W) = 36 W with the case at the 60 °C assumed in Section 5.13, must read at least $P_{th}$. Since the estimate reads at least the fraction $r$ of the true dissipation,

$$
P_{th} \le r\, \frac{T_{J,max} - T_C}{R_{\theta JC}} .
\tag{125}
$$

Second, it must not trip in specified operation. At full power into 300 pF the NPN reads 16.1 W (Table 47). The crossover current, which Section 3.1 expects to roughly double after sustained full power, would add about its present share again, 14.4 W − 12.7 W = 1.7 W, for about 17.8 W when warm; this is an estimate, not a simulation. The threshold is set in the firmware and can follow the heat-sink temperature through $T_C$, and Table 48 gives the two cases that bracket it. With $r$ = 0.515, the floor for any waveform, the threshold protects against every drive but leaves 0.7 W above the warm reading at a 60 °C case. With $r$ = 0.68, the floor for two-level drive, it leaves 6.7 W, but contrived drive can then reach 1.32 times the steady limit before the supervisor acts, and shorts behind $R_S$ with DC commands of 8.0–10.5 V, which leave the DC line (Table 19) at 19–24.5 W, stay below the threshold and are left to the rule for second breakdown.

*Table 48. Two cases for the threshold $P_{th}$, which the firmware sets (Eq. (125), `scripts/supervisor_estimates.py`). The margins are those of the NPN's reading at full power into 300 pF, 16.1 W, and about 17.8 W when warm.*

| | Any waveform, $r$ = 0.515 | Sine and two-level drive, $r$ = 0.68 |
|---|---|---|
| Ceiling at a case of 40 °C, 60 °C, 80 °C | 22.7 W, 18.5 W, 14.4 W | 29.9 W, 24.5 W, 19.0 W |
| Margin over the full-power reading at 60 °C, cold and warm | 2.4 W and 0.7 W | 8.4 W and 6.7 W |
| Drive that can exceed the steady limit before a trip | none | contrived multi-level drive, up to 1.32 times |
| Shorts behind $R_S$ beyond the DC line (19 W and more) | all trip | those of 19–24.5 W (commands of 8.0–10.5 V) do not |
| 75 W short trips after, $\tau$ = 0.3 ms and 1 ms | 0.085 ms and 0.28 ms | 0.12 ms and 0.40 ms |

**The averaging time and large stacks.** The averaging time $\tau$ is a firmware setting as well. For an event much shorter than $\tau$, the averaged estimate rises by about the event's energy divided by $\tau$, so a single event trips the supervisor once its energy exceeds roughly

$$
E \approx P_{th}\, \tau .
\tag{126}
$$

By Eq. (126) that is 5.6–7.3 mJ with $\tau$ = 0.3 ms and 18.5–24.5 mJ with $\tau$ = 1 ms for the two cases of Table 48. A full-scale step on the 650 nF PC4QM stack of Section 5.16 is such an event. Falling from 100 V to 0 V at the 1.2 A limit, it starts the PNP at $V_{CE}$ = 120 V + 100 V − 1.2 A × 48 Ω = 162.4 V and holds the limit for $C_L\,(100\ \mathrm{V} - I_{lim}R_S)/I_{lim}$ = 650 nF × 43.6 V/1.2 A = 23.6 µs, after which the stack discharges through $R_S$ with outi held at 0 V. The rail delivers $Q V_R$ with $Q$ = 65 µC, the stack gives up $Q$ × 50 V, and $R_S$ takes $E_{R_S} = I_{lim}^2 R_S\,(t_{lim} + R_S C_L/2)$ = 2.63 mJ, so the PNP takes 65 µC × 170 V − 2.63 mJ = 8.42 mJ; the rising step costs the NPN 65 µC × 70 V − 2.63 mJ = 1.92 mJ. Averaged with $\tau$ = 0.3 ms, the falling step's dissipation peaks at 21.4 W, which trips the first case of Table 48 and not the second; with $\tau$ = 1 ms it peaks at 7.5 W and trips neither. With $\tau$ = 1 ms the 75 W short still trips after 0.28–0.40 ms, within the 1 ms that Section 5.13 asks for the MJE15034; the FDD5N50NZ needs 0.2–0.3 ms.

**A rule for second breakdown.** The same averaged signals give each transistor's averaged operating point, $\bar V_{CE}$ and $\bar i$, and the firmware can trip when that point stays above a contour for longer than a hold time. The rule is meant for long, large events: a full-scale step into a large capacitor holds 1.2 A at about 160 V for 120 µs per microfarad (Eq. (57)), about 17 times the DC line at that voltage. It cannot separate mild faults from full-power drive, because averaging hides the short pulses: the specified 2 MHz drive sits on average at 120 mA and 120 V, 0.86 of the DC line there, while a short with an 8 V command sits at 170 mA and 112 V, 1.03 of it. The contour and the hold time need pulsed safe-operating data that onsemi does not publish (Section 7, item 2), and they decide whether full-scale steps into stacks of 0.5–1 µF are allowed.

**A DC output near a rail, and an idle current of 30 mA.** The rule also shows a case that the earlier sections did not treat: a DC output held near either rail. With the output at +100 V, as a stack may be held for hours, the PNP output transistor carries the idle current at $V_{CE}$ = 220 V, and the PNP driver carries its standing current at about the same voltage. In the hold the two output transistors dissipate together what they dissipate at idle, because their collector-emitter voltages always add up to the 240 V between the rails, and the bias, which depends on the sum of their base-emitter voltages, keeps the idle current where the trim set it. At 50 mA the PNP dissipates 11 W, and the MJE15034's DC line, as digitised for Figure 28 (data sheet, Fig. 2, case at 25 °C), allows 35.8 mA at 220 V. The idle current is therefore 1.39 times the line, or 1.62 times with the derating to 0.86 for a 60 °C case (Section 5.13). An idle current of 30 mA brings the point under the line: 0.84 of it at 220 V with the case at 25 °C and 0.97 with the 60 °C derating, and at the clipping level of 113 V, 233 V across the transistor, 0.96 and 1.11 (Figure 49, Table 49). A margin with a warm case at the clipping level would need about 25 mA.

![Figure 49](figures/fig39_dc_hold_soa.png)

*Figure 49. The opposite output transistor's operating point when the output is held at +50 V, +100 V and +113 V, that is with 170 V, 220 V and 233 V across it, for idle currents of 50 mA and 30 mA, against the MJE15034's DC line (data sheet, Fig. 2, case at 25 °C, as digitised for Figure 28) and that line derated by 0.86 for a 60 °C case (`scripts/idle_current_numbers.py`).*

The lower idle current costs little elsewhere (Table 49, `scripts/idle_current_numbers.py`, no simulation). The output transistors' $f_T$ at the operating point, computed from onsemi's model cards as $g_m/[2\pi(C_\pi + C_\mu)]$ in the way that gives Section 3.5's 59.3 MHz and 61.6 MHz at 50 mA, falls to 43.6 MHz and 47.5 MHz at 30 mA, because the emitter junction's depletion capacitance, some 3 nF, dominates $C_\pi$ at these currents. By Eqs. (35) and (36), the reflected capacitance rises from 56.0 pF to 74.3 pF, and the output stage's lag at the crossover grows by 1.4° with 300 pF, 2.3° with 1 nF and 3.0° with 10 nF; without load it does not change. The pair's output resistance at idle, $(V_T/I_q + R_O)/2$, rises from 0.76 Ω to 0.93 Ω, closer to the $R_O + V_T/I$ = 1.07 Ω of one conducting half at 0.38 A, so the output resistance varies less through the crossover; the two become equal at $I_q = V_T/R_O$ = 26 mA. The distortion at 2 MHz, which rests on the cancellation of Section 5.10, must be simulated again. The bias becomes more sensitive to the trim, 13.8 % of the idle current per 1 % of $R_{B1}$ by Eqs. (8) and (9) instead of 10.1 %, with $R_{B1}$ near 2624 Ω in design A; the thermal loop gain of Eq. (10) falls from 0.47 to 0.39; and the 144 mV of self-heating that Section 3.1 expects after sustained full power raises the crossover current from 30 mA to about 77 mA, against 50 mA to about 103 mA. Each output transistor dissipates 3.6 W at idle instead of 6.0 W, which also lowers the supervisor's reading at full power.

*Table 49. The output pair's idle current of 50 mA against 30 mA (`scripts/idle_current_numbers.py`: onsemi's model cards, Eqs. (8)–(10) and (34)–(36), and the MJE15034's DC line as digitised for Figure 28; no simulation). The lag is the change at the crossover with respect to 50 mA.*

| Quantity | 50 mA | 30 mA |
|---|---|---|
| $f_T$ of MJE15034 and MJE15035 at the operating point | 59.3 MHz and 61.6 MHz | 43.6 MHz and 47.5 MHz |
| Reflected capacitance, $1/(2\pi f_{T,\mathrm{out}} R_S)$ | 56.0 pF | 74.3 pF |
| Output stage's lag at the crossover, with 300 pF, 1 nF and 10 nF | — | +1.4°, +2.3° and +3.0° |
| Output resistance at idle (one half at 0.38 A: 1.07 Ω) | 0.76 Ω | 0.93 Ω |
| Idle current per 1 % of $R_{B1}$ | 10.1 % | 13.8 % |
| $R_{B1}$ in design A | 2742 Ω | about 2624 Ω |
| Thermal loop gain, Eq. (10) | 0.47 | 0.39 |
| Crossover current after sustained full power | about 103 mA | about 77 mA |
| Dissipation per output transistor at idle | 6.0 W | 3.6 W |
| Output held at +50 V: current over the DC line, case at 25 °C and 60 °C | 0.78 and 0.90 | 0.47 and 0.54 |
| Output held at +100 V | 1.39 and 1.62 | 0.84 and 0.97 |
| Output held at +113 V | 1.60 and 1.86 | 0.96 and 1.11 |

The drivers do not benefit. Their standing current of 24.5 mA (Eq. (9)) is set by the charge that the link must carry at 2 MHz (Eq. (13)), not by the idle current, and in the hold at +100 V the PNP driver dissipates 220 V × 24.5 mA = 5.4 W, which puts its junction 96 K above its case at the 17.9 K/W of Section 3.1: 146 °C with a 50 °C case and 156 °C with a 60 °C case. Besides the lower idle current, a sustained hold near a rail therefore needs a heat sink that keeps the drivers' cases below about 50 °C, a standing current that falls while the 2 MHz drive is not needed, or, for unipolar stacks, a negative rail closer to ground, which keeps every transistor's voltage near 120 V. The MOSFET pair would remove the output pair's second breakdown but not the drivers' heat (Section 7).

**Temperature protection.** A temperature protection belongs beside the dissipation estimate. A thermistor on the heat sink between the output transistors gives the firmware the case temperature of Eq. (125), so that the threshold can fall as the heat sink warms, and lets it switch the stage off at a heat-sink temperature set in the firmware. A thermostat on the same heat sink, in series with the enable line, does the same in hardware and does not depend on the firmware. Together they catch what the dissipation estimate does not treat as a fault: a failed fan or blocked airflow, a hot room, sustained operation inside the specification that still warms the heat sink, and firmware that has stopped. A thermistor on each output transistor's tab would follow the case more closely, but the junction's rise above the case, the dissipation times $R_{\theta JC}$, still has to come from the estimate. The thermostat's temperature follows from the heat sink's design, a little above the case temperature that full power produces; Section 5.13 assumes 60 °C.

**The signals and their scaling.** Table 50 lists the signals. Each output transistor's collector is fed through a shunt of about 0.5 Ω, with the transistor's local decoupling between the shunt and the collector, so that the decoupling supplies the 2 MHz pulses and the shunt carries the average current. The shunt develops 60 mV at the 0.12 A of full power and 0.6 V at 1.2 A, where it dissipates 0.72 W; the drivers keep their own feeds. A difference amplifier rated for at least 150 V of common-mode voltage refers each shunt voltage to ground. The output voltage comes from a divider at outi; in design A the servo's divider by 40 (Table D) can serve if it is buffered. The current and voltage paths get the same anti-alias filter, a second-order low-pass at about 20 kHz, which attenuates 2 MHz by $(2\ \mathrm{MHz}/20\ \mathrm{kHz})^2 = 10^4$ and sets the averaging window. Sampled at 50–100 kS/s per channel with 12 bits, the eight channels need no simultaneous sampling. The offset of each current path, including its common-mode error, is measured with the stage switched off at each start and subtracted.

*Table 50. The signals the supervisor samples (Figure 47).*

| Signal | Where it is taken | Range at the sense point | Averaging | Sampling | Used for |
|---|---|---|---|---|---|
| NPN collector current | 0.5 Ω shunt in its collector feed, decoupling on the collector side; difference amplifier for at least 150 V of common mode | 60 mV at 0.12 A, 0.6 V at 1.2 A | the shunt with the decoupling, then the anti-alias filter | 50–100 kS/s | Eq. (120); the rule for second breakdown |
| PNP collector current | the same at the negative rail | the same | the same | 50–100 kS/s | the same |
| Output voltage $v_o$ | divider at outi (in design A, the servo's divider by 40, buffered) | ±113 V, divided to the converter's range | the same anti-alias filter as the currents | 50–100 kS/s | $V_{CE}$ of both transistors |
| Four rails | dividers | ±120 V and ±12 V | low-pass | about 1 kS/s | $V_R$ in Eq. (120); the window that holds the enable |
| Heat-sink temperature | thermistor between the output transistors | — | — | about 10 S/s | the temperature trip; $T_C$ in Eq. (125) |

**Switching the stage off.** The firmware acts through one enable line. A watchdog holds the line only while the firmware keeps toggling it, so that a stalled controller switches the stage off, and the heat-sink thermostat breaks it in series. The line drives two small transistors across the 6 V zeners that bias the VAS cascodes Q11 and Q12 at ±114 V (Section 3.2). Pulling each cascode's base to its rail cuts the current into bp and bn, and both halves of the output stage lose their base current within microseconds, whatever the signal. The zeners sit at fixed potentials on the rails, so the logic reaches them through 300 V level-shift transistors at DC, away from the output's 2200 V/µs, and the noise-critical tail references of Eq. (27) stay untouched. Switching off the input pairs' tails, in the ±12 V domain, would be simpler, but the tail references' 100 µF filters slow the turn-off unless the switch sits behind a base resistor. Three points need care. With the drive off, bp and bn float, and the cascodes' leakage when hot, multiplied by the drivers' and output transistors' current gains, could keep a few milliamperes flowing; a resistor of about 100 kΩ from bp and from bn to outi gives that leakage another path. While the loop is open the servo winds up, but its correction is limited to ±0.39 V at the output (Table D). And with the stage off, the load discharges through $R_F + R_G$ in parallel with the servo's divider, 3.6 kΩ, which for the 650 nF stack is a time constant of 2.4 ms towards 0 V. After a trip the firmware either retries after a pause, so that a permanent short costs 75 W for about 0.3 ms per attempt, or latches until a manual reset, another firmware setting; it also keeps the stage off until all four rails have been in their window for a set time.

**The designs considered.** Four other ways to obtain the dissipation were considered, each drawn as a flow diagram like the recommended one of Figure 47.

- *The load's reactive power from its rectified voltage and current* (Figure 50) is rejected, because it is zero in a short.
- *The output voltage and the voltage across $R_S$, sampled together at random instants* (Figure 51), estimates $\langle v_o\, i\rangle$ without the covariance error of Eq. (121) and without resolving the drive. It is exact, but limited by its front ends.
- *A wideband analog multiplier ahead of an average and a slow converter* (Figure 52) needs the same front ends and forms the product in analog. It works, but it is the analog circuit that the digital supervisor replaces.
- *A fast converter that resolves the drive*, sampling well above its harmonics and forming the product sample by sample (Figure 53), is unnecessary: the protection needs nothing faster than about 10 µs, and such a converter adds fast front ends, programmable logic and power for no gain.

The design with random instants shows why even the exact product needs no fast converter. If each pair is taken at an instant drawn uniformly within its sampling slot of length $T_s$, its expected product is the average of the instantaneous dissipation $p$ over that slot, and the mean of the $N$ products within the averaging time scatters by

$$
\mathrm{E}[p(t_n)] = \frac{1}{T_s}\int_{\mathrm{slot}\ n} p\, \mathrm{d}t , \qquad \sigma_{\hat P} \approx \frac{\sigma_p}{\sqrt{N}} , \quad N \approx 2 f_s \tau ,
\tag{127}
$$

where $\sigma_p$ = 17.8 W is the spread of the NPN's instantaneous dissipation at full power and $f_s$ the sampling rate. By Eq. (127), 0.5 MS/s with $\tau$ = 1 ms gives $N$ = 1000 and a scatter of 0.56 W, and 0.1 MS/s with $\tau$ = 0.3 ms gives 2.3 W. The converter is slow, but the front ends are not. They must pass both voltages with delays matched within about 8.5 ns, for an error of 1 W at full power, and reject the ±100 V common mode across $R_S$; and the split of the current between the transistors must come from a model of the class-AB stage.

:::: pair
::: half
![Figure 50](figures/fig35_alt_reactive_power.png)

*Figure 50. Rejected: the load's reactive power from its rectified voltage and current (`scripts/flow_supervisor.py`). The load voltage, dashed in red, is zero in a short behind $R_S$, where the conducting transistor dissipates up to 75 W.*

:::

::: half
![Figure 51](figures/fig36_alt_random_instants.png)

*Figure 51. Limited: the output voltage and the load current sampled together at random instants by a slow converter, with the mean of the products as the estimate (Eq. (127)). The wideband, delay-matched front ends, dashed in red, limit the design, and the split of the current between the transistors needs a model of the class-AB stage.*

:::
::::

:::: pair
::: half
![Figure 52](figures/fig37_alt_multiplier.png)

*Figure 52. Limited: a wideband analog multiplier ahead of an average and a slow converter. It needs the same front ends as Figure 51 and forms the product in analog.*

:::

::: half
![Figure 53](figures/fig38_alt_nyquist.png)

*Figure 53. Unnecessary: a fast converter that resolves the drive waveform and forms the product in programmable logic, dashed in red. The protection needs nothing faster than about 10 µs.*

:::
::::

**Passive protection around the stage.** A few parts protect what the supervisor cannot. Fast diodes from outi to each rail, rated for at least 400 V because they see up to 233 V in reverse, clamp outi to the rails when charge comes in from outside, from a charged stack plugged in or an electrostatic discharge, with $R_S$ limiting the current; at outi their few picofarads load a low impedance and cost nothing. Diodes from each high-voltage rail to ground, reverse-biased in operation, stop the output stage from pulling a dead rail to the wrong polarity during start-up or a fault. A fuse of about 1 A in each high-voltage rail clears the one fault that no shutdown can: an output transistor that fails short and pins outi to a rail. A unipolar stack such as the PC4QM, which reverse bias may damage (data sheet, p. 2), gets a fast diode across it that clamps a reverse voltage at about −1 V; any negative drive then becomes a short behind $R_S$, which the supervisor clears, and a resistor of 1–10 MΩ across the stack discharges it when it is unplugged. The input termination RTERM should be rated 1 W rather than the 0.25 W of Table B: a generator set to +5 V into 50 Ω puts 0.5 W into it.

---

## 6. The output devices, and alternatives to a linear stage

The output pair sets three of the amplifier's limits: the current it can push into the load, the stress that Section 5.5 leaves open, and, through the capacitance the drivers see, the output stage's pole of Section 3.5 (Eqs. (35)–(36)). This section explains how the MJE15034/MJE15035 were chosen from a survey of bipolar and MOSFET pairs (Section 6.1), simulates designs A and C2 with the closest MOSFET pair that has models (Section 6.2), asks whether GaN or SiC transistors would help inside a linear amplifier (Section 6.3), and looks at switched-mode and hybrid amplifiers for loads far larger than 300 pF (Section 6.4).

### 6.1 How the output pair was chosen, and why bipolar

Thousands of transistor types exist, but this circuit's requirements leave very few. This section states the requirements, applies them to a wide survey of bipolar and MOSFET pairs, and explains why the design uses the MJE15034/MJE15035 and when a MOSFET pair would be the better choice. The full screening tables, with the data-sheet page for each number, are in `refs/datasheets/output_device_survey/` (`bjt_survey.md`, `fet_survey.md`), next to the data sheets.

**The requirements.** Each one follows from the circuit.

1. *Voltage.* A device sees up to 227 V (Section 3.1), so its rating must be at least 300 V, preferably 350–400 V.
2. *Current.* The load draws 0.38 A peak into 300 pF (Eq. (2)) and 1.26 A into 1 nF, and the limiter allows 0.9–1.2 A (Section 5.4). The rating must therefore be at least 2 A.
3. *Heat.* Each device dissipates about 14 W at full power into 300 pF (Table 5), which needs a TO-220 or larger part on a heat sink.
4. *Symmetry.* The class-AB follower needs a complementary pair.
5. *Speed and loading.* Inside the loop, the capacitance that the drivers see sets $f_{os}$ (Eq. (36)). For a bipolar pair it is the collector-base capacitance plus the reflected $R_S$ term (Eq. (35)). Each extra 10 pF lowers $f_{os}$ by about 14 % (for a rise from 62.5 to 72.5 pF without load). A bipolar part must also keep $f_T$ at 30 MHz or more from 0.05 to 0.5 A.
6. *Safe operating area.* The part must withstand Section 5.5's stress point, 0.30 A at 164 V for about 100 ns every 0.5 µs.
7. *Supply.* The part must be in production and have a manufacturer's SPICE model.

**How the search is done.** The search first screens on the hard limits (items 1–4), which are quick to check and remove almost every part. It then ranks the survivors on what moves the performance (items 5–6), using the design's own equations, and checks availability and models (item 7). Finally, the models of the short list are checked against their data sheets before the choice is made, as Table 4 does for $f_T$ and $C_{ob}$. The candidates came from the relevant manufacturers' product families, from published high-voltage amplifiers and from web searches, not from a distributor's parametric search, so the result is a wide survey, not a proof that nothing else exists.

**Bipolar pairs.** Table 51 lists the pairs that came closest. Of the 26 pairs screened, the voltage rating removed 12: the whole class of complementary audio pairs, which stop at 230–260 V. Among them are the 2SC5200/2SA1943, MJL0281A/MJL0302A, 2SC3264/2SA1295 and MJE15032/MJE15033. A missing complementary partner removed 3, because the TIP50, MJE5731 and 2SC4953 exist in one polarity only. The current rating removed the rest, namely the 300–400 V small-signal, video and driver types such as the KSC3503/KSA1381, FZT658/FZT758 and PBHV8540Z/PBHV9540Z, which carry only 0.1–1 A. Only the MJE15034/MJE15035 pass every hard limit. The search narrows so fast because high-voltage PNP power transistors are rare: most high-voltage power bipolars are NPN switching types.

The MJE15034 is guaranteed a transition frequency of at least 30 MHz at 0.5 A and 10 V (onsemi data sheet, p. 2). Its typical $f_T$ is 40–80 MHz from 0.05 to 0.5 A at 10 V and falls steeply above about 0.7–0.9 A for the NPN and 1.3–1.5 A for the PNP (Figs. 14–15, p. 4), which matters for the 1.26 A peaks into 1 nF. The data sheet does not specify the collector-base capacitance. The SPICE cards give 40 and 59 pF at 30 V, and the data sheet of the 150 V sibling MJE15028–MJE15031 shows about 47 and 85 pF (its Fig. 5, p. 3). Both parts are listed as active, with 28–41 weeks of lead time (distributors, 6 November 2026). Their weakness is the SOA (Section 5.5).

*Table 51. The bipolar pairs that came closest. The full table is in `bjt_survey.md`.*

| Pair | V_CEO | I_C | $f_T$ | $C_{ob}$ | DC SOA at 100 V / about 160 V | Status | Fails |
|---|---|---|---|---|---|---|---|
| MJE15034/MJE15035 (onsemi) | 350 V | 4 A | ≥ 30 MHz at 0.5 A, 40–80 MHz typical | not specified (40/59 pF from the cards) | 0.22 A / 0.07 A | active | — |
| MJL0281A/MJL0302A (onsemi) | 260 V | 15 A | ≥ 30 MHz at 1 A | ≤ 400 pF at 10 V | 0.5 A / 0.14 A | obsolete | voltage |
| TTC5200/TTA1943 (Toshiba) | 230 V | 15 A | 30 MHz typical | 145/240 pF at 10 V | 0.4 A / — | not for new designs | voltage |
| 2SC4793/2SA1837 (Toshiba) | 230 V | 1 A | 100/70 MHz | 20/30 pF at 10 V | 0.09 A / — | not found | voltage, current |
| FZT658/FZT758 (Diodes) | 400 V | 0.5 A | ≥ 50 MHz | 10/20 pF at 20 V | 7 mA / — | active | current, power |
| KSC3503/KSA1381 (onsemi) | 300 V | 0.1 A | 150 MHz | 2.6/3.1 pF at 30 V | 10 mA / — | discontinued | current |

**MOSFET pairs.** Of the 33 parts screened, the voltage rating removed 11. They include every lateral MOSFET made for audio output stages, because the Exicon, Semelab and Hitachi parts stop at 160–200 V. The current rating removed 8, namely the small vertical DMOS parts and the IRFR310/IRFR9310 at 1.7–1.8 A. Three were removed because their data sheets show only pulsed SOA curves and no DC (linear-mode) curve: the IRF830, the STD3PK50Z and the IRF740, whose Vishay data sheet follows the IRF830's format. Capacitance removed the IXYS linear parts, whose input capacitance is 2800–4100 pF. The best survivor is the planar 500 V pair FQP3N50C/FQP3P50 (Table 52). If a guaranteed linear-mode SOA comes first, the IXYS pair IXTP15N50L2/IXTP10P50P is the choice. It allows 1.7–1.9 A at 160 V, and the N-channel part's forward-bias SOA is guaranteed at 75 °C. No P-channel SiC or GaN power device was found on sale.

*Table 52. The MOSFETs that came closest, with capacitances at $V_{DS}$ = 25 V. The full table is in `fet_survey.md`.*

| Part | $V_{DSS}$ / $I_D$ | $C_{iss}$ / $C_{oss}$ / $C_{rss}$ | $g_{fs}$ | $V_{GS}$ at 0.4 A | ZTC current | DC SOA at 100 V / 160–200 V | Status |
|---|---|---|---|---|---|---|---|
| FQP3N50C (N, onsemi) | 500 V / 3 A | 280 / 50 / 8.5 pF | 1.5 S at 1.5 A | 4.65 V | 3.9 A | 0.55 A / 0.34–0.27 A | obsolete (onsemi, 6 November 2026) |
| FQP3P50 (P, onsemi) | 500 V / 2.7 A | 510 / 70 / 9.5 pF | 2.35 S at 1.35 A | 5.0 V | 3.5–4 A | 0.86 A / 0.54–0.43 A | active at onsemi; long lead times at distributors |
| IXTP15N50L2 (N, IXYS) | 500 V / 15 A | 4080 / 265 / 68 pF | 0.8 S at 0.4 A | 4.9 V | > 18 A | 3.0 A / 1.9–1.5 A | not verified |
| IXTP10P50P (P, IXYS) | 500 V / 10 A | 2840 / 275 / 42 pF | 2 S at 0.4 A | 4.6 V | 14 A | 3.0 A / 1.7–1.2 A | listed |
| MTP2P50E (P, onsemi) | 500 V / 2 A | 845 / 100 / 26 pF | ≥ 0.5 S at 1 A | 4.5 V | 1.2 A | 0.8 A / 0.5–0.4 A | obsolete |

**Why bipolar, and when not.** Point by point, the best MOSFET pair compares with the MJE15034/MJE15035 as follows:

- *Transconductance.* At 0.4 A a bipolar transistor has $g_m = I_C/V_T$ = 15 S, whereas the FQP pair has 0.8–2.4 S. A MOSFET follower's gain therefore varies more with current, and its gate-source voltage changes by more than a volt between idle and full current, where a base-emitter voltage changes by tens of millivolts. As a result, its open-loop distortion is larger.
- *Drive headroom.* At 0.4 A a MOSFET needs 4.6–5.0 V of gate-source voltage, against 0.7 V of base-emitter voltage. With the cascode bases at ±114 V the node reaches about ±112 V, so the output could still reach about ±106 V with MOSFETs, against about ±110 V with bipolars. The bias spreader must hold about 9 V instead of 2.7 V, and the spread of the thresholds widens its trim range. The simulations of Section 6.2 put the clipping levels at ±109.4–109.9 V with MOSFETs and ±113.2–113.3 V with bipolars (100 kHz into 300 pF).
- *Temperature.* At 0.4 A both kinds run below their zero-temperature-coefficient point (3.5–4 A for the FQP pair), where the current rises with temperature. Both therefore need their idle current tracked by a sensor on the heat sink.
- *Safe operating area.* On paper the MOSFET is far better: the FQP3P50's DC line allows about 0.5 A at 164 V, against the MJE15034's 0.07 A. For these planar parts, however, that line is a constant-power line for a 25 °C case, and running far below the ZTC point at high voltage is exactly where MOSFETs can run away by hot-spotting (Nexperia AN50006, Rev. 2.0, 2022, pp. 7–9). Only the IXYS linear parts publish a linear-mode guarantee.
- *Load on the drivers.* This is the MOSFET's real advantage in this loop. A bipolar output transistor presents its collector-base capacitance (29–34 pF at idle) and reflects the load behind $R_S$ as up to 56 pF (Eq. (35)). A MOSFET follower presents its gate-drain capacitance (8.5–9.5 pF at 25 V, less at higher voltage) plus a gate-source capacitance reduced by the follower's own feedback, $C_{gs}/(1 + g_{fs} Z_s)$, where $Z_s$ is the impedance at the source. For the FQP pair, a square-law $g_{fs}$ scaled from the data sheet (0.27 and 0.45 S at 50 mA) and $C_{gs} = C_{iss} - C_{rss}$ = 772 pF give about 18 pF without load and about 40 pF with 10 nF ($Z_s \approx R_S$), against 62.5 and 115.7 pF for the bipolar pair. By Eq. (36) the output stage's pole would rise from 17.8–32.9 MHz to roughly 53–112 MHz, and its lag at 7 MHz would fall from 13–22° to 4–8°. These are estimates from data-sheet capacitances at 25 V, and Section 6.2 checks them by simulating the stage.
- *Availability.* High-voltage P-channel MOSFETs are as scarce as high-voltage PNPs. Of the 500 V P-channel parts found, the MTP2P50E is obsolete, the STD3PK50Z is listed as obsolete, and the FQP3P50 has long lead times. At onsemi the FQP3P50 is listed as active, but the FQP3N50C, the N-channel half of the pair, is listed as obsolete (product pages, read on 6 November 2026). Its TO-220 alternatives, the FDP5N50NZ and FQP5N50C, are obsolete or no longer listed, and the 500 V planar N-channel parts that onsemi still produces come in DPAK, such as the FDD5N50NZ.

The bipolar pair is thus the conventional choice. It is the one 350 V complementary pair, it has ten times the transconductance, it needs little drive headroom, and its models were checked against their data sheets (Table 4). The survey shows that a planar 500 V MOSFET pair is a credible alternative. It would relieve the drivers' load enough to buy roughly 10° of phase margin, which could instead be spent on a higher crossover and more loop gain at 2 MHz. On the other hand, it replaces the second-breakdown question of Section 5.5 with an electrothermal limit that its data sheets do not cover. Section 6.2 simulates it, with the FDD5N50NZ's die or the FQP5N50C in place of the FQP3N50C.

### 6.2 Designs A and C2 with a MOSFET output pair

Section 6.1 found one MOSFET pair worth a closer look and estimated, from data-sheet capacitances, that it would relieve the drivers enough to buy roughly 10° of phase margin. An estimate of that kind leaves out what the data sheets do not state at the operating point: the gate-source capacitance at 50 mA, how far the source followers bootstrap it, and what else the MOSFETs bring into the circuit. This section therefore simulates designs A and C2 with a MOSFET output pair, with the bipolar pair in the same runs as the reference (`scripts/mosfet_output_stage.py`).

**The parts and their models.** The FQP3N50C is listed as obsolete by onsemi, which publishes no SPICE model for it (product page and model library, read on 6 November 2026). The manufacturer does publish a model for the P-channel FQP3P50, which it lists as active, and models for two N-channel parts of the same class. The first is the FDP5N50NZ, a UniFET II part in TO-220. It is listed as obsolete, but onsemi sells what is very likely the same die as the FDD5N50NZ in DPAK, which is active. The two data sheets give the same 500 V rating and the same typical on-resistance, gate charge and reverse-transfer capacitance, 1.38 Ω, 9 nC and 4 pF (FDP5N50NZ/FDPF5N50NZ data sheet, Rev. C1, p. 1; FDD5N50NZ data sheet, Rev. C1, pp. 1–2). The second is the FQP5N50C, a TO-220 QFET like the FQP3P50, which onsemi no longer lists. Its input capacitance (480 pF at 25 V) is close to the FQP3P50's 510 pF. Both N-channel models are simulated: the FDP5N50NZ model stands for a part that can be bought, and the FQP5N50C model for the FQP3P50's own family. Section 4 explains how ngspice reads these PSpice models.

Table 53 compares the three models with their data sheets, as Table 4 does for the bipolar ones (`scripts/fet_model_check.py`). The gate-source voltages come from each data sheet's transfer curve at 25 °C (Figure 2, read off the plot), and the capacitances from the tables at 25 V and from each data sheet's Figure 5 at 1 V and 10 V. The models' capacitances are measured in simulation from the gate current at 1 MHz, with one terminal driven at a time.

*Table 53. The MOSFET models against their data sheets at 25 °C, each entry given as model value / data-sheet value. The data sheets are onsemi's FQP3P50 (Rev. 4, 2026), the FDD5N50NZ (Rev. C1, 2013) for the FDP5N50NZ model, and Fairchild's FQP5N50C (Rev. A, 2003). Their tables are on p. 2 and their Figures 2 and 5 on p. 3. The last row gives the models' small-signal parameters at the output stage's idle point.*

| | FQP3P50 (P-channel) | FDP5N50NZ (N) against FDD5N50NZ | FQP5N50C (N) |
|---|---|---|---|
| Threshold at 250 µA | 3.49 V / 3.0–5.0 V | 3.97 V / 3.0–5.0 V | 3.52 V / 2.0–4.0 V |
| $\lvert V_{GS}\rvert$ at 0.15, 0.5 and 2 A | 4.28, 4.68, 5.70 V / 4.61, 4.98, 5.71 V (at 50 V) | 4.75, 4.98, 5.41 V / 4.90, 5.16, 5.63 V (at 20 V) | 4.11, 4.30, 4.63 V / 4.07, 4.34, 4.79 V (at 40 V) |
| $g_{fs}$ at the data sheet's test point | 1.62 S / 2.35 S (50 V, 1.35 A) | 4.68 S / 3.54 S (20 V, 2 A) | 6.66 S / 5.2 S (40 V, 2.5 A) |
| $C_{iss}$ at 25 V | 558 pF / 510 pF | 321 pF / 330 pF | 474 pF / 480 pF |
| $C_{oss}$ at 1, 10 and 25 V | 597, 249, 169 pF / 862, 261, 70 pF | 302, 100, 62 pF / 381, 117, 50 pF | 494, 257, 194 pF / 772, 288, 80 pF |
| $C_{rss}$ at 1, 10 and 25 V | 157, 47, 30 pF / 503, 129, 9.5 pF | 64, 21, 14 pF / 111, 17, 4 pF | 35, 4.2, 3.1 pF / 394, 132, 15 pF |
| Model at 50 mA and 100 V: $\lvert V_{GS}\rvert$, $g_m$, $C_{gs}$, $C_{gd}$ | 4.01 V, 0.329 S, 561 pF, 15.2 pF | 4.40 V, 0.346 S, 294 pF, 8.2 pF | 3.81 V, 0.407 S, 443 pF, 2.3 pF |

The transfer curves agree to within 0.34 V. The FQP3P50 model needs 0.30–0.34 V less gate drive than its data sheet up to 0.5 A and the same drive at 2 A. The FDP5N50NZ model needs 0.15–0.22 V less, and the FQP5N50C model agrees within 0.04 V up to 0.5 A. These offsets are smaller than the parts' threshold spread, which the bias trim must absorb anyway (see below). The models' transconductance at the data sheets' test currents is 0.69–1.32 times the typical value, and their input capacitance agrees within 10 %.

The output and reverse-transfer capacitances do not agree. In all three data sheets, $C_{oss}$ and $C_{rss}$ drop steeply between about 8 V and 15 V (Figure 6 of each), the mark of a planar cell whose drift region between the body wells depletes at a few volts. The models instead describe $C_{oss}$ by the body diode's junction law and $C_{rss}$ by BSIM3's bias-dependent overlap capacitance, and both fall gradually.

Near 10 V the models' $C_{oss}$ agrees within 15 %, but at 25 V the two FQP models give 2.4 times their data sheets' value and the FDP5N50NZ model 1.25 times. At 25 V the FQP3P50 and FDP5N50NZ models give 3.2 and 3.5 times their data sheets' $C_{rss}$, whereas the FQP5N50C model gives a fifth of it there, and a tenth or less at 1–10 V. Its card sets CKAPPA to 0.00014 V instead of the 0.2 V of the other two. This parameter sets how fast BSIM3's overlap capacitance falls as the drain rises above the gate. The data sheets stop at 25–50 V, so the models cannot be checked at the 20–220 V that the output devices see. The results below therefore give the margin's sensitivity to the gate-drain capacitance and the dissipation's dependence on the drain-source capacitance, so that the effect of these errors can be judged.

**The circuit.** Figure 54 shows the output stage with MOSFETs. The N-channel and P-channel source followers take the places of Q15 and Q16, each behind a gate stopper (RG15, RG16), and RD, RB1 and the source resistors RO1 and RO2 change value. The front ends, the drivers, CDD, the current limiters and $R_S$ are those of Figure 2. The source resistors are drawn at 0.82 Ω, the value that Eq. (133) below derives. The runs of Table 54 used Figure 2's 1 Ω, and Table 55 compares the two values.

![Figure 54](figures/schematic_output_stage_mosfet.png)

*Figure 54. The output stage with MOSFET source followers. Q15 is the N-channel FDD5N50NZ, simulated with onsemi's model of the same die in TO-220 (FDP5N50NZ), and Q16 is the P-channel FQP3P50, each behind a 22 Ω gate stopper (RG15, RG16). RD is 430 Ω, RO1 and RO2 are 0.82 Ω (Eq. (133)), and RB1 is a trimmer set for 50 mA of idle current: 12663 Ω in design A and 12678 Ω in design C2. With Figure 2's 1 Ω source resistors, as in Table 54, RB1 is 12688 Ω and 12703 Ω (11843 Ω and 11856 Ω with the FQP5N50C as Q15). The symbols show the MOSFETs' body diodes. Everything else is as in Figure 2, and bp, bn and outi connect to the front ends of Figures 3 and 20. The gate zeners recommended below under "What to fit" are not drawn.*

**The bias spreader and the drivers.** At 50 mA the MOSFETs need 3.8–4.4 V of gate-source voltage instead of about 0.6 V of base-emitter voltage, so the spreader must hold

$$
V_{BB} = V_{BE,13} + V_{GS,15} + 2 I_q R_O + V_{SG,16} + V_{EB,14} .
\tag{128}
$$

With the simulated gate-source voltages of 4.36 V and 3.98 V for the FDP5N50NZ and the FQP3P50 at 50 mA, 0.70 V for each driver junction and 0.10 V across the two source resistors, Eq. (128) gives 9.84 V, against 9.83 V in the simulation. The $V_{BE}$ multiplier of Eq. (7) must therefore multiply by 13.7 instead of 3.7, and $R_{B1}$ = 12.69 kΩ sets 50 mA (11.84 kΩ with the FQP5N50C, whose gate needs 0.6 V less). Eq. (7) with QB's 0.703 V gives 13.69 × 0.703 V = 9.62 V. The difference from 9.83 V is again due to QB's base current in $R_{B1}$, which here is 12.7 kΩ. As in Eq. (11), the drivers' emitter resistor carries

$$
I_{R_D} = \frac{V_{GS,15} + V_{SG,16} + 2 I_q R_O}{R_D} ,
\tag{129}
$$

so the bipolar stage's 68 Ω would carry (4.36 + 3.98 + 0.10) V / 68 Ω = 124 mA with MOSFETs, and each driver would dissipate about 14 W. $R_D$ = 430 Ω gives (4.36 + 3.98 + 0.10) V / 430 Ω = 19.6 mA, as simulated (18.2 mA with the FQP5N50C), which is close to the bipolar stage's 18.9 mA.

CDD stays at 1 µF, but it holds 8.4 V instead of 1.2 V and needs a correspondingly higher voltage rating. The bipolar stage's clamp (Section 3.1) is left out. A $V_{BE}$ multiplier across 8.4 V would need a multiplication of about 12, so its current would grow e-fold only every 0.3 V. Such a clamp is not needed either: the 430 Ω carries 19.6 mA, and in runs of 500 µs at full power the link settles 72–74 mV higher within 25 µs (Section 5.2).

**How finely $R_{B1}$ must be set, and how the bias tracks temperature.** In the MOSFET stage, a change $\Delta V_{BB}$ falls across two gate-source voltages, each of which changes by $\Delta I_q / g_m$, and across the two source resistors, so Eq. (8) becomes

$$
\frac{\Delta I_q}{I_q} \approx \frac{\Delta V_{BB}}{I_q/g_{m,15} + I_q/g_{m,16} + 2 I_q R_O} .
\tag{130}
$$

With the models' $g_m$ at 50 mA (0.346 S and 0.329 S, Table 53), the denominator is 50 mA × (2.89 + 3.04) Ω + 100 mV = 396 mV. A 1 % change of $R_{B1}$ changes $V_{BB}$ by 12.69 × 0.718 V × 0.01 = 91 mV, where 0.718 V is $V_{BB}/(1 + R_{B1}/R_{B2})$, the sum of QB's base-emitter voltage and the drop of its base current across $R_{B1}$. Eq. (130) then gives a 23 % change of idle current, and the simulation gives 24 % (50.0 mA to 62.2 mA), against 11 % in the bipolar stage with its clamp (Section 3.1). The MOSFETs' larger $I_q/g_m$ helps, but the multiplier's ratio of 13.7 outweighs it. The thresholds also spread from 3.0 V to 5.0 V for both parts (data sheets, p. 2), so the $V_{BB}$ for 50 mA can lie anywhere within about ±2 V of 9.8 V, and the trimmer must cover about 10–16 kΩ.

Finally, the thermal tracking changes. Mounted on the heat sink as in Section 3.1, QB lowers $V_{BB}$ by about 13.7 × 2 mV/K = 27 mV per kelvin. The MOSFETs' gate-source voltages fall by about 10 mV/K together (4.2 mV/K for the FQP3P50 and 6.1 mV/K for the FDD5N50NZ at 0.15 A, between the 25 °C and 150 °C curves of the data sheets' Figures 2), and the drivers' junctions by about 4 mV/K. The multiplier would therefore overcompensate about twofold, and the idle current would fall as the heat sink warms. A MOSFET build needs QB only partly coupled to the heat sink, or a multiplier that spans only part of $V_{BB}$.

**The gate stoppers.** A MOSFET follower driven from an emitter follower can oscillate at very high frequency, a known hazard of MOSFET output stages, and a resistor in series with each gate is the usual remedy. Its cost is phase lag, because it forms a pole with the gate capacitance. In the simulation, design A's margin without load and with 10 nF is 68.3° and 65.3° with 10 Ω, 67.8° and 64.4° with 22 Ω, 66.9° and 62.9° with 47 Ω, and 65.1° and 59.6° with 100 Ω, so 22 Ω costs less than 1°.

The simulation also shows a resonance of the followers far above the crossover. The output stage's transfer from bp to outi is within 3° of ideal at the crossover, but it rises to a peak of 5.8 near 0.83 GHz with 22 Ω (6.0 near 0.69 GHz with the FQP5N50C), whereas the bipolar stage's transfer stays below 1.14 up to 1 GHz. In the simulation the stoppers do not damp this resonance: the peak grows from 4.5 at 10 Ω to 7.6 at 100 Ω while its frequency falls from 0.91 GHz to 0.66 GHz. The loop gain there is below −60 dB, so the amplifier's loop is not affected. The frequency and damping of this resonance, however, are set by the models' lead inductances (0.5–1.4 nH per lead), and in a build by those of the layout, which the simulation does not contain. Whether a built MOSFET stage oscillates locally can therefore only be checked on the bench. With the TO-220's data-sheet lead inductances, the resonance would fall to about 0.3 GHz (Section 5.14).

**Gate protection.** A MOSFET's gate oxide fails at once when its gate-source voltage exceeds the rating, ±25 V for the FDD5N50NZ and ±30 V for the FQP3P50 (data sheets, p. 1 of each). In normal operation, and even into a shorted output, the gate-source voltage stays at a few volts, because the current limiter caps the output current and with it the gate-source voltage that the current needs. The ratings can be exceeded by events faster than the loop and the limiter: an arc or an electrostatic discharge at the output connector, a mechanical shock that makes the piezo drive the output itself, or the rails collapsing at power-down while the load is still charged.

The usual protection is a pair of back-to-back zener diodes from each gate to its source. The FDD5N50NZ has a built-in electrostatic-discharge diode, rated for more than 2 kV in the human-body model (data sheet, p. 1). It leaks at most 10 µA at ±25 V (p. 2), so it does not clamp below the rating, and onsemi's model of the same die gives it a 53 V breakdown and no capacitance. The FQP3P50 has no such diode, and its gate leaks at most 100 nA at ±30 V (data sheet, p. 2).

**What gate zeners cost.** A zener from gate to source sits across a voltage that hardly moves, because the source follows the gate. Its capacitance $C_z$ therefore draws $C_z\,\mathrm{d}V_{GS}/\mathrm{d}t$, not $C_z\,\mathrm{d}V_{out}/\mathrm{d}t$. In the full-power 2 MHz run into 300 pF, the N-channel's gate-source voltage is 4.76 V at the rising edge and 3.34 V at the falling edge, half a period apart (`scripts/mosfet_cross_conduction.py`). That is a change of 1.4 V in 250 ns, a mean slope of 5.7 V/µs, or 23 V/µs if all of it happened within an eighth of the period, while the output slews at 1200 V/µs.

A 12 V zener of the BZX84C series has a typical capacitance of about 30 pF at 1–2 V of reverse bias (Diodes Incorporated, DS18001 Rev. 33-2, Fig. 5, p. 3), and less at the gate's 3–5 V. A back-to-back pair puts two such capacitances in series, so 30 pF is an upper bound for the pair. The pair then draws 30 pF × (5.7–23) V/µs = 0.2–0.7 mA, against the 10–20 mA that each gate already draws at the edges in the same run and the drivers' 19.6 mA of standing current. At the node this current appears divided by the drivers' current gain at 2 MHz, about $f_T/f$ = 150 MHz / 2 MHz = 75. That leaves about 10 µA against the node's 17.6 mA of charging current (Section 5.10), so neither the phase margin nor the slew rate changes measurably.

The pair adds 6–9 % to the gate-source capacitance, which is bootstrapped in the same way: about 500 pF in the FQP3P50 and 326 pF in the FDD5N50NZ ($C_{iss}$ less $C_{rss}$, typical values, data sheets, p. 2). It can therefore lower the followers' resonance near 0.8 GHz by at most about 4 %, because the frequency scales as $1/\sqrt{C}$ and $1/\sqrt{1.09}$ = 0.96. By contrast, the same 30 pF from a gate to ground or to a rail would see the whole output swing and draw 30 pF × 1200 V/µs = 36 mA, more than the drivers' standing current, and such a zener could not block 100 V anyway.

**What to fit.** A back-to-back pair of 12 V zeners goes from each gate to its source. The better part is onsemi's MMBZ12VALT1G, which holds the pair in one SOT-23 and has a pulse rating (see "How large the zeners must be" below). Two BZX84C12 work electrically, with 11.4–12.7 V at 5 mA and at most 0.1 µA of leakage at 8 V (data sheet, p. 2), but they have no pulse rating. The pair belongs at the device's pins, on the MOSFET's side of its 22 Ω gate stopper, so that the stopper limits any zener current from the driver and the pair adds no lead inductance to the gate loop. A 12 V breakdown clears the 4.6–5.0 V that each gate needs at 0.4 A (Section 6.1), with room for current limiting, and stays well below both gate ratings. The pair is essential at the FQP3P50. At the FDD5N50NZ it is optional, but it sets a clamp well below that part's 25 V. Figure 54, the netlists and the simulations do not include these zeners, and by the estimates above and below they would change none of this section's results.

**How large the zeners must be.** The zeners never carry the current of a sustained short, because they sit across the gate, not in the output current's path, and conduct only when $|V_{GS}|$ exceeds their breakdown voltage. In a source follower, $V_{GS}$ is whatever the drain current needs. In a short behind $R_S$ that current is at most the limiter's 0.9–1.2 A (Section 5.4), and even with the limiter dead it is at most $V_{rail}/R_S$ = 120 V / 47 Ω = 2.55 A (Section 5.13). The transfer curves (Fig. 2, p. 3 of each data sheet) give the FDD5N50NZ 4.8, 5.4 and 5.7 V at 1 A for 150 °C, 25 °C and −55 °C, and the FQP3P50 4.9, 5.2 and 5.5 V. Both need about 6.0 V at 3 A. A part at the top of the 3.0–5.0 V threshold spread needs up to about 1 V more, or about 7 V. That stays below the 8.5 V working voltage of the MMBZ12VALT1G, at which it leaks at most 200 nA (MMBZ5V6ALT1/D Rev. 22, p. 3), so in a sustained short the zeners dissipate nothing.

The zeners conduct only in the fast events listed under "Gate protection", when the source is dragged away from the gate faster than the driver can move the gate through its 22 Ω stopper. Their current is then bounded by that stopper. For the largest possible step of the source, 240 V from one rail's body-diode clamp to the other's, it is at most (240 V − 12 V) / 22 Ω ≈ 10 A. The current lasts until the drivers' node has followed the source, which takes nanoseconds for an electrostatic discharge, or until the limiter removes the drive in a hard short. Even a full microsecond at 10 A and the 17 V clamping voltage would deposit only 0.17 mJ. These are pulse energies, so the zener is sized by its pulse rating, not by its continuous power.

The BZX84C12 has no pulse or electrostatic-discharge rating at all, only 300 mW of continuous dissipation on an FR-4 board (DS18001, p. 2). The MMBZ12VALT1G has a similar 11.40–12.60 V of breakdown at 1 mA (p. 3) and is rated 40 W for the 10/1000 µs pulse of the data sheet's Fig. 6, during which it clamps at no more than 17 V at 2.35 A (pp. 1 and 3). Its rectangular-pulse rating is about 40 W for 0.3 ms, or 12 mJ, and the allowed power rises as the pulse shortens (Fig. 8, p. 5). It also withstands ±30 kV contact discharge by IEC 61000-4-2 (p. 1). Its two zeners share a common anode (p. 1), so one part forms the back-to-back pair, with pin 1 to the gate, pin 2 to the source and pin 3 left open.

This part costs more capacitance than two BZX84C12. Its data sheet's Fig. 3 (p. 4) plots only the 5.6 V and 15 V types, with 119–138 pF and 37–50 pF across their pins between 0 and 3 V. Interpolating the two at 1 V as a power of the breakdown voltage gives about 57 pF for the 12 V type. By the estimate under "What gate zeners cost", 60 pF draws 0.3–1.4 mA, adds 12–18 % to the bootstrapped gate-source capacitance and lowers the followers' resonance near 0.8 GHz by at most 8 %, all of which is still negligible. A larger zener would only add capacitance. No sustained fault reaches it, and the one fault that could hold it in conduction, a hard short at outi with the limiter dead, would leave the MOSFET with 12 V across its gate and several amperes at up to 120 V. That destroys the MOSFET within about a millisecond, whichever zener is fitted.

**Results.** Table 54 compares the MOSFET versions with the bipolar ones, and Figure 55 shows design A's loop gains.

*Table 54. Designs A and C2 with the bipolar output pair (MJE15034/MJE15035) and with the FQP3P50 paired with the FDP5N50NZ or the FQP5N50C (47 Ω, current limiter with Figure 2's 1 Ω source resistors, 50 mA of output idle current; `scripts/mosfet_output_stage.py`). In the bipolar columns, the rows from the bandwidth to the power repeat Table 13, and the dissipations come from the same runs. Every other row comes from this section's runs, the bipolar pair included. The lags follow the split of Eq. (37) used in Table E, in which the front end includes the node.*

| | A, bipolar | A, FDP5N50NZ | A, FQP5N50C | C2, bipolar | C2, FDP5N50NZ | C2, FQP5N50C |
|---|---|---|---|---|---|---|
| $R_{B1}$ for 50 mA | 2742 Ω | 12.69 kΩ | 11.84 kΩ | 2746 Ω | 12.70 kΩ | 11.86 kΩ |
| Idle current with $R_{B1}$ 1 % higher | 55.3 mA | 62.2 mA | 62.1 mA | 55.4 mA | 62.2 mA | 62.0 mA |
| Crossover, 0 pF to 10 nF | 6.6–7.2 MHz | 6.9–7.6 MHz | 7.2–7.9 MHz | 6.0–6.6 MHz | 6.3–6.9 MHz | 6.6–7.2 MHz |
| Phase margin, 0 pF to 10 nF | 53–61° | 62–68° | 60–67° | 56–63° | 64–69° | 62–69° |
| Gain margin, 0 pF to 10 nF | 15–17 dB | 12–14 dB | 8–11 dB | 15–17 dB | 13–14 dB | 8–11 dB |
| Lag at the crossover: front end / output stage | 27–34° / 0.3–0.8° | 19–23° / 1.1–2.6° | 19–24° / 1.4–3.1° | 26–33° / 0.3–0.8° | 19–23° / 1.0–2.5° | 20–24° / 1.3–2.9° |
| Bandwidth, no load / 300 pF | 13.2 / 11.0 MHz | 13.8 / 9.6 MHz | 25.2 / 11.5 MHz | 12.0 / 10.0 MHz | 12.0 / 8.7 MHz | 20.9 / 10.0 MHz |
| Response at 2 MHz into 300 pF | −0.10 dB | −0.18 dB | −0.19 dB | −0.12 dB | −0.21 dB | −0.22 dB |
| Slew rate, no load / 300 pF | 2250–2270 / 2200–2260 V/µs | 2640–2950 / 1930–2160 V/µs | 3230–3270 / 1760–1920 V/µs | 2740–2750 / 2490–2600 V/µs | 2880–3090 / 2020–2410 V/µs | 3330–3450 / 1890–1990 V/µs |
| Overshoot and 1 % settling into 300 pF | ≤ 0.2 %, 140 ns | none, 147–158 ns | none, 160–161 ns | none, 142–145 ns | none, 150–162 ns | none, 163–164 ns |
| THD at 2 MHz, no load / 300 pF | 0.44 % / 0.48 % | 0.38 % / 0.37 % | 0.38 % / 0.45 % | 0.47 % / 0.53 % | 0.38 % / 0.38 % | 0.39 % / 0.47 % |
| THD at 1 MHz into 300 pF | 0.45 % | 0.49 % | 0.47 % | 0.48 % | 0.53 % | 0.51 % |
| Clipping level, 100 kHz into 300 pF | ±113.2–113.3 V | ±109.4–109.8 V | ±109.7–109.9 V | ±113.2–113.3 V | ±109.4–109.8 V | ±109.7–109.9 V |
| Output noise to 10 MHz | 0.44 mV rms | 0.43 mV rms | 0.43 mV rms | 0.51 mV rms | 0.49 mV rms | 0.50 mV rms |
| Output offset (models, no spread) | 52 mV | 50 mV | 49 mV | −70 mV | −73 mV | −73 mV |
| Power at idle / at 2 MHz into 300 pF | 24.5 W / 46.6 W | 23.3 W / 51.3 W | 23.0 W / 60.3 W | 22.0 W / 44.0 W | 20.8 W / 48.6 W | 20.4 W / 57.6 W |
| Each output device (N / P) at that condition | 14.4 W / 12.8 W | 18.3 W / 17.0 W | 22.8 W / 21.8 W | 14.4 W / 12.8 W | 18.2 W / 17.0 W | 22.7 W / 21.7 W |
| Peak instantaneous dissipation of the N device | 48.4 W | 62.9 W | 63.7 W | 48.1 W | 62.5 W | 63.3 W |

::: side
![Figure 55](figures/fig12_mosfet_loop_gain.png)

*Figure 55. Design A's simulated loop gain (Eq. (37)) with the bipolar output pair and with the FQP3P50 paired with the FDP5N50NZ or the FQP5N50C, without load (solid) and with 10 nF behind the 47 Ω series resistor (dashed). The dots mark the crossovers, and the horizontal line marks a 50° phase margin. The MOSFET loops cross 5–10 % higher, with 6–9° more margin. Above the crossover they flatten into a shoulder at 15–40 MHz, most strongly with the FQP5N50C, and the phase reaches −180° on that shoulder, which sets the gain margins of Table 54.*

:::

**Phase margin: the estimate holds.** With the FDP5N50NZ, design A's margin rises from 53–61° to 62–68° and C2's from 56–63° to 64–69°, which is 7–9° and 6–8° more, depending on the load. The crossover rises by about 5 %. The split of the loop gain into its blocks shows where the degrees come from. At the crossover, the output stage's own transfer lags slightly more than the bipolar stage's, 1.0–2.6° against 0.3–0.8°, while the front end, which includes the node, lags 19–23° beyond its −90° instead of 26–34°. The margin is gained where Section 3.5 put the output stage's pole, in the drivers' load on the node (Eqs. (34)–(36)), which the MOSFETs reduce. The front end's lag falls by 7.7° without load and by 10.2° with 10 nF. Subtracted from Table E's 12.9° and 22.1°, these reductions leave the output stage roughly 5° and 12° of lag at the node, against the 4–8° that Section 6.1 estimated.

The difference with 10 nF comes from the followers' modest bootstrap at 50 mA ($g_m$ = 0.33–0.35 S, Table 53) and from the models' gate-drain capacitance, which exceeds the data sheets' value. Adding 10 pF from each gate to its drain costs 3.5–4.8° of margin with the FDP5N50NZ and 2.9–5.2° with the FQP5N50C. The models' excess $C_{rss}$ therefore makes the FDP5N50NZ pair's margins about 2° too low, and the FQP5N50C model's deficit makes that pair's margins 1–2° too high.

**Gain margin: lower, and too low with the FQP5N50C.** Above the crossover the MOSFET loops flatten into a shoulder at 15–40 MHz before they fall (Figure 55), because the followers' transfer rises above 1 there (to 1.06–1.26 at 20–40 MHz with the FQP5N50C). The phase reaches −180° on that shoulder, so the gain margin falls from 15–17 dB to 12–14 dB with the FDP5N50NZ and to 8–11 dB with the FQP5N50C. Without load, the FQP5N50C versions' closed-loop response stays within 3 dB up to 21–25 MHz instead of 12–14 MHz, which is the visible sign of a loop with little gain margin left. Eight decibels leave little room for layout parasitics, whereas the FDP5N50NZ pair keeps 12–14 dB.

**Slew rate: faster without load, capped by the limiter into 300 pF.** Without load the MOSFET versions slew 2640–3450 V/µs, against 2250–2750 V/µs with bipolars, because the drivers present less of the output pair's load to the node while it slews. Into 300 pF they slew only 1760–2410 V/µs, against 2200–2600 V/µs. The current limiter causes this through the MOSFETs' drain-source capacitance, which is discussed below. The conducting device's source resistor carries the load current plus the current that charges the other device's drain-source capacitance. On a ±100 V edge into 300 pF at 2200 V/µs, that is 0.66 A for the load plus up to 0.34 A for the other device, whose model capacitance falls from 153 pF to 56 pF across the edge, and the sum lies beyond the limiter's onset of 0.7–0.8 A (Eq. (17)). Without the limiter, design A with the FDP5N50NZ slews 2290 V/µs up and 2260 V/µs down into 300 pF, as fast as the bipolar version (2220 V/µs and 2280 V/µs). Lowering $R_O$ to 0.82 Ω removes the cap (see below and Table 55).

**Distortion: about the same.** At 2 MHz into 300 pF the MOSFET versions distort 0.37–0.47 %, against 0.48–0.53 % with bipolars. At 1 MHz they distort 0.47–0.53 %, against 0.45–0.48 %. Without load the MOSFET pair adds second harmonic, at −55.4 to −56.2 dBc against −63.5 and −66.4 dBc with bipolars, because its N-channel and P-channel halves differ (Table 53). Into 300 pF the order reverses: the bipolar versions show −51.4 to −52.2 dBc of second harmonic and the MOSFET versions −54.1 to −56.4 dBc. The MOSFET versions' third harmonic at 2 MHz is 3.1–4.0 dB lower without load and 0.4–2.3 dB lower into 300 pF (`scripts/harmonic_phases.py`). These differences lie within the bias sensitivity of the cancellation discussed in Section 5.10 (0.49–0.58 % for ±40 mV on C2's cascode bases), so a build could not count on either sign.

**Power: the MOSFETs' own capacitance.** At idle the MOSFET versions draw 20.4–23.3 W, 1.2 W less than the bipolar versions, whose clamp passes 5 mA from rail to rail through the drivers. At 2 MHz into 300 pF, design A draws 51.3 W with the FDP5N50NZ and 60.3 W with the FQP5N50C instead of 46.6 W. Its output devices dissipate 18.3 W and 17.0 W in the first case and 22.8 W and 21.8 W in the second, instead of 14.4 W and 12.8 W.

A probe of the output devices' channel currents (`scripts/mosfet_cross_conduction.py`) shows that the extra power does not come from cross-conduction. At the instants of largest load current, the channel of the device that should be off carries at most 1 mA, while 81 mA (132 mA with the FQP5N50C) flows through its source resistor into its drain-source capacitance. That capacitance is the junction of its body diode, which sits between the output and a rail. On a rising edge the N-channel's channel therefore carries 474 mA for a 362 mA load. In each half cycle the conducting device charges the other's drain-source capacitance across the swing, from $V_S - V_p$ to $V_S + V_p$ of drain-source voltage. With the models' junction law $C_{ds}(V) = C_{J0}/(1 + V/V_J)^M$, the charge $Q_{ds} = \int C_{ds}\,\mathrm{d}V$ over that range is

$$
Q_{ds} = \frac{C_{J0} V_J}{1 - M}\left[\left(1 + \frac{V_S + V_p}{V_J}\right)^{1 - M} - \left(1 + \frac{V_S - V_p}{V_J}\right)^{1 - M}\right] ,
\tag{131}
$$

and it passes from one rail to the other once per cycle, which costs

$$
\Delta P = 2 V_S Q_{ds} f .
\tag{132}
$$

For the FQP3P50 ($C_{J0}$ = 652 pF, $M$ = 0.42, $V_J$ = 0.65 V in its model), Eq. (131) gives 16.0 nC between 20 V and 220 V, an average of 80 pF, and Eq. (132) gives 2 × 120 V × 16.0 nC × 2 MHz = 7.7 W. The FDP5N50NZ (452 pF, 0.56, 0.47 V) gives 4.7 nC and 2.3 W, and the FQP5N50C (620 pF, 0.32, 0.64 V) gives 24.8 nC and 11.9 W (`scripts/mosfet_numbers.py`).

The bipolar pair has no such capacitance, but its collector-base capacitance, which the drivers charge across the same swing, is larger than the MOSFETs' gate-drain capacitance. From idle to full power, each driver's dissipation therefore rises by only 0.1–0.3 W with the MOSFETs, to 2.3–2.5 W, against 1.4–1.5 W with the bipolar pair, to 4.3–4.4 W. The net effect is 4.7 W more with the FDP5N50NZ and 13.7 W more with the FQP5N50C. Both FQP models give 2.4 times their data sheets' output capacitance at 25 V (Table 53), so with those parts the real penalty would be roughly half as large, whereas the FDP5N50NZ model is within 25 % of its data sheet.

With the FDD5N50NZ's junction-to-case resistance of 2.0 K/W (maximum, data sheet p. 1), 18.3 W raise its junction 37 K above its case. In a DPAK the case is the tab, which must pass the 18 W through solder into the board, and that needs an insulated-metal board or a copper area tied to the heat sink. The FQP3P50 (1.47 K/W, data sheet p. 2) runs 25 K above its case at 17.0 W. The peak instantaneous dissipation at the stress point of Section 5.5 rises from 48 W to 63 W, because the conducting device carries the other's capacitive current while it sees most of the rail voltage.

**The other figures.** The output clips at ±109.4–109.9 V instead of ±113.2–113.3 V (100 kHz into 300 pF). The 3.6 V difference is that between a gate-source and a base-emitter voltage at the peaks, and ±100 V remains available. The bandwidth into 300 pF falls from 11.0 MHz to 9.6 MHz in design A with the FDP5N50NZ. The reason is that the bipolar version's response at outi peaks by 0.7 dB near 8 MHz, which partly offsets the 47 Ω and 300 pF filter of Eq. (5), and the MOSFET version's higher margin removes that peak. Noise and offset do not change.

**Source resistors of 0.82 Ω.** The limiter starts to act when the drop across a source resistor reaches the base-emitter voltage of its limiter transistor (Eq. (17)). On a rising edge into the load, the upper resistor carries the load current and the current that charges the lower device's drain-source capacitance, so an edge of slew rate $SR$ stays clear of the limiter only if

$$
R_O \le \frac{V_{BE,\mathrm{QL}}}{(C_L + \bar{C}_{ds})\,SR} ,
\tag{133}
$$

where $\bar{C}_{ds}$ is the other device's drain-source capacitance averaged over the edge. With $V_{BE,\mathrm{QL}}$ = 0.7–0.8 V (the limiter's onset with 1 Ω, Section 3.1), $C_L$ = 300 pF, the FQP3P50 model's average of 80 pF (Eq. (131)) and $SR$ = 2200 V/µs, the edge needs (300 + 80) pF × 2200 V/µs = 0.84 A, and Eq. (133) gives $R_O$ ≤ 0.84–0.96 Ω, depending on the limiter transistor's base-emitter voltage. The largest standard value that satisfies the lower bound is 0.82 Ω, in both the E12 and the E24 series. The E24 value 0.91 Ω would satisfy only the upper bound. The bipolar stage has no drain-source capacitance: its edge needs 300 pF × 2200 V/µs = 0.66 A, and Eq. (133) allows 1.06–1.21 Ω, which is why 1 Ω suffices there. A value lower than needed is not free, because $R_O$ also sets the fault current (Eq. (17)) and steadies the idle current (Eqs. (8) and (130)).

Table 55 and Figure 56 show the result for the FDP5N50NZ pair. With 0.82 Ω and RB1 re-trimmed for 50 mA (12663 Ω in design A, 12678 Ω in C2), design A slews 2210–2250 V/µs into 300 pF instead of 1930–2160 V/µs, as fast as the bipolar version, and C2 slews 2380–2640 V/µs instead of 2020–2410 V/µs. On the rising edge the limiter then takes at most 1.7 mA from the node instead of 6.9 mA (the bipolar stage's limiter takes 1.0 mA), while the source resistor carries up to 814 mA. Margins, bandwidth and distortion do not change, and the full-power dissipation rises by at most 0.2 W per device. Figure 54 and the two MOSFET netlists therefore use 0.82 Ω.

The price is paid in overload. Driven to full scale at 2 MHz into 1 nF, design A limits at 0.87 A of load current instead of 0.76 A and delivers 76.5 V of amplitude instead of 67.0 V. Its output devices, however, dissipate 32.2 W and 30.2 W instead of 29.8 W and 28.2 W, and the largest instantaneous dissipation rises from 105 W to 117 W. Into 10 nF the load current rises from 1.08 A to 1.17 A, and a ±100 V step into 10 nF slews at 109–128 V/µs instead of 90–111 V/µs. The fault current thus rises by 8–21 %, depending on the test. For comparison, the bipolar stage limits at 0.89 A into 1 nF and delivers 66.7 V (Section 5.4). With MOSFETs at 1 Ω the load sees less of the limited current, because part of the source resistor's current charges the other device's capacitance. The idle current also becomes slightly more sensitive to RB1, 26 % per 1 % instead of 24 %, because the source resistors' share of the denominator of Eq. (130) shrinks.

*Table 55. Designs A and C2 with the FQP3P50 and FDP5N50NZ, with 1 Ω and 0.82 Ω source resistors (`scripts/mosfet_output_stage.py`). The 1 Ω columns repeat Table 54 down to the power row. The limiter and overload rows come from the script's commands `edge` and `ro` and apply to design A only, under the conditions of Section 5.4.*

| | A, 1 Ω | A, 0.82 Ω | C2, 1 Ω | C2, 0.82 Ω |
|---|---|---|---|---|
| $R_{B1}$ for 50 mA | 12.69 kΩ | 12.66 kΩ | 12.70 kΩ | 12.68 kΩ |
| Idle current with $R_{B1}$ 1 % higher | 62.2 mA | 62.9 mA | 62.2 mA | 62.9 mA |
| Phase margin, 0 pF to 10 nF | 62–68° | 62–68° | 64–69° | 64–69° |
| Slew rate, no load / 300 pF | 2640–2950 / 1930–2160 V/µs | 2690–2970 / 2210–2250 V/µs | 2880–3090 / 2020–2410 V/µs | 2880–3100 / 2380–2640 V/µs |
| 1 % settling into 300 pF | 147–158 ns | 144–150 ns | 150–162 ns | 144–152 ns |
| THD at 2 MHz / 1 MHz into 300 pF | 0.37 % / 0.49 % | 0.37 % / 0.49 % | 0.38 % / 0.53 % | 0.38 % / 0.53 % |
| Power at 2 MHz into 300 pF; each output device | 51.3 W; 18.3 / 17.0 W | 51.5 W; 18.5 / 17.1 W | 48.6 W; 18.2 / 17.0 W | 48.8 W; 18.4 / 17.0 W |
| Largest limiter current on the rising edge into 300 pF | 6.9 mA | 1.7 mA | — | — |
| Full scale at 2 MHz into 1 nF: load current, amplitude, THD | 0.76 A, 67.0 V, 6.8 % | 0.87 A, 76.5 V, 4.7 % | — | — |
| Each output device into 1 nF; largest instantaneous | 29.8 / 28.2 W; 105 W | 32.2 / 30.2 W; 117 W | — | — |
| Load current, full scale at 2 MHz into 10 nF | 1.08 A | 1.17 A | — | — |
| Slew rate of a ±100 V step into 10 nF | 90–111 V/µs | 109–128 V/µs | — | — |

::: side
![Figure 56](figures/fig13_mosfet_limiter_edge.png)

*Figure 56. The rising edge of design A's ±100 V step into 300 pF with the bipolar pair, and with the FQP3P50 and FDP5N50NZ at $R_O$ = 1 Ω and 0.82 Ω: (a) the voltage across the load; (b) the collector current of the limiter transistor QL1, which it draws from the high-impedance node. With 1 Ω the limiter takes up to 6.9 mA of the voltage amplifier's 34 mA and slows the second half of the edge. With 0.82 Ω it takes 1.7 mA, and the edge is as fast as the bipolar stage's.*

:::

**What the comparison shows.** The simulation confirms what Section 6.1 estimated and shows what the estimate left out. The planar 500 V MOSFET pair buys 6–9° of phase margin and about 5 % of crossover. Against that, it brings the following costs:

- *Power.* The amplifier draws 4.7 W more at full power into 300 pF, most of it due to the FQP3P50's drain-source capacitance, which its model probably overstates about twofold.
- *Slew rate.* The current limiter caps the slew rate into 300 pF unless $R_O$ is lowered to 0.82 Ω, and that change raises the fault current by 8–21 %.
- *Stability.* The gain margin is 12–14 dB instead of 15–17 dB, and the followers have a resonance near 0.8 GHz whose behaviour depends on the layout.
- *Bias.* The bias trim is twice as sensitive, and the thermal tracking has to be redesigned.
- *Supply.* The N-channel part is in production only as a DPAK.

With the FQP5N50C, the gain margin (8–11 dB) and the dissipation (22–23 W per device) are worse still. On balance, the comparison favours the bipolar MJE15034/MJE15035 for this amplifier. A MOSFET version would be worth building only where the extra margin is to be spent on a higher crossover, and only after a bench prototype of its output stage has shown no local oscillation.

### 6.3 GaN and SiC inside the linear amplifier

This subsection asks whether the limits found in Section 5 come from silicon itself, and the answer is that they do not. The four limits are the load current and the heat it causes (Table 1, set by the load), the capacitance and slewing current at the VAS node (about 14 pF, Section 3.2), the output transistors' speed relative to the loop (Section 5.1), and the output transistors' base charge and second breakdown (Sections 5.2 and 5.5). Wide-bandgap devices would change the last two, but at the cost of new problems. They would also change the architecture that becomes possible for loads far larger than 300 pF (Section 6.4).

The comparison has to be made position by position, because a linear amplifier asks different things of its transistors in different places.

**At the high-impedance node and in the cascodes.** Here a transistor carries 7–37 mA with up to 240 V across it, and what matters is the capacitance it adds to the 14 pF node (Section 3.2). The KSC3503 and KSA1381 add 2.6 and 3.1 pF at 30 V, and less at higher voltage. The smallest wide-bandgap transistors rated for this voltage are power devices sized for amperes. EPC's 350 V EPC2050 has an output capacitance of about 110 pF at 100 V and 65 pF at 350 V (data sheet, Fig. 5b, p. 3), which is 20–40 times more. The 650 V GS-065-004-1-L has 7 pF at 400 V (GaN Systems data sheet, pp. 3–4), which is still two to three times more than the bipolar parts, and it has more at lower voltage. Wide-bandgap devices would therefore slow the high-impedance node, not speed it up.

**In the output stage.** Here a transistor must carry 0.4 A at up to 227 V with little capacitance of its own, survive the instantaneous stress of Section 5.5, and turn off quickly. GaN has two real advantages in this position. A HEMT stores no minority charge, so the base-charge cross-conduction of Section 5.2 would not arise. In addition, EPC states that the temperature coefficient of its transistors is positive throughout their range of operation, so that a hot spot passes its current to the rest of the die. In EPC's tests, 25 EPC2001 transistors, biased linearly with the case at 25 °C, failed at higher power than the published DC, 100 ms and 10 ms limits (Worman and Ma, Bodo's Power Systems, September 2012, pp. 44–46, Figs. 1–2; repeated in EPC application note AN014, pp. 1–3). Bipolar transistors, by contrast, are limited by second breakdown (Section 5.5). Four drawbacks stand against these advantages.

1. *No complementary p-channel part.* None of the catalogues that were checked lists a p-channel GaN or SiC power transistor. The research p-channel GaN transistor reported by Zheng et al. carried at most 6.1 mA/mm, against 350 mA/mm for the n-channel transistor on the same wafer (IEEE Electron Device Lett. 41, 26 (2020), https://doi.org/10.1109/LED.2019.2954035, as reported in Semiconductor Today 15(1), 62–63 (2020)). A GaN output stage therefore has to be quasi-complementary, with an n-channel follower at the top and an n-channel transistor at the bottom driven through a high-voltage level shifter. Such a stage gives up the symmetric push-pull drive on which both designs rely.
2. *Fragile gates.* The EPC parts allow +6 V and −4 V between gate and source (data sheets, p. 1), and the GS-065-004-1-L allows +7 V and −10 V. In a follower the gate-source voltage is normally a few volts. During fast slewing, overload or a short at the output, however, the driver can push it well beyond those limits, so clamps are needed at every gate.
3. *Mounting and heat.* The EPC parts are bare die with solder bumps, and the GS-065-004-1-L is a 5 × 6 mm PDFN with a thermal resistance of 4 K/W from junction to its bottom pad. Dissipating 14 W per transistor (Table 5) in such packages takes far more care than bolting a TO-220 to a heat sink.
4. *Charge trapping.* In GaN HEMTs, traps capture and release charge with very different time constants, which depend on the terminal voltages. In RF power amplifiers this causes memory effects and distortion (Florian et al., IEEE Trans. Microw. Theory Techn. 65, 5046 (2017), https://doi.org/10.1109/TMTT.2017.2723003, abstract only). In a DC-coupled linear stage the same mechanism would presumably show up as a slow drift of the bias and gain after large swings, but no measurement of this was found.

The RF GaN HEMTs designed for linear amplification, such as the CGH40010F, do not fit either. They run from 28 V, are rated for 120 V at most, and are depletion-mode parts that need a negative gate bias (MACOM data sheet, pp. 1–2). They would have to be stacked to stand off 240 V.

**SiC.** SiC offers nothing at this voltage. Its smallest MOSFETs are rated for 650 V or more. The 900 V C3M0280090D, for example, has input, output and reverse-transfer capacitances of 204, 26 and 3 pF at 600 V and an internal gate resistance of 23.5 Ω. Its recommended gate drive is −4 V/+15 V, and its threshold falls from 2.7 V at 25 °C to 2.2 V at 150 °C, or about −4 mV/K (Wolfspeed data sheet, pp. 1–2). At the low currents of a linear stage, a threshold that falls with temperature makes the current at a fixed gate voltage rise as the die heats, which is the condition for hot spots. SiC MOSFETs in linear mode are indeed reported to be electrothermally unstable (Liu et al., IPEC-Nagasaki 2026, https://doi.org/10.23919/IPEC-Nagasaki2026-EC64663.2026.11597330, abstract only). Their threshold also moves with gate stress: it shifts by 6 % after 10 s at 17 V and recovers to 2 % within 10 s (Ortiz Gonzalez et al., Microelectron. Reliab. 100–101, 113389 (2019), https://doi.org/10.1016/j.microrel.2019.06.081, Fig. 15).

The normally-on SiC JFET UJ3N065080K3S is the rugged exception. Its pinch-off voltage barely moves with temperature, and its data sheet gives a DC safe operating area that reaches the power limit of about 190 W at 100 V (onsemi data sheet, Figs. 9 and 12). Its reverse-transfer capacitance, however, is 88 pF at 100 V (p. 3), so as a follower it would load its driver with about thirty times the KSA1381's capacitance.

**Silicon MOSFETs.** These remain the conventional route to ruggedness. Vishay's 400 V planar pair IRFR310/IRFR9310 (DPAK) has output capacitances of 34 and 50 pF and reverse-transfer capacitances of 6.3 and 8 pF at 25 V (data sheets, pp. 1–2). The output capacitances are comparable to the MJE15034/MJE15035's 39 and 59 pF, and planar MOSFETs have no second breakdown. Section 6.1 widens the search to 33 MOSFETs. There, this pair's 1.7–1.8 A rating fails the 2 A requirement, and the 500 V FQP3N50C/FQP3P50 come out as the better candidates. Vishay publishes a SPICE model for the IRFR9310 but not for the IRFR310.

For the linear amplifier, then, silicon bipolar transistors are not what limits a 300 pF load at 2 MHz. Wide-bandgap output devices would remove the cross-conduction and second-breakdown concerns, but at the price of complementary symmetry, robust gates and easy mounting. In the small-signal positions they would make the circuit slower.

### 6.4 Switched-mode and hybrid amplifiers for large capacitive loads

GaN changes the picture for the case that this note avoids, namely nanofarad loads at MHz frequencies, for which Table 1 gives 96–960 W of linear dissipation. A switching amplifier passes the reactive energy back and forth through its filter inductor instead of burning it. GaN makes switching at several megahertz and 100–600 V feasible, because it has no reverse-recovery charge and gate charges of 1–3 nC (typically 1.0 nC for the EPC2012C and 2.9 nC for the EPC2050; data sheets, p. 1).

The published state of the art nevertheless falls well short of DC–2 MHz at full swing.

- **The practical PWM limit.** Böhler et al. review ultra-high-bandwidth power amplifiers and put the practical limit at about one tenth of the switching frequency. The best GaN results they cite are 350 kHz of large-signal bandwidth, obtained with four interleaved legs at about 1 MHz (4 MHz effective), and 100 kHz at 10 kW (IEEE Access 10, 54613 (2022), https://doi.org/10.1109/ACCESS.2022.3172291, pp. 54615–54618).
- **Stepped waveforms at MHz.** Carpenter et al. drive a HIFU transducer from DC to 5 MHz at up to 600 Vpp with a 5-level GaN bridge (GS66502B), delivering 225 W at 1.1 MHz into 50 Ω. Their waveforms are stepped, not arbitrary (IEEE Trans. Biomed. Circuits Syst. 15, 270 (2021), https://doi.org/10.1109/TBCAS.2021.3067842, pp. 1–7).
- **Envelope-tracking modulators.** Supply modulators for RF power amplifiers switch at 10–25 MHz and follow 8–20 MHz envelopes, but at 10–50 V into resistive loads (Nogales, Popović and Lasser, IEEE J. Emerg. Sel. Top. Power Electron. 11, 3251 (2023), https://doi.org/10.1109/JESTPE.2023.3250346, Table I).

By the one-tenth rule, an arbitrary DC–2 MHz waveform at ±100 V would need an effective switching frequency of at least 20 MHz. Nothing near that has been reported for capacitive loads.

For tens of nanofarads at megahertz frequencies the realistic routes are a hybrid or a resonant drive. Fleming's dual amplifier pairs a slow high-voltage amplifier (Apex PA98) with a fast ±15 V class-AB stage (MJE15028/MJE15029), which is coupled to the load through a capacitor ten times the load's capacitance (Rev. Sci. Instrum. 80, 104701 (2009), https://doi.org/10.1063/1.3234261, Fig. 2 and Eq. 12). It reaches 2 MHz of small-signal bandwidth into 100 nF, but it delivers full voltage only below its crossover of about 400 Hz (pp. 104701-4 to 104701-6). A GaN switching stage could replace the slow amplifier, or it could supply the bulk current in parallel with a linear stage that keeps the accuracy (Böhler et al., pp. 54619–54620). In a resonant drive for a signal near one frequency, an inductor resonant with the load reduces the amplifier's task to supplying the losses.

For the 300 pF of this note, the 46 W dissipated by the linear stage justifies neither route.

---

## 7. What is not yet verified, and the next steps

The results above come from simulations with vendor models. Whether a built amplifier matches them depends on the following points.

1. **The KSC3503/KSA1381-class parts.** onsemi lists the KSC3503DS as "last shipments" and the KSC3503DSTU and KSA1381ESTU as obsolete (product pages, read on 5 November 2026), and both data sheets carry a "discontinued" watermark. onsemi's site search finds no other 2SC3503 product. Section 5.7 shows that the FZT458/FZT558 can take the fixed-voltage positions and that design A2 needs nothing else. Designs A1 and B1 still need four TO-126 transistors per amplifier with the KSC3503/KSA1381's figures, for the VAS cascodes or mirror outputs and for the drivers. KEC's KTC3503 and KTA1381 copy those figures: they are rated for 300 V and have a $C_{ob}$ of 2.6/3.1 pF and a $C_{re}$ of 1.8/2.3 pF at 30 V. These values were read from distributor listings and data-sheet mirrors. KEC's own product pages were not found, and neither was a listing for these parts at any large distributor, so their availability must be checked before ordering. Remaining onsemi stock is a second source. Either way, the slew rate scales inversely with the node capacitance (Eq. (23)): each extra picofarad at the 14 pF node costs about 7 %, or 150 V/µs.
2. **The output pair's safe operating area** (Section 5.5). It can be checked against pulsed data from onsemi or in a bench test at full drive with the case temperature monitored. Alternatively, a planar 500 V MOSFET pair such as the FDD5N50NZ/FQP3P50 (Sections 6.1–6.2) removes second breakdown, but it raises the peak stress at full drive from 48 W to 63 W (Section 6.2). For a floating load, the bridge with four modules per side avoids the question, because it stays inside the DC limit (Section 5.9).
3. **Heat.** At full drive into 300 pF, each output transistor dissipates 13–14 W and each high-voltage cascode about 1 W. Each driver dissipates 4.3–4.4 W, or 2.9 W at idle. In design A2, where two drivers share each side (Section 5.7), each driver dissipates 2.1 W, or 1.1 W at idle. The total dissipation is 46–47 W. With the MJE15034's thermal resistance of 2.5 K/W from junction to case (data sheet, p. 2), its junction runs about 35 K above the case. A TO-126 driver dissipating 4.3 W belongs on the main heat sink. The $V_{BE}$ multiplier must sit on the output transistors' heat sink as well, so that the idle current falls as they warm.
4. **Layout and mounting.** The 14 pF at the high-impedance node includes no wiring or mounting capacitance. Each picofarad there lowers the slew rate by about 7 % (Eq. (23)) and the crossover by the same fraction (Eq. (22)). The reference layout's node copper, the drivers' base pins included, adds an estimated 9.4 pF on two layers (an upper bound) and 12.6 pF on a four-layer board with the planes cut out beneath the node, more than the 6 pF of CC1 and CC2, which therefore become trims, to be fitted only if the built board's margin calls for them. Simulated with these capacitances and without CC1 and CC2, design A keeps margins above 61° but slews at 1830–1840 V/µs and 1550 V/µs, has 9.6 MHz and 7.6 MHz of small-signal bandwidth and distorts by 1.45 % and 1.97 % at full power at 2 MHz (Table 36). With the planes beneath the node, a four-layer board would add 30.6 pF and push the slew rate below the specification (Section 5.17). Lowering $R_E$, or a trimmer between each input pair's emitters, restores the bandwidth, and a front end scaled with the node's capacitance and trimmed restores the slew rate and the distortion (Table 38); a prototype is trimmed on the bench (Section 5.17). A two-dimensional field solution confirms the closed form for the four-layer cut-out within 4 % (Table 39); the two-layer estimate remains an upper bound, and neither includes the heat sink or the mounting. The transistors whose collectors sit on the node are the VAS cascodes Q11 and Q12 (or design B's mirror outputs) and the spreader QB. They dissipate up to about 1 W but must not face a grounded heat sink, so they need floating clip-on heat sinks or small packages (Sections 3.1 and 3.2). The input cascodes' collectors tolerate about 10 pF. The feedback resistor dissipates 2.6 W at 100 V DC in design A (3.9 kΩ) and 6.7 W in design B (1.5 kΩ). It should be a low-capacitance part with a voltage coefficient of 10 ppm/V or less (Eq. (26)), mounted close to the inverting input. The output transistors need low-inductance decoupling, because they draw peaks of 0.38 A at 2 MHz from the rails (Section 3.1). Section 5.14 estimates what the leads' and traces' inductance does. It matters most in the drivers' base circuits and at the collectors' decoupling, and the input and feedback returns may share at most about 0.3 nH with the rails' returns (Eq. (67)).
5. **The cable** (Section 5.18). One metre of RG-58 adds about 100 pF and 250 nH, and with 300 pF behind 47 Ω it does not peak. Cables of higher impedance peak beyond the lengths of Eq. (98), and a long run of such a cable needs $R_S = Z_0$ (Eq. (99)). Left unterminated, no passive cable can make the amplifier oscillate (Eq. (102), with eight cables simulated in Table 41), but a long cable overloads it where its input looks like a short (Eq. (103)). Eqs. (104)–(108) extend this to any passive load and to series termination at either end: a resistor at the load removes the ringing but not the overload, and a piezo near its series resonance draws a current set by its motional resistance (Table 44). The simulations use lossless cables, 300 pF and one illustrative piezo model (Table 43); the cables' loss, a real piezo's measured impedance, the connectors and the current limiter's own loop while it conducts were not covered, and a bench test should check the response at the load with the cable intended.
6. **What was not simulated at all.** The start-up and shutdown of the four rails, the part-to-part spread and the effects of temperature were not simulated. Real offsets will exceed the simulated 38–52 mV, which the servo removes, and Section 3.6 lists the trims that absorb the parts' spread. The simulations run at a uniform 27 °C, so they do not include the junctions' self-heating, which Section 3.1 estimates to double the output pair's crossover current after sustained full power. The references are noiseless in the simulations, and design A's tail references need filtering to stay so (Eq. (27)).
7. **The bridge's inverting side** (Section 5.9). The bridge simulations drive side B through an ideal inverter. Neither side-B modules wired as inverting amplifiers nor a fast inverting buffer ahead of them has been simulated. Any difference in delay between the two sides appears as a common-mode voltage at the load.
8. **Distortion at 2 MHz** (Section 5.10). The distortion of 0.5 % in designs A and C2 relies on a cancellation between the VAS and the node's voltage-dependent capacitance, and this cancellation was found, not designed. Only its sensitivity to bias has been simulated: moving C2's input-cascode bases by ±40 mV moves the distortion between 0.49 % and 0.58 %. Its sensitivity to part spread, temperature and the cascodes' type has not been simulated. A build should therefore budget about 0.9 %, the distortion without the cancellation. The second harmonic into a capacitive load, −52 dBc at 2 MHz into 300 pF, rests on the MJE15035 model's base resistance of 3.6 Ω, which the data sheet does not specify. A measurement into 300 pF, compared with a measurement without load, would show whether the real part's base resistance is as large (Section 5.12). The THS3001's offset of up to 3 mV (data sheet, p. 6) appears at the output multiplied by 40, so design C needs the servo of Section 3.4 or a trim as much as design A does.
9. **The MOSFET output stage** (Section 6.2). Its simulation rests on models whose output and reverse-transfer capacitances differ from their data sheets by factors of 0.2–3.5 at 25 V (Table 53), a difference that shifts the margins by 1–2° and the dissipation by a few watts. The source followers' resonance near 0.7–0.9 GHz depends on lead and layout inductances that the simulation does not contain, so only a bench prototype can show whether the stage oscillates locally. With the TO-220's data-sheet lead inductances, it would lie near 0.3 GHz (Section 5.14). The bias spreader's thermal tracking must be redesigned, because a multiplier mounted as in Section 3.1 would overcompensate about twofold. The DPAK FDD5N50NZ must also pass 18 W through the board into the heat sink. The 0.82 Ω source resistors that restore the slew rate raise the overload dissipation by about 2 W per device, and their effect on the safe operating area has not been assessed. The gate zeners that Section 6.2 recommends are not in the simulations. Estimates show that they draw at most 1.4 mA, never conduct in a sustained short, and absorb at most a fraction of a millijoule in a fast event, which is well inside the MMBZ12VALT1G's pulse rating.
10. **Protection against a sustained short and large capacitive loads** (Sections 5.13 and 5.19). As designed, the output stage does not survive a sustained short: a short behind $R_S$ puts up to 75 W into one output transistor at 60–77 V and 38–68 W into $R_S$, 2.0–2.4 times the MJE15034's DC current at that voltage. Section 5.19 plans a digital supervisor that estimates each output transistor's dissipation from slow averaged signals, the collector currents and the output voltage, and switches the VAS cascodes off. Its estimate reads high for every sine, at least 0.68 of the true value for two-level drive and never less than 0.515 for any waveform. It has not been built or simulated. Open are the threshold and the averaging time, which the firmware sets and for which Section 5.19 gives the cases (Table 48); the contour of its second-breakdown rule, which needs pulsed safe-operating data (item 2); the switch at the cascodes and the stage's behaviour while switched off and on restart, including the off-state leakage at temperature and the servo; the sense chain's calibration; and whether the amplifier must take full-scale steps into capacitors of several microfarads, which would probably destroy the MJE15034 through second breakdown, or a maximum load capacitance is stated, or the MOSFET pair is used. A DC output held near either rail puts the opposite output transistor at about 220 V with the idle current, 1.39 times the DC line at 50 mA and 0.84 of it at 30 mA (0.97 with a 60 °C case), and the opposite driver at 5.4 W, which a 60 °C case cannot carry (Section 5.19). The idle current of 30 mA, and for the drivers a case below about 50 °C, a standing current that falls without the 2 MHz drive or, for unipolar stacks, a negative rail closer to ground, remain to be chosen and simulated. A series resistor of about 200 Ω would remove the short-circuit and large-capacitor risks without a shutdown, at the cost of full swing at 2 MHz into 300 pF on ±120 V rails (Section 5.13). A delayed fold-back limit, a passive network around a second small limiter transistor per side, adds an analog backstop (Section 5.13). In its full form, with a 1.5 Ω sense resistor in series with each emitter resistor, 10 Ω in series with its capacitor (without which its own loop rings at 1–2 MHz), a diode in each fold transistor's collector and 220 pF across each limiter's base resistor, it holds a short at 19–26 W and pulls a full-scale step into 1 µF down to 0.12–0.23 A within about a microsecond, without ringing. Open are its behaviour in sustained overloads, where a full-power 2 MHz run into 1 nF settled at a +75 V output offset with the PNP output transistor at 2.5 times its DC line, the threshold's 8 % window over temperature, and the distortion that the sense resistors raise from 0.48 % to 0.68 %.
11. **The phase margin's dependence on the transistors' speed** (Sections 3.5 and 5.1). The margins of 53–61° for loads of 0 pF to 10 nF rest on the models' transition frequencies at the operating point, which are about 60 MHz for the output transistors and 154 MHz for the drivers. The data sheets guarantee less. The MJE15034/MJE15035 data sheet guarantees only 30 MHz at 0.5 A (p. 2), and the KSC3503's gives 150 MHz as a typical value with no minimum (p. 2). By Eqs. (35)–(36), output transistors with a transition frequency of 30 MHz double the capacitance that a large load can reflect onto the node, from 56 pF to 113 pF. They also raise the output stage's lag at the 7.2 MHz crossover from 16° to 20° with 300 pF and from 22° to 31° with 10 nF. Drivers with 100 MHz instead of 154 MHz add 6–10° at every load, and both changes together add 13–20° with a load. That would lower the margin with 10 nF from 55.6° (Table E) to about 35°, at which the amplifier is still stable but rings. Section 5.1's generic 30 MHz card, which left a margin of 4° with 300 pF behind 33 Ω, shows the same dependence. These lags use Eq. (35)'s interpolation, which is only approximate for 300 pF. A loop-gain run with the output and driver cards' transition frequencies scaled down would bound the margin, and steps into 300 pF and 10 nF on the first built stage would measure it. A larger $R_S$ reduces the dependence: with 200 Ω, the lag with 10 nF would be 17° even at 30 MHz (Section 5.13).
12. **Local oscillation of the followers** (Sections 5.14 and 6.2). An emitter follower whose emitter sees capacitance presents a negative resistance at its base, and with inductance in its base circuit it can oscillate at hundreds of megahertz, far above the loop's crossover. The simulated bipolar stage shows no such resonance: its transfer from bp to outi stays below 1.14 up to 1 GHz (Section 6.2). However, onsemi's bipolar cards are plain Gummel-Poon models without lead inductances, and the simulations contain no layout (Section 4). Section 5.14 estimates by hand that the drivers, not the output transistors, are the likely oscillators. With the cards' base resistances, 6–12 nH in the KSC3503's base circuit meets the oscillation condition (Eq. (64)), although at frequencies where the card is least reliable, whereas the output transistors' own collector-base capacitance shunts most of the negative resistance that an open output gives them. A resistor of a few tens of ohms at each driver's base would remove the risk for about 0.2° of phase margin, and pads for a few ohms in series with each output base can be kept in reserve. Neither is in Figure 2 or in the simulations. The estimates take every collector as an AC ground and leave out excess phase. The next steps are a simulation with the inductances and capacitances of a two-layer reference layout, extracted with the field solvers FastHenry and FastCap, and a bench test of the output stage without load and with capacitive loads. The bench test should search up to 1 GHz with a near-field probe and a spectrum analyser, because an oscilloscope can miss an oscillation at several hundred megahertz. Section 5.15 draws a reference two-layer layout and breaks down its inductances in closed form; extracting that layout with FastHenry and simulating design A with the result (`layout_parasitics_plan.md`) is the next step. Section 5.17 repeats the breakdown on a four-layer board, which lowers every branch by 28–66 % but leaves the packages' floor, and compares the closed form with FastHenry: within 4–10 % on whole loops closed through the planes, while a branch whose return does not flow in the planes beneath it keeps up to twice the closed form's value, so the ground connections at the ends of the branches are part of the design.
13. **The current limiter's own loop** (Sections 3.1 and 5.4). When QL1 or QL2 conducts, it closes a second feedback loop around the output stage: the output current develops a voltage across $R_O$, and the limiter answers by taking current from the high-impedance node. With a capacitive load, this loop's gain and phase depend on the load, and its stability has not been analysed. The simulations show the loop settling, but only in the overloads that have been run: full-scale 2 MHz sines into 1 nF and 10 nF, ±100 V steps and square waves into 1 nF and 10 nF (Sections 5.4 and 5.11, Table 55), and the edges of designs B and C1 into 300 pF, where C1 overshoots by up to 2.1 % (Table 15). Transient runs into a short and into 1 µF show that the limiter does oscillate while it limits hard (Section 5.13): behind 47 Ω at about 18 MHz for the first 13 µs of a short with a 100 V command and of a full-scale step into 1 µF, and behind 10 Ω at 20–23 MHz for the first 9–13 µs and in later bursts. Limiting with the MOSFET pair has not been run beyond the tests of Table 55, and the bench test with the output shorted through a few ohms remains to be done. Measured at QL1's base, its loop has −13° to 3° of phase margin in sustained limiting. A capacitor of 220 pF across each limiter transistor's base resistor $R_L$, which cancels the pole of the transistor's input capacitance, raises the margin to 32–44° and removes the ringing in the simulations without changing specified operation (Section 5.13). It is part of the fold-back network of Figure 29 but not yet of design A's drawing and netlist. Inductance in the limiter's sense loop adds $L_s\,\mathrm{d}i/\mathrm{d}t$ to the sensed voltage (Eq. (66)). On the ±100 V step into 300 pF it matters only above about 10–15 nH (Section 5.14); the 220 pF capacitor does not filter it.
14. **The series resistor for large stacks** (Sections 2.1 and 5.1). With 47 Ω, design A's small-signal bandwidth into a stack of 10 nF to 1 µF is about five times below that of a driver with 10 Ω behind its output. A 10 Ω version with CC1 = CC2 = 5.6 pF matches such a driver in simulation and keeps at least 53° of margin for loads up to 1 µF, but it loses the 2 MHz full-power performance (94.9 V and 1.90 % into 300 pF). Its margin depends on the output transistors' speed even more than design A's (item 11): the reflected capacitance, $1/(2\pi f_{T,\mathrm{out}} R_S)$, is 4.7 times larger with 10 Ω, and it doubles again if $f_{T,\mathrm{out}}$ is the guaranteed 30 MHz rather than the model's 60 MHz. The variant has not been simulated with the boards' capacitance of Section 5.17. It also weakens the protection: a short behind 10 Ω reaches 99–128 W at about 110 V, beyond even the MJE15034's 100 ms line, and a full-scale step into a large capacitor starts at 207 V, beyond the voltages at which the sister parts show no second-breakdown limit at 0.1 ms (Section 2.1). The variant therefore needs the supervisor and a check of second breakdown above 200 V. Switching $R_S$ and the compensation capacitors together between the two settings would give one amplifier both modes; the switch, its parasitics and its effect on the node have not been designed.

The next steps are to draw schematics of the chosen version, to check the availability of the KTC3503/KTA1381, and to build a bench prototype of the high-voltage stage alone.

---

## 8. Files

All paths are relative to this folder.

| Path | Content |
|---|---|
| `netlists/` | standalone, commented netlists: design A (`designA_vfa.cir`), design B (`designB_cfa.cir`), design A with the servo (`designA_vfa_servo.cir`), design A1 (`designA_vfa_fzt_kt.cir`), design A2 (`designA_vfa_allfzt.cir`), four A1 modules for 1 nF (`designA1x4_1nF.cir`), the two bridges (`designA1_bridge2x2_1nF.cir`, `designA1_bridge4x4_1nF.cir`), designs C1 (`designC1_opamp_mirrors.cir`) and C2 (`designC2_opamp_cascodes.cir`), design A with the delayed fold-back limit of Section 5.13 (`designA_vfa_foldback.cir`), and designs A and C2 with the MOSFET output pair of Section 6.2, whose source resistors are 0.82 Ω (`designA_vfa_mosfet.cir`, `designC2_opamp_cascodes_mosfet.cir`). They include the model files from `sim/models/_lib/` and run in ngspice (`ngspice -b <file>`) and LTspice; the design C netlists, which also include TI's THS3001 model (`ti_opamps.lib`), and the MOSFET netlists, which include onsemi's MOSFET models (`onsemi_mos.lib`), were run in ngspice only |
| `scripts/swap_runs.py` | the in-production substitutes of Section 5.7: bias search and every check for each set of parts |
| `scripts/parallel_sim.py`, `scripts/parallel_table.py` | the four-module amplifier of Section 5.8 and the table of its results; its netlist is `netlists/designA1x4_1nF.cir` |
| `scripts/bridge_sim.py`, `scripts/bridge_step_probe.py`, `scripts/soa_ratio_saved.py` | the bridge drive of Section 5.9, the probe of its limiters during the step, and the safe-operating ratios of Table 10 from the saved waveforms; the netlists are `netlists/designA1_bridge2x2_1nF.cir` and `netlists/designA1_bridge4x4_1nF.cir` |
| `scripts/hvamp_sim.py` | the designs, the test benches and the checks (operating point, AC, loop gain, step, sine, noise); the clamp across the drivers' link (`CLAMP`) and the settling of the full-power sines (`SINE_SETTLE`) are set here |
| `scripts/cdd_long_runs.py`, `scripts/make_link_figure.py` | Section 5.2: runs of 1000 periods at 2 MHz for the drivers' link with $R_D$ = 68 Ω alone, 33 Ω, the clamp, and the clamp without CDD, and the MOSFET stage (Table 7, Figure 12) |
| `scripts/clamp_bias.py` | $R_{B1}$ for 50 mA of output idle current in every bipolar design with the clamp, and the clamp's own setting for two output pairs (Sections 3.1 and 5.5) |
| `scripts/rerun_all.py` | re-runs every simulation behind the tables and figures in order, with a log per step in `sim/runs/rerun_logs/` |
| `scripts/make_step_figure.py`, `scripts/step_limiter_probe.py` | Section 5.11: Figure 25, the step responses of every version, and the limiter currents of Table 15, with designs A, B, C1 and C2 also run without the limiter |
| `scripts/distortion_sweeps.py`, `scripts/distortion_model_sweep.py` | Section 5.12: distortion of designs A, B and C2 against frequency and amplitude (Table 16), and Section 5.10's two third-harmonic terms at every point of design A's sweep (Table 17) |
| `scripts/h2_trace.py`, `scripts/h2_waveforms.py`, `scripts/make_distortion_sweep_figures.py` | Section 5.12: the trace of design A's second harmonic with mirrored PNP models (Table 18), the output currents over a period and the base time constants of Eq. (52), and Figures 26 and 27 |
| `scripts/short_circuit_numbers.py`, `scripts/series_resistor_tradeoff.py`, `scripts/make_short_circuit_figure.py` | Section 5.13 and the gate-zener sizing of Section 6.2, without simulation: the larger series resistor's trade of bandwidth for safety; the dissipation of a short behind $R_S$ (Table 19), the junction temperatures from the data sheets' thermal responses (Table 20), the sister parts' second-breakdown lines (Table 21), the trip time and the step into a large capacitor (Eqs. (53)–(57)), the gate-source voltages at the fault currents and the zeners' capacitance, and Figure 28 |
| `scripts/lead_inductance_numbers.py`, `scripts/make_lead_inductance_figure.py` | Section 5.14, without simulation: the inductance of leads, traces and parts (Table 25); the main loop's lags; the followers' input impedance, the output transistors with an open output, the drivers' threshold base inductance from Eq. (64) and from the full loop (Table 26), and the cost of a base resistor at the crossover; the limiter's sense voltage and the injected second harmonic from the saved step and sine runs; Figure 33 |
| `parasitics/`, `scripts/inductance_breakdown.py`, `scripts/make_layout_plan_figure.py`, `scripts/make_inductance_figure.py`, `scripts/parasitics_views.py` | Section 5.15: the reference two-layer layout (`parasitics/layout_two_layer.py`, built from the package drawings in `parasitics/packages.py`), its plan view (Figure 34) and drawings from all sides (`figures/layout_views/`, `figures/layout_pages/`), and the closed-form breakdown of its critical branches (Table 27, Figure 35); the field-solver interface and its checks are described in `parasitics/README.md` and `layout_parasitics_plan.md` |
| `scripts/noise_budget.py`, `scripts/make_noise_figure.py` | Section 5.16: the analytical noise budget against ngspice's breakdown (Table 28), the transistors' 1/f noise and the resistors' excess noise (Table 29), and Figure 36 |
| `scripts/inductance_breakdown.py` (mode `four`), `scripts/four_layer_loop_effects.py`, `scripts/make_four_layer_figure.py` | Section 5.17: the reference layout on JLCPCB's four-layer stack-ups (the layout is built with `Board4` from `parasitics/packages.py`), its branches and their breakdown (Tables 33 and 34), the nets' capacitance to ground and its effect on the loop in closed form (Table 35), with the ratio of Eq. (64) and the cut-out extended beneath the drivers' base pins, and Figure 38; results in `sim/results/inductance_breakdown_4layer.json` and `sim/results/four_layer_loop_effects.json` |
| `scripts/board_capacitance_sim.py`, `scripts/make_board_capacitance_figure.py` | Section 5.17: design A simulated with the boards' capacitance to ground, entered through the `cboard` option of `scripts/hvamp_sim.py` (Table 36), and Figure 39; results in `sim/results/board_capacitance_sim.json` and `sim/results/board_capacitance_curves.json` |
| `scripts/board_distortion_model.py`, `scripts/pole_rearrangement_sim.py`, `scripts/vas_idle_sweep.py`, `scripts/compensation_table.py`, `scripts/make_compensation_figure.py` | Section 5.17: the third-harmonic terms with the boards' copper (Table 37), design A with its front end adjusted on two boards, the emitter-to-emitter trimmer included through the `ree` option of `scripts/hvamp_sim.py` (Table 38), the sweep of the VAS's idle current, and Figure 40; results in `sim/results/` under the scripts' names |
| `scripts/pour_cutout_2d.py`, `scripts/make_cutout_figure.py` | Section 5.17: the two-dimensional field solution of a trace with the ground cut out beneath it (Table 39, Figure 41) |
| `scripts/cable_options.py`, `scripts/make_cable_figure.py`, `scripts/balanced_line_fields.py` | Section 5.18: coaxial cables between the amplifier and the load (Table 40, Figure 42), and the open lines, twinax and triax (Table 45) |
| `scripts/cable_stability.py`, `scripts/make_cable_stability_figure.py` | Section 5.18: a long cable left unterminated, with design A's closed-loop output impedance, the loop gain, the small step and the full-power sine with cables between $R_S$ and the load (Table 41), and Figure 43; results in `sim/results/cable_stability.json` and `_curves.json` |
| `scripts/positioning_noise.py` | Section 5.16: position noise of Thorlabs' PC4QM stack driven by design A at +50 V: the stack's Butterworth–Van Dyke circuit from its data sheet (Eq. (80)), ngspice's white noise at the motional capacitance and the transfer to it, the 1/f and excess noise of the noise budget, Table 30 and Figure 37; results in `sim/results/positioning_noise.json` |
| `scripts/cable_length_sweep.py`, `scripts/make_length_sweep_figure.py` | Section 5.18: the full-power 2 MHz sine into 300 pF behind 16 lengths of RG-58, against the linear prediction of Eqs. (100), (101) and (103) (Table 42, Figure 44); results in `sim/results/cable_length_sweep.json` |
| `scripts/general_load_sim.py`, `scripts/make_general_load_figure.py`, `scripts/make_load_models_schematic.py` | Section 5.18: loads that are not a pure capacitance (the illustrative piezo of Table 43) and series termination at either end, with the loop gain, the small step and the full-power sine on RG-62 (Table 44), the circuit of Figure 45 and Figure 46; results in `sim/results/general_load_sim.json` and `_curves.json` |
| `scripts/supervisor_estimates.py` | Section 5.19: the slow dissipation estimates against the true dissipation (Table 47, Figure 48), the two cases of the threshold (Table 48), the averaging time with the PC4QM stack's step, the alternative with random instants, and the operating points against the DC line; results in `sim/results/supervisor_estimates.json` |
| `scripts/flow_supervisor.py`, `scripts/flow_style.py` | Section 5.19: the flow diagrams of the supervisor and of the four designs compared with it (Figures 47 and 50–53), each checked for overlaps before it is saved |
| `scripts/idle_current_numbers.py` | Section 5.19: the output pair at 50 mA and 30 mA idle without simulation: $f_T$ from the model cards, the output stage's lag (Eqs. (34)–(36)), the output resistance, the trim, the thermal loop gain and the warm crossover current, and a DC output held near a rail against the DC line (Table 49, Figure 49); results in `sim/results/idle_current_numbers.json` |
| `scripts/benchmark2_comparison.py` | Section 2.1, without simulation: benchmark 2's output resistance and currents from its maker's table of bandwidth against load, design A and benchmark 1 under the same conditions, design A's full-range limit at the two threshold cases and its noise from 1 Hz to 100 kHz (Table 3, Figure 1); results in `sim/results/benchmark2_comparison.json` |
| `scripts/low_rs_sim.py` | Section 2.1: design A with a 10 Ω series resistor, with CC1 = CC2 = 3 pF and 5.6 pF, simulated next to design A: the loop gain for loads of 0 pF to 1 µF, the closed-loop response from 10 Hz with interpolated −3 dB frequencies, ±1 V and ±100 V steps and the full-power 2 MHz sine (Table 3, Figure 1); results in `sim/results/low_rs_sim.json` |
| `scripts/foldback_numbers.py` | Section 5.13, without simulation: a delayed fold-back limit, the fold line through the averaged operating points of the specified drive and of a rail hold, where shorts behind 47 Ω and 10 Ω settle under it, full-scale steps into a large capacitor, the delay, the sense and the temperature window (Figure 30); results in `sim/results/foldback_numbers.json` |
| `scripts/foldback_sim.py` | Section 5.13: the delayed fold-back limit simulated on design A behind 47 Ω and 10 Ω, as first simulated, with the sense resistors alone, with $R_Z$ = 4.7 Ω and 10 Ω in series with CF, with the collector diodes, and in its full form with 220 pF across each limiter's base resistor, which also runs on design A alone: operating points, loop gain, closed-loop response, steps and full-power sines (into 1 nF as well for design A, design A with the capacitors and the full network), shorts with commands of 10, 50 and 100 V and a full-scale step into 1 µF, each case in its own ngspice process (Table 22, Figure 31); results in `sim/results/foldback_sim.json` and `sim/results/foldback_sim_curves.json` |
| `scripts/foldback_loop.py` | Section 5.13: the gain of the loop that the fold transistor closes while it limits, by double injection at its base, in shorts and with the load held at −90 V, against $R_Z$ and with the full network (Table 23, Figure 32), and of the loop that the current limiter closes, at its base, with Miller capacitors or capacitors across its base resistor (Table 24); results in `sim/results/foldback_loop.json` |
| `scripts/make_foldback_figures.py` | Figures 31 and 32, from the results of the two scripts above |
| `scripts/four_layer_checks.py`, `scripts/branch_fasthenry.py`, `scripts/branch_freespace_check.py` | Sections 5.15 and 5.17: FastHenry checks of the closed form on a plane transition and a lead loop over the planes, and on the layout's branches on two and four layers, the latter also with the planes cut out beneath the node (Table 32); results in `sim/parasitics/four_layer_checks/` and `sim/parasitics/branch_checks/` |
| `scripts/make_schematics.py`, `scripts/schematic_style.py` | the schematics of Figures 2–5, 13, 15, 17, 19, 20, 29 and 54, and the check of every drawing against its netlist; `scripts/check_schematic_checker.py` shows that the check reports planted errors, and `scripts_archive/check_designC_planted.py` and `scripts_archive/check_mosfet_planted.py` do the same for the design C and MOSFET sheets |
| `scripts/value_rationale_numbers.py` | the operating points and the node capacitance behind the part values of Section 3 |
| `scripts/pole_plan.py`, `scripts/pole_budget.py`, `scripts/node_impedance.py`, `scripts/make_pole_figure.py` | the pole plan of Section 3.5: the analytical poles from the transistors' small-signal parameters (Tables E and F), the simulated loop gain split into its blocks, the node's simulated impedance in designs A and B, and Figures 6 and 7 |
| `scripts/opamp_front_end.py`, `scripts/make_opamp_figure.py` | design C of Section 5.10: operating points, bias trim, loop gain, AC response, steps, sines and noise of both variants (Table 13), and Figure 21; the variants themselves are designs `opc1` and `opc2` in `scripts/hvamp_sim.py` |
| `scripts/gain_allocation.py`, `scripts/distortion_trace.py`, `scripts/distortion_mechanism.py`, `scripts/make_distortion_figures.py` | Section 5.10's split of the gain (Table 11), the distortion trace with parts replaced by ideal elements, the third-harmonic terms from Eqs. (47)–(50) (Table 14), and Figures 22–24; `scripts/harmonic_phases.py` reads the third harmonic's phase against the fundamental from the saved runs (Table 14) |
| `scripts/ths3001_model_check.py` | Section 4's check of TI's THS3001 model in ngspice and against its data sheet |
| `scripts/fet_model_check.py` | the MOSFET models against their data sheets (Table 53) |
| `scripts/mosfet_output_stage.py`, `scripts/mosfet_cross_conduction.py`, `scripts/mosfet_numbers.py`, `scripts/make_mosfet_figure.py` | Section 6.2: bias trim, loop gain and its split into blocks, the gate-stopper and gate-drain capacitance sensitivities, the large-signal checks and the clipping level of designs A and C2 with each output pair (Table 54), the 0.82 Ω variant with its overload tests and the rising edge of Figure 56 (Table 55); the output devices' channel and terminal currents at 2 MHz; Eqs. (128)–(133); Figures 55 and 56 |
| `sim/models/ti/` | the place for TI's THS3001 PSpice model (SLOJ001), which is not included and must be downloaded from TI to reproduce design C (`sim/models/README.md`); `scripts/models.py` uses it unchanged |
| `scripts/` (other) | model preparation, device checks, parameter scans, figures and the closed-form numbers; indexed in `scripts/README.md` |
| `sim/models/` | the vendors' transistor and MOSFET models (onsemi, Diodes, Nexperia) and the 2N3904/2N3906 cards of LTspice's library. None of them is included: to reproduce the simulations, download each from the page that `sim/models/README.md` lists and save it under the name given there; `scripts/models.py` then writes the ngspice-ready copies into `_lib/`, and the README documents every change it makes and why |
| `sim/runs/`, `sim/results/` | every simulated deck with its log and data, and the summaries |
| `figures/` | Figures 1–56 as PNG and PDF; the schematics are the files `schematic_*` |
| `refs/` | local copies of the cited documents, not redistributed; each is cited with its source in the References |
| `refs/pcb_rules/` | Eurocircuits' classification table for the vias of Section 5.15 |
| `refs/datasheets/resistor_noise/`, `refs/datasheets/small_signal_packages/` | the Vishay resistor documents behind Table 29 and the onsemi data sheets with the small-signal transistors' noise figures and package drawings (Sections 5.15 and 5.16) |
| `refs/benchmark/` | benchmark 1's data sheet and manual and the two application notes cited in Section 2 |
| `refs/benchmark2/` | benchmark 2's manual and its maker's application note, cited in Section 2.1 |
| `refs/commercial_amplifiers/`, `refs/cables/`, `refs/connectors/`, `refs/piezo_actuators/`, `refs/piezo_rayleigh/` | the commercial amplifiers' documents of Section 5.18, listed with their sources in `refs/commercial_amplifiers/README.md`, the cable data sheets, Ari and Giri's note, Storer and King's paper (in the scanned issue of Proc. IRE) and Ianconescu and Vulfin's paper, and Kim et al.'s paper with the BNC adapters' capacitance; the PC4QM stack's data sheet of Section 5.16, KEMET's sheet of the AE0505D08DF stack, and Bassiri-Gharb et al.'s paper with the Rayleigh law |
| `refs/datasheets/` | Diodes FZT458 and FZT558 data sheets; TI's THS3001 (SLOS217I) and LM7171 (SNOS760D) data sheets for Section 5.10; the output-device surveys of Section 6.1 with their data sheets (`output_device_survey/`), among them the FQP3P50, FDD5N50NZ, FDP5N50NZ/FDPF5N50NZ and FQP5N50C data sheets of Section 6.2 and the sister parts of Section 5.13; the gate zeners' data sheets (`zener/`) |

---

## Appendix. ngspice pitfalls and SPICE techniques

The simulations behind this note ran more than 1600 decks through ngspice. A few behaviours of ngspice and of the vendor models cost time or produced wrong numbers before they were understood, and a few techniques decided what the simulations could show. This appendix collects both for anyone who reruns or extends the simulations, giving each pitfall with its remedy and each technique with the script in which it is used. Section 4 summarises the method, and the scripts carry the details in their comments.

### Running ngspice from Python

- *Which ngspice.* Through `scripts/ngspice_shared.py`, the scripts load ngspice-46 as the shared library that KiCad 10 installs (`bin/ngspice.dll` on Windows), so no separate installation is needed. The library is looked for first at an explicit path, then through the `NGSPICE_LIBRARY` environment variable, then by the system's library search and finally in KiCad's default folder.
- *Code models.* The shared library reads no start-up file, so the XSPICE code models (`*.cm` in KiCad's `lib/ngspice`) must be loaded one by one with the `codemodel` command. Without them, any model that contains a PSpice switch fails, because ngspice translates PSpice switches into the code model `pswitch`. On Windows the command needs an absolute path, given in its short (8.3) form when the long one contains spaces. KiCad's `bin` folder must also be on the process's `PATH`, because the code models find their runtime libraries there.
- *PSpice compatibility.* TI's and onsemi's PSpice models need the command `set ngbehavior=psa`, which must be sent before the first deck is read. The mode it sets does more than accept PSpice syntax: it also translates PSpice's MOSFET level numbers (next section).
- *Reading the console output.* The library passes each line of output to a callback without a line end and with the prefix `stdout ` or `stderr `. The scripts split the collected text in front of each prefix with the regular expression `(?=std(?:out|err) )` and search the pieces for "error", "singular", "timestep too small", "no convergence" and "aborted". A word-boundary anchor in front of the prefix makes the split silently drop every line. Values printed with `print` are read back from the log by their names.
- *`print` evaluates expressions.* The command `print v(g) -i(vd)` prints the single expression v(g) − i(vd), not two values. The vectors must therefore be separated by spaces only, or each value must be given its own `print`.
- *Data files.* Bulk results are written with `wrdata` after `set wr_singlescale` and `set wr_vecnames`, which give one shared first column (time or frequency) and a header line. An AC vector takes two columns, for its real and imaginary parts, and a transient vector takes one.
- *Decks and folders.* Each deck is sourced from its own folder, so that relative `wrdata` paths land there. Afterwards the circuit and its plots are removed (`destroy all`, `remcirc`), so that nothing accumulates over thousands of decks. Model files are included by their absolute path in quotes, because the Google Drive volume that holds this folder has a space in its name and offers no short names.
- *Options that outlive their deck.* In one shared-library session, `.options interp` from a sine deck stays in force for every later deck, and a later deck whose internal step is longer than its output step then comes out with corrupted interpolated samples: a short-circuit run of design A peaked at 18 A and 1052 V instead of 1.0 A and 52 V. The command `unset interp` does not clear it. Runs whose internal and output steps are equal, such as the steps, are not affected, and a sine run that follows another gives identical numbers (`scripts_archive/interp_persistence_check.py`, `scripts_archive/interp_order_check.py`). `scripts/foldback_sim.py` therefore runs each case in a process of its own, with the sine runs last.
- *Quantities inside devices.* Device currents are not kept unless a `save` command names them before the analysis. Once `save` is given, only the named vectors exist, so the node voltages needed afterwards must be named as well. Devices inside subcircuits are named by their path: `@q.x1.xq13.q1[ic]` is the collector current of the transistor Q1 inside the wrapper XQ13 inside the amplifier X1, and `@m.x1.xq15.m_bsim3[id]` is the channel current of the BSIM3 core inside the MOSFET subcircuit XQ15.
- *Terminal currents include displacement currents.* A bipolar transistor's collector terminal current includes the displacement current of its own collector-base capacitance. The current that charges the node through a voltage-amplifier cascode is therefore the voltage-amplification transistor's collector current, not the cascode's collector terminal current (`scripts/value_rationale_numbers.py`). For the same reason, a MOSFET's source current includes the current into its drain-source capacitance, which looks like cross-conduction until the BSIM3 core's channel current is saved (Section 6.2, `scripts/mosfet_cross_conduction.py`).
- *Currents from a resistor's drop.* An expression that divides a resistor's voltage by a fixed value misreads the current as soon as the resistor's value changes. A `/1` written for the 1 Ω source resistors, for example, reads the 0.82 Ω variant's idle current 18 % low. The scripts therefore divide by the resistor's actual value.
- *Line ends on Windows.* Python's `Path.write_text` writes CRLF line ends on Windows, so the decks, the results and this note are written with `newline="\n"`.
- *BSIM3's check file.* For cards with PARAMCHK=1, ngspice writes `b3v32check.log` into the working folder. For onsemi's MOSFET cards this file contains warnings about zero junction perimeters and PSCBE2 = 0, and the model checks of Table 53 were made with these warnings present.

### Vendor models

- *Cleaning LTspice cards.* The 2N3904 and 2N3906 cards come from LTspice's `standard.bjt`, a UTF-16 file whose cards carry LTspice-only fields (Vceo, Icrating, mfg), which `scripts/models.py` removes.
- *Shared internal names.* Nexperia's PMBTA42 and PMBTA92 files give their internal models the same names, which clash when both files are included in one deck. Each prepared copy prefixes the internal names with its part number.
- *Wrapping cards as subcircuits.* The onsemi and Diodes transistor cards are wrapped as subcircuits with the pins C, B and E (the XQ instances), so that every position can take any part by name, as the substitutions of Section 5.7 do.
- *Checking every card against its data sheet.* The checks use each data sheet's own definitions, taking $f_T$ as $|h_{fe}|$ at 1 MHz times 1 MHz and $C_{ob}$ at $V_{CB}$ = 30 V with the emitter open (`scripts/device_check.py`). The onsemi KSA1381 card's zero-bias collector capacitance of 1.147 pF gives 0.30 pF at 30 V, a tenth of the data sheet's 3.1 pF, so the prepared copy scales it to 11.7 pF (Section 4, Table 4).
- *Testing a PSpice construct.* TI's THS3001 file contains a resistor with a model (`Re 28 29 Rt 50`) and model names that include the bare words NPN and PNP. Whether ngspice reads such a construct correctly is best settled by comparing the file with a copy in which the construct is rewritten in plain SPICE. For this file, both versions gave the same operating point to six digits (`scripts/ths3001_model_check.py`, Section 4).
- *PSpice's level numbers.* onsemi's MOSFET cards specify BSIM3 as LEVEL=7, which is PSpice's number for it. In the PSpice mode, ngspice translates this into its own BSIM3 (level 8). Having no version 3.1, it runs the cards' VERSION=3.1 as version 3.2.4 and issues a warning. Editing a card to LEVEL=8 breaks it, because the mode reads that as PSpice's level 8, which is BSIM4, and then ignores TOX, NCH and five other parameters (`scripts_archive/fet_ngspice_probe.py`).
- *Capacitances of charge-based models.* In a BSIM3 model in saturation, the drain current's response to the gate voltage is a transcapacitance, not the gate-drain capacitance. Read as a gate-drain capacitance, this response puts the FQP3P50's gate-drain capacitance at 377 pF instead of 15 pF. The scripts therefore measure capacitances from the gate current at 1 MHz, driving one terminal at a time: the gate for $C_{gg}$, the drain for $C_{gd}$ (and $C_{oss}$ from the drain current), and the source for $C_{gs}$ (`scripts/fet_model_check.py`).
- *Where models are weakest.* The MOSFET models reproduce their transfer curves within 0.34 V but miss the steep fall of $C_{oss}$ and $C_{rss}$ near 10 V by factors of 0.2–3.5 (Table 53). Results that depend on these capacitances are therefore given with their sensitivity (Section 6.2).
- *Temperature.* By default ngspice simulates at 27 °C, and the cards' nominal temperature is also 27 °C unless a card sets it. The amplifier runs use 27 °C, and the model checks set `.temp 25` to match the data sheets' 25 °C curves.
- *A behavioural op amp in a few lines.* The servo's op amp (`OPBEH` in `scripts/models.py`) is a behavioural current source $I = I_{\max}\tanh\left[g_m (v_+ - v_-)/I_{\max}\right]$ into a capacitor $C_1$, with a resistor that sets the DC gain and an output clamped 1.5 V inside the supplies. Its gain-bandwidth product is $g_m/(2\pi C_1)$, and its slew rate is $I_{\max}/C_1$.

### Convergence and operating points

- *Options.* Every deck sets `.options reltol=1e-4 gmin=1e-12 itl1=500 itl4=200`.
- *Seeding every deck.* With ±120 V rails and a high loop gain, ngspice's own search for the DC solution sometimes failed in decks with injection sources or behavioural op amps, and in one case it found a false state. Every deck is therefore started from the operating point of the plain closed-loop bench at the same input, which is passed as `.nodeset` and cached per circuit and input (`op_nodeset` in `scripts/hvamp_sim.py`). The seed must be taken at the input where the transient starts. A seed taken at 0 V for a step that starts at −2.5 V put a deck with a behavioural input buffer into a false state, which relaxed slowly and looked like a 3 % sag of the output.
- *Stepping is normal.* Even with the seeds, ngspice reached the operating point by gmin stepping in 339 of the 1648 deck logs of this project and by source stepping in 48. Stepping alone is no fault. The failure to watch for is the slowly relaxing false state described above.
- *Long fault runs.* The fold-back's fault runs last up to 1.2 ms with a largest step of 5–10 ns. They model the short as 1 mΩ after $R_S$ and use Gear integration (`.options method=gear`). The first attempts, with a 1 F capacitor as the short and the trapezoidal method, gave runaway values, but they ran after sine decks in the same session and were spoiled by the option above, so whether either choice fails on its own is not known.
- *No latch-up state.* Without a seed, ngspice finds the same operating point at −100 V and +100 V of output, with the bias spreader at 2.67 V (Section 4).

### Measurement techniques

- *Loop gain.* Middlebrook's double injection (Eq. (37)), with a voltage source and a current source between outi and RF, gives the true loop gain for a loop broken at any point. Crossover and margins are read at the first point of a 50-per-decade sweep where $|T| < 1$. Interpolating between sweep points would give margins 0.5–1.3° higher (Table E).
- *Splitting the loop gain.* The voltage-injection run also saves internal nodes, so that $T$ can be written as the product of the feedback network, the front end with the node, and the output stage, and so that each block's lag at the crossover can be read off (`scripts/pole_budget.py`). This showed that the bipolar output stage's lag arises at the node rather than in the followers (Section 3.5), and that the MOSFET pair gains its extra phase margin at the same place (Section 6.2).
- *A local loop whose port floats.* The loop that a fold transistor closes is broken in its base lead. The transistor's base-emitter port and the network's shunt elements return to outi, which moves with the loop, so the injected current returns to outi and the voltages are taken from outi. Referred to ground, the voltage injection reads the swing of outi and gives $|T|$ near 1 at all frequencies (`scripts/foldback_loop.py`).
- *A node's impedance with the loop open for AC only.* The feedback resistor is fed through a 1 MH inductor, and the inverting input is held at AC ground by 1 F, so that the operating point is the normal one while the loop is open at signal frequencies. An AC current injected into the node then gives the node's impedance, from which its capacitance and the followers' negative resistance follow (`scripts/node_impedance.py`, Section 3.5). Such extreme parts are harmless where voltages are read. In the companion photodiode-amplifier notes, however, they quantised small currents, so currents are best derived from voltages.
- *Steps and sines.* Steps use 1 ns input edges and a largest time step of 0.2 ns, and the slew rate is taken as the largest derivative of the output. Sines run for 45 µs before ten periods are stored, with a largest time step of 0.25 ns. ngspice's interp option stores a point every 2 ns, which keeps the files small without coarsening the solution. Storing ten periods straight from the operating point would not be enough, because the voltage across the drivers' link settles over tens of microseconds, and over hundreds without the clamp (Section 5.2).
- *Checking that the sines have settled.* Each run also compares the NPN output transistor's mean dissipation in the first and last stored periods and flags a difference of more than 1 % plus 0.05 W. Both periods are resampled onto 500 points, so that periods which are not a whole number of storage steps long (1.5 and 3 MHz) are averaged alike. None of the runs in this note is flagged.
- *Harmonic distortion.* The last four periods are resampled onto 4096 uniform points, so that the fundamental falls on the fourth bin of the FFT and harmonic $k$ on bin $4k$, and no window is needed. The distortion figure includes harmonics 2–10.
- *Noise.* The noise analysis runs in a deck of its own, because in the companion notes `setplot noise1` found no noise plot when other analyses preceded it in the same control block. The sweep starts at 10 Hz with 20 points per decade, so 1, 10 and 100 MHz are grid points and the band integrals need no interpolation at their edges.
- *Dissipation.* An output device's dissipation is the current in its emitter (or source) resistor times its collector-emitter (or drain-source) voltage, averaged over the last four periods. The supply power is each rail's voltage times its source's current. For the MOSFETs, the saved channel current separates the conduction current from the capacitive currents.
- *Bias trims.* For every variant, RB1 is found by bisection on the output idle current (`scripts/tune_bias.py`, `scripts/opamp_front_end.py`, `scripts/mosfet_output_stage.py`).

### Diagnosis with ideal elements

- *Replacing a part by its ideal function.* To find which part causes an effect, parts are replaced one at a time by ideal elements that keep the operating point. These are current-controlled current sources (`F` elements) acting as exact current mirrors, fixed capacitors in place of a transistor's collector-base capacitance, reverse-biased junction diodes with the card's capacitance law to restore only that capacitance's voltage dependence, behavioural current sources (`B` elements) that steer a sensed current between two paths, and an idealised op amp (`scripts/distortion_trace.py`, Section 5.10). Each substitution removes one property, so the change in the result is that property's share.
- *Mirrored models for even harmonics.* A PNP that uses its NPN partner's own model card is the exact mirror image of that NPN, and a complementary circuit built entirely from such pairs makes no even harmonics. In design A the second harmonic then falls below −180 dBc, the numerical floor. The difference that makes the even harmonics is found by making the circuit symmetric one position at a time and then giving the mirrored part one group of the real part's parameters at a time (Section 5.12). The bias must be re-set in every case, because a mirrored part changes the base-emitter voltages in the bias loop.
- *Measuring a sensitivity by adding a part.* Adding 10 pF from each MOSFET gate to its drain measured how much the margin depends on the models' $C_{rss}$ (Section 6.2).
- *Switching a function off.* Removing the current limiter showed that the limiter, not the output devices, capped the MOSFET stage's slew rate into 300 pF, and saving the limiter's collector current showed by how much (Figure 56).

### Keeping simulations, netlists and drawings consistent

- *One generator for everything.* The standalone netlists in `netlists/` are written by the same functions that build the simulated decks, and each is run once after writing (`scripts/export_netlists.py`). After a change to the generators, the netlists that should not change are regenerated and compared byte for byte with the stored files.
- *Variants under their own names.* Every variant is run and stored under a name that contains its changed parameters, in its own run folder and under its own key in the results, so that no variant can overwrite the runs behind a table or figure.
- *Drawings checked against netlists.* Every schematic is rebuilt into nets from its own geometry and compared with its netlist part by part, value by value and pin by pin. The check itself is tested by planting errors (`scripts/make_schematics.py`, `scripts/check_schematic_checker.py`). The comparison cannot judge whether a symbol is drawn in the conventional style, so every new symbol is also inspected by eye at high magnification.

### Pitfalls met with the same setup in other work

The companion notes on photodiode transimpedance amplifiers use the same ngspice setup with other vendor models, and they met the following pitfalls. None of them affects this note's results, but each would affect an extension of it.

- *Noiseless resistors in TI models.* In ngspice, a PSpice resistor with T_ABS = x gets the noise of (27 + x) °C, whatever the simulation temperature. TI's "noiseless" resistors (T_ABS = −273.15) therefore come out as noisy as at 27 K, and the op amp's noise comes out several times too high. Such resistors must be translated to resistors with `noisy=0`. The THS3001 model contains no such resistors.
- *Two TI libraries in one deck.* Two TI models can define helper subcircuits with the same name and different parameters. ngspice keeps the first definition, and the second model fails, so the helper names of one library must be prefixed.
- *ADI models in AC analysis.* Some ADI models stop every AC sweep with a singular matrix while the noise analysis runs. A large shunt resistance on every node (`.options rshunt=1e12`) cures the problem without changing the noise.
- *PSpice JFET cards.* ngspice's JFET model ignores ISR, NR, ZXTI, ALPHA, VK and MJ and accepts M without effect. The capacitance exponent therefore stays 0.5, and a PSpice JFET card can give a different gate capacitance in ngspice.
- *Models that say noise is not modelled.* Old National Semiconductor macromodels state in their comments that noise is not modelled, but ngspice gives their internal resistors thermal noise. Before noise sources are added to such a model, the noise it already produces must be measured with the model alone.
- *A fatal deck error.* After a fatal error in a deck, such as a missing include file, the shared library could not run further decks until it was loaded again.
- *Voltage injection alone.* A loop gain from a voltage injection alone gave the right phase margin, but it gave gain margins wrong by up to 18 dB and false second crossings. The double injection of Eq. (37) avoids both errors.

---

## References

**Benchmark 1 and application notes.**
- Benchmark 1's data sheet (2 pp.), user manual (7 pp.) and product page.
- W. M. van Spengen, "High voltage amplifiers: how fast are they really?", application note v2.0 (March 2016).
- W. M. van Spengen, "Driving piezoelectric actuators with high voltage amplifiers, Part II", application note v1.0 (January 2022).
- W. M. van Spengen, "High voltage amplifiers and the ubiquitous 50 Ohm: caveats and benefits", application note v1.0 (September 2017).

**Benchmark 2 (Section 2.1).**
- Its manual (revision of August 2025) and an application note from its maker on capacitive loads and the limits of the modulation output (March 2022).

**Papers.**
- A. J. Fleming, "A megahertz bandwidth dual amplifier for driving piezoelectric actuators and other highly capacitive loads", Rev. Sci. Instrum. 80, 104701 (2009), https://doi.org/10.1063/1.3234261.
- H. Müller, "Fast high-voltage amplifiers for driving electro-optic modulators", Rev. Sci. Instrum. 76, 084701 (2005), https://doi.org/10.1063/1.1988272, read as arXiv:physics/0506050.
- E. Boni et al., IEEE Trans. Ultrason. Ferroelectr. Freq. Control 65, 1078–1092 (2018), https://doi.org/10.1109/TUFFC.2018.2844560.
- J. Böhler et al., "Ultra-high-bandwidth power amplifiers: a technology overview and future prospects", IEEE Access 10, 54613–54633 (2022), https://doi.org/10.1109/ACCESS.2022.3172291.
- T. M. Carpenter et al., IEEE Trans. Biomed. Circuits Syst. 15, 270–280 (2021), https://doi.org/10.1109/TBCAS.2021.3067842.
- Nogales, Popović and Lasser, IEEE J. Emerg. Sel. Top. Power Electron. 11, 3251–3260 (2023), https://doi.org/10.1109/JESTPE.2023.3250346.
- J. Worman and Y. Ma, "eGaN FET safe operating area", Bodo's Power Systems, September 2012, pp. 44–46; EPC application note AN014.
- Zheng et al., IEEE Electron Device Lett. 41, 26 (2020), https://doi.org/10.1109/LED.2019.2954035, as reported in Semiconductor Today 15(1), 62–63 (2020).
- J. Ortiz Gonzalez et al., Microelectron. Reliab. 100–101, 113389 (2019), https://doi.org/10.1016/j.microrel.2019.06.081.
- J. E. Storer and R. King, "Radiation resistance of a two-wire line", Proc. IRE 39, 1408–1412 (1951), https://doi.org/10.1109/JRPROC.1951.273603.
- R. Ianconescu and V. Vulfin, "Radiation from transmission lines PART I: free space transmission lines", arXiv:1701.04878v3 (2018).
- N. Ari and D. V. Giri, "Review of characteristic impedance of two conductor transmission lines", Sensor and Simulation Note 301 (22 May 1987).
- B. S. Kim, W. Zhou, Y. D. Shah, C. Zhou, N. Işık and M. Grayson, "Generalized four-point characterization method for resistive and capacitive contacts", arXiv:1108.5006 (2011), https://arxiv.org/abs/1108.5006 (the capacitance of BNC adapters and of 1 m of coaxial cable, p. 4 and the captions of Figs. 4 and 5).
- N. Bassiri-Gharb, S. Trolier-McKinstry and D. Damjanovic, "Strain-modulated piezoelectric and electrostrictive nonlinearity in ferroelectric thin films without active ferroelastic domain walls", J. Appl. Phys. 110, 124104 (2011), https://doi.org/10.1063/1.3665410 (the Rayleigh law for strain, its Eq. (2) on p. 124104-1; PZT ceramics, p. 124104-4).
- Apex Microtechnology, application note AN19U, "Stability for power operational amplifiers" (the cable as a capacitance, p. 9).
- E. Hammerstad and Ø. Jensen, "Accurate models for microstrip computer-aided design", 1980 IEEE MTT-S International Microwave Symposium Digest, pp. 407–409, https://doi.org/10.1109/MWSYM.1980.1124303 (the microstrip formulas of Sections 5.15 and 5.17).

**Read as abstracts only.**
- Florian et al., IEEE Trans. Microw. Theory Techn. 65, 5046 (2017), https://doi.org/10.1109/TMTT.2017.2723003.
- Liu et al., IPEC-Nagasaki 2026, https://doi.org/10.23919/IPEC-Nagasaki2026-EC64663.2026.11597330.

**Data sheets.**
- onsemi: KSC3503 (Rev. 3, April 2025), KSA1381 (Rev. 2, April 2025), MJE15034/MJE15035 and MJE15032/MJE15033 (Rev. 7, December 2024), MJE340 (Rev. 15) and MJE350, UJ3N065080K3S (Rev. 4, June 2025).
- Diodes: FZT458 (DS33133 Rev. 7-2, March 2026), FZT558 (DS33139 Rev. 6-2, April 2026), FMMT458 (DS33088 Rev. 8-2) and FMMT558 (DS33101 Rev. 7-2); Zetex SPICE cards FZT458 and FZT558 (v3.0).
- Vishay: IRFR310 (91272 Rev. F) and IRFR9310 (91284 Rev. E); IRF830 (91063 Rev. D, August 2021), for the TO-220 lead inductances of Section 5.14.
- EPC2050 (June 2025) and EPC2012C (April 2021).
- GaN Systems GS-065-004-1-L (Rev. 220712).
- MACOM CGH40010F.
- Wolfspeed C3M0280090D (Rev. 05).
- Linear Technology LT1028/LT1128 (Rev. D).
- MOSFETs of Section 6.2: onsemi FQP3P50 (Rev. 4, May 2026); Fairchild (onsemi) FDD5N50NZ (Rev. C1, November 2013), FDP5N50NZ/FDPF5N50NZ (Rev. C1, December 2013) and FQP5N50C/FQPF5N50C (Rev. A, April 2003); onsemi's PSpice models of the FQP3P50, FDP5N50NZ and FQP5N50C (model library, downloaded on 6 November 2026). The other data sheets of the MOSFET survey are listed in `refs/datasheets/output_device_survey/fet_survey.md`.
- Small-signal transistors and package drawings of Sections 5.15 and 5.16: onsemi 2N3903/2N3904 (2N3903/D Rev. 9, August 2021) and 2N3904 (2N3904/D Rev. 3, October 2024), Fairchild (onsemi) 2N3906/MMBT3906/PZT3906 (Rev. 1.2.2, April 2014), MMBT3904L (MMBT3904LT1/D Rev. 14, August 2021) and MMBT3906L (MMBT3906LT1/D Rev. 14, October 2024), in `refs/datasheets/small_signal_packages/`.
- Resistor current noise of Section 5.16: Vishay Beyschlag MMU 0102, MMA 0204, MMB 0207 (document 28963, revision 02-Jun-2026), Vishay TNPW e3 (document 28758, revision 10-Apr-2026), Vishay D/CRCW e3 (document 20035, revision 14-Apr-2026) and the application note "Basics of Linear Fixed Resistors" (document 28771, revision 11-Nov-08), in `refs/datasheets/resistor_noise/`.
- Printed-circuit fabrication: Eurocircuits, PCB design classification overview (table of 07/05/2024), and JLCPCB, controlled-impedance stack-ups of its multilayer boards (https://jlcpcb.com/impedance, read on 8 November 2026, the four-layer stack-ups of Table 31 copied to a text file), in `refs/pcb_rules/`.
- Gate zeners of Section 6.2: Diodes Incorporated BZX84C2V4–BZX84C51 (DS18001 Rev. 33-2, February 2018) and onsemi MMBZ5V6ALT1G–MMBZ47VALT1G (MMBZ5V6ALT1/D Rev. 22, June 2026), in `refs/datasheets/zener/`.
- Piezo stack of Section 5.16: Thorlabs PC4QM, co-fired stack, 150 V, 9.1 µm (DOC-104739 Rev D, 22 June 2026, https://media.thorlabs.com/globalassets/items/p/pc/pc4/pc4qm/doc-104739.pdf); the product page of the discontinued AE0505D08F (https://www.thorlabs.com/item/AE0505D08F, read on 19 November 2026).
- Cables of Section 5.18: Belden 8259 (RG-58/U type), 8241 (RG-59/U type), 9269 (RG-62A/U type), 9207 (100 Ω twinax, revision 0.535) and 9222 (RG-58A/U-type triax, revision 0.481) technical data sheets, in `refs/cables/`; RG-63 and RG-114 from the tables of everything RF ("What are RG63 coaxial cables?", "What are RG114 coaxial cables?") and Wiremasters (RG114A/U listing), read on 8 November 2026.
- Commercial amplifiers' documents of Section 5.18: Falco Systems WMA-300A/260 user manual (cited above); Trek 2200 series data sheet (ENG-HV-Trek-2200Series-235-01 8.20); Pendulum A400 manual (data sheet revision of 15 February 2019); Tabor 9100A/9200A data sheet; NF HSA42011/42012/42014 specifications (as of 6 November 2024); Berkeley Nucleonics PVX-4140/4141 operation manual (web edition, revision A, read on 8 November 2026); Conoptics product specifications (2009) and M302RM manual (2016); all in `refs/commercial_amplifiers/`, with sources in its README.
- Second-breakdown comparison of Section 5.13, besides the MJE15032/MJE15033 above: onsemi MJE5730/MJE5731/MJE5731A (MJE5730/D Rev. 9), Fairchild (onsemi) TIP47–TIP50 (Rev. 1.1.0) and Toshiba 2SC4793 (10 November 2006), in `refs/datasheets/output_device_survey/bjt/`.

<style>
img.tall { width: 60%; }
div.side { float: right; width: 52%; margin: 0.15em 0 0.8em 1.4em; break-inside: avoid; }
div.side img, div.half img, div.narrow img { width: 100%; margin: 0 0 0.3em 0; }
div.side p, div.half p, div.narrow p { margin: 0.2em 0; }
div.pair { display: flex; justify-content: space-between; align-items: flex-start; break-inside: avoid; }
div.half { width: 48%; }
div.narrow { width: 65%; margin: 0.6em auto; break-inside: avoid; }
img, table, .eqn, h1, h2, h3, h4, div.pair, div.narrow { clear: both; }
</style>
