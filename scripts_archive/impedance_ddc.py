"""Measuring a load's impedance with a function generator and a two-channel oscilloscope, by digital
down-conversion of the records (Section 5.18, "Measuring a load's impedance with an oscilloscope").

Set-up: the generator drives the load Z through a known resistor R.  Channel 1 records the voltage on the
generator's side of R, channel 2 the voltage across the load.  At the drive frequency f, with complex amplitudes
V1 and V2 from Eq. (P2),

    Z = R V2 / (V1 - V2)                                                      Eq. (P1)
    V = 2 / sum(w) * sum_n w[n] v[n] exp(-j omega t_n)                         Eq. (P2)

Noise of one-sided density S (V^2/Hz) near f in a channel gives V a complex error of rms

    sigma_c = sqrt(2 kappa S / T)                                             Eq. (P3)

with T the record's duration and kappa = N sum(w^2) / sum(w)^2 the window's noise-bandwidth factor (1.5 for Hann),
and through Eq. (P1) the relative error

    sigma_Z / |Z| = |R + Z| / R * sqrt((sigma_c1/|V1|)^2 + (sigma_c2/|V2|)^2)  Eq. (P4)

Modes:
  check   plain checks, one at a time, printing value, reference, error and tolerance: Eq. (P2) on a clean
          record; Eq. (P1) on clean records of the illustrative piezo; Eq. (P3) and Eq. (P4) against the scatter
          of 400 noisy records at three frequencies.
  numbers the values used in the note's text and table (the illustrative piezo of Table 38, R = 100 ohm and 1 kohm).
  figure  fig32_impedance_measurement: (a) |Z| of the illustrative piezo with the two resistors; (b) the relative
          error of |Z| against frequency, from noise (Eq. (P4)) and from a 0.1 % gain mismatch between the channels.

Example noise of the scope (a condition, not a measured value): 1 mV rms over 200 MHz at the range used, white.
Replace it by the scope's own noise, recorded with the input shorted at that range.

Usage: python impedance_ddc.py [check] [numbers] [figure]
"""
import math
import sys

import numpy as np

import general_load_sim as G

SIG_SCOPE, B_SCOPE = 1e-3, 200e6        # example: rms noise and its bandwidth at the range used
T_REC, KAPPA_HANN = 10e-3, 1.5          # record length used in the text; Hann noise-bandwidth factor
V1_AMP = 1.0                            # amplitude at channel 1
K_B, T_K = 1.380649e-23, 300.0


def z_piezo(f):
    """The illustrative piezo of Table 38 (Eq. (102))."""
    w = 2 * np.pi * np.asarray(f, dtype=float)
    zm = G.R_M + 1j * w * G.L_M + 1 / (1j * w * G.C_M)
    return 1 / (1j * w * G.C_0 + 1 / zm)


def ddc(v, fs, f0, window="hann"):
    """Eq. (P2): complex amplitude of the f0 component of the record v sampled at fs."""
    n = np.arange(len(v))
    w = np.hanning(len(v)) if window == "hann" else np.ones(len(v))
    return 2 * np.sum(w * v * np.exp(-2j * np.pi * f0 * n / fs)) / np.sum(w)


def impedance(v1, v2, fs, f0, r):
    """Eq. (P1) from two records."""
    a1, a2 = ddc(v1, fs, f0), ddc(v2, fs, f0)
    return r * a2 / (a1 - a2)


def sigma_c(s, t=T_REC, kappa=KAPPA_HANN):
    """Eq. (P3)."""
    return math.sqrt(2 * kappa * s / t)


def rel_error(z, r, e1, e2):
    """Eq. (P4) with e1 = sigma_c1/|V1| and e2 = sigma_c2/|V2|."""
    return np.abs(r + z) / r * np.sqrt(e1 ** 2 + e2 ** 2)


def records(f0, r, fs, n, sigma, rng, phase=0.3):
    """Two records of the illustrative piezo behind r, with white noise of rms sigma per sample."""
    t = np.arange(n) / fs
    z = complex(z_piezo(f0))
    h = z / (r + z)
    v1 = V1_AMP * np.cos(2 * np.pi * f0 * t + phase)
    v2 = abs(h) * V1_AMP * np.cos(2 * np.pi * f0 * t + phase + np.angle(h))
    return v1 + sigma * rng.standard_normal(n), v2 + sigma * rng.standard_normal(n), z


