"""Back-of-envelope numbers for a 2 MHz, ~100 V linear amplifier driving capacitive loads.

Every quantity is printed with the equation used, so the numbers in the answer can be checked.
No simulation; closed-form arithmetic only.
"""
import math

pi = math.pi
f = 2e6  # signal frequency, Hz

print("=== Eq. (1): full-power slew rate SR = 2*pi*f*Vp ===")
for Vp in (50, 65, 100, 130):
    SR = 2 * pi * f * Vp
    print(f"Vp = {Vp:5.0f} V  ->  SR = {SR/1e6:7.1f} V/us")

print()
print("=== Eq. (2): peak load current Ip = 2*pi*f*C*Vp, Vp = 50 V, f = 2 MHz ===")
print("=== Eq. (3): class-B dissipation into a pure capacitor P = (2/pi)*Vs*Ip, Vs = 60 V ===")
print("=== Eq. (4): peak instantaneous power in one output device, max over theta of (Vs - Vp sin th) Ip cos th ===")
Vp, Vs = 50.0, 60.0
for C in (100e-12, 330e-12, 1e-9, 3.3e-9, 10e-9, 100e-9):
    Ip = 2 * pi * f * C * Vp
    P = 2 / pi * Vs * Ip
    # peak instantaneous device power, scan theta over the half cycle in which the upper device conducts
    best = 0.0
    best_th = 0.0
    n = 20000
    for k in range(n + 1):
        th = -pi / 2 + pi * k / n
        p = (Vs - Vp * math.sin(th)) * Ip * math.cos(th)
        if p > best:
            best, best_th = p, th
    Q = 0.5 * Vp * Ip  # reactive power, VAR
    print(f"C = {C*1e9:7.3f} nF: Ip = {Ip:7.3f} A, I_rms = {Ip/math.sqrt(2):6.3f} A, "
          f"reactive Q = {Q:7.1f} VAR, P_diss(class B) = {P:7.1f} W, "
          f"peak device power = {best:6.1f} W at v = {Vp*math.sin(best_th):6.1f} V, Vce = {Vs - Vp*math.sin(best_th):5.1f} V")

print()
print("=== ratio of peak device power to Vs*Ip (independent of C) ===")
best = 0
for k in range(20001):
    th = -pi / 2 + pi * k / 20000
    best = max(best, (Vs - Vp * math.sin(th)) * math.cos(th))
print(f"max (Vs - Vp sin th) cos th / Vs = {best/Vs:.3f}")

print()
print("=== quiescent dissipation 2*Vs*Iq ===")
for Iq in (0.02, 0.05, 0.1):
    print(f"Iq = {Iq*1e3:4.0f} mA -> {2*Vs*Iq:5.1f} W")

print()
print("=== largest C at full power (Vp = 50 V, 2 MHz) for a given peak current, C = I/(2 pi f Vp) ===")
for I in (0.3, 0.42, 1.0, 2.0):
    print(f"I_peak = {I:4.2f} A -> C_max = {I/(2*pi*f*Vp)*1e12:7.0f} pF")

print()
print("=== Commercial amplifier check: Rout ~ 200 ohm (manual), f3dB = 1/(2 pi R C) ===")
for C in (100e-12, 1e-9, 10e-9, 100e-9, 1e-6, 10e-6):
    print(f"C = {C*1e9:9.1f} nF -> f3dB = {1/(2*pi*200*C):12.0f} Hz")
print("Commercial amplifier: largest C at full swing and 2 MHz with 300 mA (taken as peak) and Vp = 130 V:",
      f"{0.3/(2*pi*f*130)*1e12:.0f} pF; full-power frequency at 1400 V/us and 130 V: {1400e6/(2*pi*130)/1e6:.2f} MHz")
print("Commercial amplifier, 300 mA, 1400 V/us -> C at which current limit equals slew limit: ", f"{0.3/1400e6*1e12:.0f} pF")

print()
print("=== Eq. (5): VAS slew SR = I/C_node -> I needed ===")
for SR in (630e6, 1000e6, 1400e6):
    for Cn in (5e-12, 10e-12, 20e-12):
        print(f"SR = {SR/1e6:5.0f} V/us, C_node = {Cn*1e12:3.0f} pF -> I = {SR*Cn*1e3:5.1f} mA")

print()
print("=== Eq. (6): emitter-follower output inductance L = Rs/omega_T and resonance with C_L ===")
for Rs, fT in ((1000, 30e6), (100, 30e6), (10, 30e6), (1000, 100e6)):
    L = Rs / (2 * pi * fT)
    for C in (100e-12, 1e-9, 10e-9):
        fr = 1 / (2 * pi * math.sqrt(L * C))
        print(f"Rs = {Rs:5.0f} ohm, fT = {fT/1e6:4.0f} MHz -> L = {L*1e9:8.1f} nH; C = {C*1e9:5.1f} nF -> f_res = {fr/1e6:7.2f} MHz")

print()
print("=== Eq. (7): series output resistor: f_RC = 1/(2 pi R C); power in R at full drive I_rms^2 R ===")
for C in (330e-12, 1e-9, 3.3e-9):
    for fRC in (10e6, 5e6):
        R = 1 / (2 * pi * fRC * C)
        Ip = 2 * pi * f * C * Vp
        print(f"C = {C*1e9:4.2f} nF, f_RC = {fRC/1e6:4.1f} MHz -> R = {R:6.1f} ohm, P_R = {(Ip**2/2)*R:5.2f} W, "
              f"extra drive amplitude needed at 2 MHz = {Vp*math.sqrt(1+(2*pi*f*R*C)**2)-Vp:5.2f} V")

print()
print("=== Eq. (8): piezo damping resistor R_mid = 2 sqrt(Cm Lm/(C0 (4 C0 + Cm))) ~ 2/(omega_r C0 sqrt(4+k)), k = Cm/C0 ===")
for C0, fr, k in ((1e-9, 2e6, 0.1), (1e-9, 5e6, 0.1), (10e-9, 2e6, 0.1), (0.5e-6, 16e3, 0.2)):
    wr = 2 * pi * fr
    Cm = k * C0
    Lm = 1 / (wr**2 * Cm)
    R = 2 * math.sqrt(Cm * Lm / (C0 * (4 * C0 + Cm)))
    print(f"C0 = {C0*1e9:7.1f} nF, f_r = {fr/1e3:7.0f} kHz, k = {k}: R_mid = {R:6.1f} ohm (1/(w C0) = {1/(wr*C0):6.1f} ohm)")

print()
print("=== Eq. (9): composite loop; op-amp slew sets the minimum gain of the HV stage ===")
for SRout, SRop in ((1400e6, 15e6), (1400e6, 11e6), (628e6, 15e6), (2000e6, 15e6)):
    print(f"SR_out = {SRout/1e6:5.0f} V/us, SR_opamp = {SRop/1e6:4.0f} V/us -> G_hv >= {SRout/SRop:5.1f}")
for G in (40, 50, 20):
    print(f"LT1028 at 15 V/us in front of a x{G} stage limits SR_out to {15*G} V/us")
