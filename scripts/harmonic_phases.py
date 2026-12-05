"""Phase of the third harmonic against the fundamental for the full-power 2 MHz runs into
300 pF of Table 14 (Section 5.10), read from the saved waveforms of distortion_trace.py and of
design A's perf.py run.  No simulation is run.

For the stored output voltage over its last ten periods, the discrete Fourier transform gives
the complex amplitudes X1 (2 MHz) and X3 (6 MHz).  The phase printed is arg(X3) - 3 arg(X1),
wrapped to (-180, 180] degrees: it does not depend on where the record starts.  With the
transform's cosine reference, a third harmonic that flattens the peaks of v = V sin(wt),
v = V sin(wt) + a sin(3wt) with a > 0, gives 180 degrees, and one that sharpens them gives
0 degrees; the loop rotates both by the same angle, so the two kinds of term stay opposite.
H3 in dBc is printed as a check against distortion_trace.py.

Usage: python harmonic_phases.py
"""
import math
import sys

import numpy as np

import hvamp_sim as H

F0 = 2e6
CASES = [
    ("C1, cascodes replaced by junctions", "opc1_trace_ideal_all_nlc_mje15034"),
    ("C1, cascodes' capacitance fixed", "opc1_trace_ideal_all_mje15034"),
    ("C2, cascodes' capacitance fixed", "opc2_trace_csc_linear_mje15034"),
    ("C2 with junction capacitors on an exact cascode", "opc2_trace_csc_junction_mje15034"),
    ("C2 as designed", "opc2_trace_real_mje15034"),
    ("Design A", "vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.742k_ilim1.0_mje15034"),
    ("C2 with 316 and 113 ohm", "opc2_trace_linear_vas_mje15034"),
    ("C1 as designed", "opc1_trace_real_mje15034"),
]


# Section 6.2: second and third harmonics of designs A and C2 with each output pair (the saved
# runs of mosfet_output_stage.py 'large' and of Table 13), without load and into 300 pF
PAIR_CASES = [
    ("A, bipolar", "vfa_rs47_rt66.5_rc100.0_re100.0_cc3p_rb12.742k_ilim1.0_mje15034"),
    ("A, FDP5N50NZ", "vfa_mos_fdp_fqp3p50_fdp5n50nz"),
    ("A, FQP5N50C", "vfa_mos_fqp_fqp3p50_fqp5n50c"),
    ("C2, bipolar", "opc2_mje15034"),
    ("C2, FDP5N50NZ", "opc2_mos_fdp_fqp3p50_fdp5n50nz"),
    ("C2, FQP5N50C", "opc2_mos_fqp_fqp3p50_fqp5n50c"),
]


def harmonics(path):
    """Complex amplitudes X1, X2, X3 of the output voltage over the record's last ten periods."""
    d = H.cols(path)
    t, v = d[:, 0], d[:, 1]
    dt = float(np.median(np.diff(t)))
    n = 10 * int(round(1 / (F0 * dt)))
    if len(t) < n:
        raise SystemExit(f"{path}: only {len(t)} points, {n} needed")
    tt, vv = t[-n:], v[-n:]
    w = 2 * math.pi * F0
    return [2 / n * np.sum(vv * np.exp(-1j * k * w * tt)) for k in (1, 2, 3)], dt


def phases(path):
    (x1, _, x3), dt = harmonics(path)
    ph = math.degrees(np.angle(x3) - 3 * np.angle(x1))
    ph = (ph + 180) % 360 - 180
    if ph == -180:
        ph = 180.0
    return abs(x1), 20 * math.log10(abs(x3) / abs(x1)), ph, dt


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(f"{'case':50s} {'V1 (V)':>8s} {'H3 (dBc)':>9s} {'phase (deg)':>12s}")
    for label, folder in CASES:
        p = H.RUNS / "sine" / folder / "cl300p_2MHz" / "sine.txt"
        v1, h3, ph, dt = phases(p)
        print(f"{label:50s} {v1:8.2f} {h3:9.1f} {ph:12.0f}   (step {dt*1e9:.1f} ns)")
    print("\nSection 6.2, 2 MHz full power: H2 / H3 in dBc, without load and into 300 pF")
    for label, folder in PAIR_CASES:
        row = []
        for cl in ("cl0p_2MHz", "cl300p_2MHz"):
            (x1, x2, x3), _ = harmonics(H.RUNS / "sine" / folder / cl / "sine.txt")
            row.append(f"{20 * math.log10(abs(x2) / abs(x1)):6.1f} / {20 * math.log10(abs(x3) / abs(x1)):6.1f}")
        print(f"   {label:16s} no load {row[0]}    300 pF {row[1]}")


if __name__ == "__main__":
    main()