def check(name, value, reference, tol):
    err = abs(value - reference) / abs(reference)
    status = "PASS" if err <= tol else "FAIL"
    print(f"{status}  {name}: value {value:.6g}, reference {reference:.6g}, relative error {err:.3g}, tolerance {tol:g}",
          flush=True)
    return err <= tol


def run_checks():
    rng = np.random.default_rng(1)
    fs, n = 50e6, 50_000                      # 1 ms records at 50 MS/s; f0 not a whole number of periods
    ok = []
    # Eq. (P2) on a clean sine of known amplitude and phase
    t = np.arange(n) / fs
    a = ddc(0.7 * np.cos(2 * np.pi * 1.234567e6 * t + 0.4), fs, 1.234567e6)
    ok.append(check("Eq. (P2) amplitude, clean sine", abs(a), 0.7, 1e-4))
    ok.append(check("Eq. (P2) phase, clean sine (rad)", np.angle(a), 0.4, 1e-4))
    # Eq. (P1) on clean records
    for f0 in (1.0e5, 2.0e6, 2.1e6):
        v1, v2, z = records(f0, 100.0, fs, n, 0.0, rng)
        ok.append(check(f"Eq. (P1) |Z| at {f0/1e6:g} MHz, clean", abs(impedance(v1, v2, fs, f0, 100.0)), abs(z), 1e-4))
    # Eqs. (P3) and (P4) against the scatter of noisy records
    sigma = 1e-3                               # rms per sample over fs/2
    s = sigma ** 2 / (fs / 2)
    sc = sigma_c(s, t=n / fs)
    for f0 in (1.0e5, 2.0e6, 2.1e6):
        zs, z = [], None
        for _ in range(400):
            v1, v2, z = records(f0, 100.0, fs, n, sigma, rng)
            zs.append(impedance(v1, v2, fs, f0, 100.0))
        zs = np.array(zs)
        scatter = np.sqrt(np.mean(np.abs(zs - z) ** 2)) / abs(z)
        h = abs(z / (100.0 + z))
        pred = float(rel_error(z, 100.0, sc / V1_AMP, sc / (h * V1_AMP)))
        ok.append(check(f"Eq. (P4) rms relative error of Z at {f0/1e6:g} MHz (400 records)", scatter, pred, 0.12))
    print(f"{sum(ok)} of {len(ok)} checks passed")


def numbers():
    s = SIG_SCOPE ** 2 / B_SCOPE
    sc = sigma_c(s)
    print(f"scope example: {SIG_SCOPE*1e3:g} mV rms over {B_SCOPE/1e6:g} MHz -> sqrt(S) = {math.sqrt(s)*1e9:.1f} nV/rtHz; "
          f"T = {T_REC*1e3:g} ms, Hann: sigma_c = {sc*1e6:.2f} uV; with a 10:1 probe {sc*10*1e6:.1f} uV")
    for name, r in (("R = 100 ohm", 100.0), ("the piezo's R_m", G.R_M), ("the generator's 50 ohm", 50.0)):
        sj = 4 * K_B * T_K * r
        print(f"Johnson noise of {name}: {math.sqrt(sj)*1e9:.2f} nV/rtHz -> sigma_c {sigma_c(sj)*1e9:.1f} nV")
    for sig_t in (1e-12,):
        vj = 2 * np.pi * 2e6 * V1_AMP * sig_t / math.sqrt(2)
        sjit = vj ** 2 / (1e9 / 2)
        print(f"sample-clock jitter {sig_t*1e12:g} ps at 2 MHz, 1 V, white over 500 MHz: {vj*1e6:.1f} uV rms -> "
              f"sigma_c {sigma_c(sjit)*1e9:.3f} nV")
    for r in (100.0, 1000.0):
        for f in (1e5, 1e6, 2e6, G.F_S * math.sqrt(1 + G.C_M / G.C_0), 1e7):
            z = complex(z_piezo(f))
            h = abs(z / (r + z))
            e = float(rel_error(z, r, sc / V1_AMP, sc / (h * V1_AMP)))
            print(f"R = {r:g} ohm, {f/1e6:6.3f} MHz: |Z| = {abs(z):7.1f} ohm, |R+Z|/R = {abs(r+z)/r:6.2f}, |V2/V1| = {h:.3f}, "
                  f"noise {e:.2e}, 0.1 % channel mismatch {1e-3*abs(r+z)/r:.2e}")
    for f in (1e5, 2e6, G.F_S * math.sqrt(1 + G.C_M / G.C_0)):
        z = complex(z_piezo(f))
        yc = 2 * np.pi * f * 15e-12
        print(f"15 pF of channel 2 at {f/1e6:.3f} MHz: |Y_in|/|Y_L| = {yc*abs(z):.3f}")


