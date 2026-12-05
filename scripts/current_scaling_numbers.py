"""Closed-form numbers for ways to raise the output current of the +-100 V, 2 MHz amplifier.
Pure arithmetic, no simulation."""
import math

pi = math.pi
f, Vp, h = 2e6, 100.0, 20.0          # signal frequency, amplitude, headroom to the rail (V)
Vs = Vp + h                           # +-120 V rails, as in the designs

print("1. Load current and class-B dissipation, Ip = 2 pi f C Vp, P = (2/pi) Vs Ip")
for C in (300e-12, 1e-9, 3e-9, 10e-9):
    Ip = 2 * pi * f * C * Vp
    print(f"   C = {C*1e9:5.2f} nF: Ip = {Ip:6.2f} A, P_B = {2/pi*Vs*Ip:7.1f} W")

print("2. Stepwise (multilevel) rails: energy per cycle = 4 Vp C (D/2 + h) for band width D")
C = 1e-9
for D, name in ((2 * Vp, "one band (class B)"), (Vp, "two bands"), (Vp / 2, "four bands"), (Vp / 4, "eight bands")):
    P = 4 * Vp * C * (D / 2 + h) * f
    print(f"   {name:20s} D = {D:5.1f} V: P = {P:6.1f} W into 1 nF  (factor {4*Vp*C*(Vp+h)*f/P:4.2f})")

print("3. Peak device stress, single-ended vs bridge (each half drives +-50 V on +-60 V rails)")
def pmax(Vs_, Vp_, Ip_):
    best, th_b = 0.0, 0.0
    for k in range(200001):
        th = -pi / 2 + pi * k / 200000
        p = (Vs_ - Vp_ * math.sin(th)) * Ip_ * math.cos(th)
        if p > best:
            best, th_b = p, th
    return best, Vs_ - Vp_ * math.sin(th_b), Ip_ * math.cos(th_b)
for C in (300e-12, 1e-9):
    Ip = 2 * pi * f * C * Vp
    p1, v1, i1 = pmax(120, 100, Ip)
    p2, v2, i2 = pmax(60, 50, Ip)
    print(f"   C = {C*1e9:4.2f} nF: single-ended {p1:5.1f} W at {v1:5.1f} V/{i1:4.2f} A; "
          f"bridge, per half {p2:5.1f} W at {v2:5.1f} V/{i2:4.2f} A")
# MJE15034 DC SOA read off Fig. 2 (log-log line from (50 V, 1.0 A) to (210 V, 0.04 A))
slope = math.log(0.04 / 1.0) / math.log(210 / 50)
for v in (83, 100, 167):
    print(f"   MJE15034 DC SOA at {v} V ~ {1.0 * (v / 50) ** slope:.3f} A (read-off line, slope {slope:.2f})")

print("4. N complete amplifiers in parallel, each with its own 47-ohm resistor, 1 nF load")
for N in (1, 2, 3, 4):
    R = 47 / N
    Ip = 2 * pi * f * 1e-9 * Vp
    fRC = 1 / (2 * pi * R * 1e-9)
    print(f"   N = {N}: combined {R:5.1f} ohm, f_RC = {fRC/1e6:5.2f} MHz, per-module peak {Ip/N:4.2f} A")
print(f"   circulating current from a 0.1 % gain mismatch at 100 V: {0.1/47*1e3:.1f} mA; "
      f"from 1 degree of phase mismatch at 2 MHz: {100*math.radians(1)/47*1e3:.0f} mA")

print("5. Output-transistor base current at the peak, MJE15034 h_FE minimum (data sheet p. 2)")
for I, hfe in ((0.5, 100), (1.0, 50), (2.0, 10)):
    print(f"   I = {I} A, h_FE >= {hfe}: base current up to {I/hfe*1e3:.0f} mA")

print("6. Cable inductance resonating with the load: f = 1/(2 pi sqrt(L C))")
for L, name in ((250e-9, "1 m RG-58 (250 nH)"), (33e-9, "1 m flat foil cable (33 nH)")):
    for C in (1e-9, 10e-9):
        print(f"   {name}, {C*1e9:.0f} nF: {1/(2*pi*math.sqrt(L*C))/1e6:5.1f} MHz")

print("7. Driver dissipation of Eq. (39) scales with the number of output pairs N")
for N in (1, 2, 4):
    print(f"   N = {N}: f Ccb Vpp Vce = {N*2e6*45e-12*200*120:4.1f} W per driver side")
