"""Closed-form numbers quoted in the note (Eqs. 1-6, 19, 31 and 32), printed with their inputs; the
bias and loop numbers of Section 3 come from value_rationale_numbers.py."""
import math

pi = math.pi
f = 2e6          # signal frequency, Hz
Vp = 100.0       # output amplitude, V
Vs = 120.0       # rail voltage, V

print("Eq. 1  SR = 2 pi f Vp =", f"{2*pi*f*Vp/1e6:.1f} V/us")
for C in (100e-12, 300e-12, 1e-9, 10e-9):
    Ip = 2 * pi * f * C * Vp
    P = 2 / pi * Vs * Ip
    print(f"Eq. 2/3  C = {C*1e12:6.0f} pF: Ip = {Ip:6.3f} A, I_rms = {Ip/math.sqrt(2):6.3f} A, "
          f"P_classB = (2/pi) Vs Ip = {P:6.1f} W")

best, th_best = 0.0, 0.0
for k in range(200001):
    th = -pi / 2 + pi * k / 200000
    v = (Vs - Vp * math.sin(th)) * math.cos(th)
    if v > best:
        best, th_best = v, th
Ip300 = 2 * pi * f * 300e-12 * Vp
print(f"Eq. 4  max over theta of (Vs - Vp sin th) cos th = {best:.1f} V = {best/Vs:.3f} Vs, at v = {Vp*math.sin(th_best):.1f} V "
      f"(device sees Vce = {Vs - Vp*math.sin(th_best):.1f} V, current {Ip300*math.cos(th_best):.3f} A); "
      f"peak device power at 300 pF = {best*Ip300:.1f} W")

for R, C in ((200, 300e-12), (47, 300e-12), (200, 1e-9), (47, 1e-9), (47, 10e-9), (200, 10e-9)):
    fc = 1 / (2 * pi * R * C)
    x = 2 * pi * f * R * C
    print(f"Eq. 5  R = {R} ohm, C = {C*1e12:.0f} pF: f_RC = {fc/1e6:.2f} MHz; at 2 MHz {20*math.log10(1/math.sqrt(1+x*x)):.2f} dB, "
          f"{-math.degrees(math.atan(x)):.1f} deg")
print(f"Table 2 note  P(RS) = I_rms^2 RS = {(Ip300**2/2)*47:.2f} W for 300 pF at 2 MHz, RS = 47 ohm")
print(f"Eq. 6  LT1028 in series: SR_out = 15 V/us x 40 = {15*40} V/us; full-power frequency at 100 V = "
      f"{15e6*40/(2*pi*Vp)/1e3:.0f} kHz")
# Eq. 19 with textbook junction voltages (the note uses the simulated drops instead)
It, Rc, Rev, Vbe = 20e-3, 100.0, 33.0, 0.66
print(f"Eq. 19 (VBE 0.66 V, It 20 mA)  design A VAS idle (It/2 Rc - VBE)/Rev = {(It/2*Rc - Vbe)/Rev*1e3:.1f} mA; maximum (It Rc - 0.75)/Rev = "
      f"{(It*Rc - 0.75)/Rev*1e3:.1f} mA; slew at 17 pF node = {(It*Rc-0.75)/Rev/17e-12/1e6:.0f} V/us")
# Eq. 38: piezo damping resistor (van Spengen, application note Part II, p. 6), R_mid ~ 1/(omega_r C0)
for C0, fr in ((300e-12, 3e6), (1e-9, 2e6), (1e-9, 5e6)):
    print(f"Eq. 38  C0 = {C0*1e12:.0f} pF, f_r = {fr/1e6:g} MHz: 1/(2 pi f_r C0) = {1/(2*pi*fr*C0):.0f} ohm")
# Eq. 39: extra driver dissipation from recharging the output transistors' collector-base
# capacitance through the full swing once per cycle
f0, Ccb, Vpp, Vce = 2e6, 45e-12, 200.0, 120.0
print(f"Eq. 39  dP_drv = f Ccb Vpp Vce = {f0*Ccb*Vpp*Vce:.2f} W (simulated rise 2.25 W -> 4.3 W)")
# Section 5.7: SOT-223 temperature rise on 25 x 25 mm and 50 x 50 mm of 2 oz copper
for p_w, r_th, what in ((1.07, 62.5, "input cascode, 25 mm"), (1.07, 41.7, "input cascode, 50 mm"),
                        (2.1, 41.7, "paired driver, 50 mm")):
    print(f"Sec 5.7  {what}: {p_w} W x {r_th} K/W = {p_w*r_th:.0f} K above ambient")