def figure():
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedFormatter, FixedLocator, NullFormatter
    import make_figures as MF

    MF.style()
    C = MF.COLORS
    f = np.logspace(5, 7, 2000)
    z = z_piezo(f)
    sc = sigma_c(SIG_SCOPE ** 2 / B_SCOPE)
    fig, (a, b) = plt.subplots(1, 2, figsize=(6.5, 2.7), constrained_layout=True)
    a.loglog(f / 1e6, np.abs(z), color=C["teal_accent"], lw=1.5, label="illustrative piezo, $|Z|$")
    for r, col, lab in ((100.0, C["primary"], "100 Ω"), (1000.0, C["warm_accent"], "1 kΩ")):
        a.axhline(r, color=col, lw=1.0, ls=MF.DASH)
        a.text(0.105, r * 1.12, f"$R$ = {lab}", color=col, ha="left", va="bottom")
    a.set_xlim(0.1, 10)
    a.set_ylim(20, 2e4)
    a.set_xlabel("Frequency (MHz)")
    a.set_ylabel(r"$|Z|$ (Ω)")
    a.legend(loc="upper right", frameon=False)
    for r, col in ((100.0, C["primary"]), (1000.0, C["warm_accent"])):
        h = np.abs(z / (r + z))
        b.loglog(f / 1e6, rel_error(z, r, sc / V1_AMP, sc / (h * V1_AMP)), color=col, lw=1.5)
        b.loglog(f / 1e6, 1e-3 * np.abs(r + z) / r, color=col, lw=1.5, ls=(0, (1.5, 1.5)))
    b.plot([], [], color=C["neutral"], lw=1.5, label="noise, Eq. (P4)")
    b.plot([], [], color=C["neutral"], lw=1.5, ls=(0, (1.5, 1.5)), label="0.1 % channel mismatch")
    b.text(0.13, 8e-2, "$R$ = 100 Ω", color=C["primary"], ha="left", va="bottom")
    b.text(0.13, 1.4e-3, "$R$ = 1 kΩ", color=C["warm_accent"], ha="left", va="top")
    b.set_xlim(0.1, 10)
    b.set_ylim(1e-6, 0.4)
    b.set_xlabel("Frequency (MHz)")
    b.set_ylabel(r"Relative error of $|Z|$")
    b.legend(loc="upper right", frameon=False, handlelength=1.8)
    for ax in (a, b):
        ax.xaxis.set_major_locator(FixedLocator([0.1, 0.3, 1, 3, 10]))
        ax.xaxis.set_major_formatter(FixedFormatter(["0.1", "0.3", "1", "3", "10"]))
        ax.xaxis.set_minor_formatter(NullFormatter())
    a.text(0.03, 0.03, "(a)", transform=a.transAxes, ha="left", va="bottom")
    b.text(0.03, 0.03, "(b)", transform=b.transAxes, ha="left", va="bottom")
    MF.export(fig, "fig32_impedance_measurement")
    print("fig32 done")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    modes = sys.argv[1:] or ["check", "numbers"]
    if "check" in modes:
        run_checks()
    if "numbers" in modes:
        numbers()
    if "figure" in modes:
        figure()
