"""Closed forms used by the geometry (square equivalents of round conductors) and by the checks.

Partial inductance of straight conductors
-----------------------------------------
Two parallel filaments of length l, side by side over the same span and d apart, have the partial
mutual inductance (Neumann's formula, exact)
    M(l, d) = (mu0/4pi) int_0^l int_0^l dx dx' / sqrt((x - x')^2 + d^2)
            = (mu0/2pi) [l asinh(l/d) - sqrt(l^2 + d^2) + d],
since the inner integral is asinh((l - x)/d) + asinh(x/d), and the substitution x -> l - x turns the
outer integral into 2 int_0^l asinh(x/d) dx, whose antiderivative is x asinh(x/d) - sqrt(x^2 + d^2).
A straight conductor carrying a uniform current over its cross-section has as partial self-inductance
the mean of M over pairs of points of the cross-section:
* a rectangle w x t: the offsets u and v of two uniform points along w and along t have the
  densities 2 (w - u)/w^2 and 2 (t - v)/t^2 (the complement of the distribution function of u is the
  area of two corner triangles of the unit square, (1 - u/w)^2), so
      L_rect = int_0^w int_0^t [2 (w - u)/w^2] [2 (t - v)/t^2] M(l, sqrt(u^2 + v^2)) du dv;
* a disc of radius a (a solid round wire): the distance s of two uniform points has the density
      p(s) = (4 s/(pi a^2)) [arccos(s/2a) - (s/2a) sqrt(1 - s^2/4a^2)],  0 < s < 2a,
  which integrates to one (with x = s/2a, (16/pi) int_0^1 x [arccos x - x sqrt(1 - x^2)] dx
  = (16/pi)(pi/8 - pi/16) = 1);
* a thin tube of radius a: two points a difference psi apart in angle are 2 a sin(psi/2) apart, with
  psi uniform on [0, 2 pi], so L_tube = (1/2pi) int_0^2pi M(l, 2 a sin(psi/2)) dpsi.
The integrands are singular only logarithmically, where the distance vanishes; the adaptive
quadrature of scipy integrates them (a distance of 1e-15 mm is added to stay off the singular point).

Microstrip in the quasi-static limit
------------------------------------
E. Hammerstad and O. Jensen, "Accurate models for microstrip computer-aided design", IEEE MTT-S
Int. Microwave Symp. Digest (1980), pp. 407-409.  A strip of zero thickness and width w at height h
over a plane, in air, has the impedance Z01(u) = (eta0/2pi) ln[f(u)/u + sqrt(1 + (2/u)^2)] with
f(u) = 6 + (2pi - 6) exp[-(30.666/u)^0.7528] and u = w/h (stated accuracy 0.01 % for u <= 1, 0.03 %
for u <= 1000).  On a substrate of relative permittivity eps_r the effective permittivity is
eps_eff = (eps_r + 1)/2 + (eps_r - 1)/2 (1 + 10/u)^(-a b) with
a = 1 + ln[(u^4 + (u/52)^2)/(u^4 + 0.432)]/49 + ln[1 + (u/18.1)^3]/18.7 and
b = 0.564 [(eps_r - 0.9)/(eps_r + 3)]^0.053 (stated accuracy 0.2 % for eps_r < 128 and 0.01 <= u <= 100).
A strip of thickness t (tn = t/h) acts as a wider one:
du1 = (tn/pi) ln[1 + 4e/(tn coth^2 sqrt(6.517 u))], dur = (1 + 1/cosh sqrt(eps_r - 1)) du1/2,
Z0 = Z01(u + dur)/sqrt(eps_eff(u + dur)) and eps_eff(t) = eps_eff(u + dur) [Z01(u + du1)/Z01(u + dur)]^2.
In air the line has L' = Z0/c and C' = 1/(c Z0); on the substrate C' = eps_eff/(c Z0,air).  h is the
dielectric's thickness, from the strip's lower face to the plane's upper face.
"""
from __future__ import annotations

import math
from functools import lru_cache

MU0_2PI = 0.2                    # nH/mm
C0 = 299792458.0                 # m/s
ETA0 = 376.730313668             # ohm


def m_filaments(l: float, d: float) -> float:
    """Neumann's formula, nH for lengths in mm."""
    return MU0_2PI * (l * math.asinh(l / d) - math.hypot(l, d) + d)


@lru_cache(maxsize=None)
def l_rect(l: float, w: float, t: float) -> float:
    """Partial self-inductance (nH) of a bar w x t and length l with uniform current."""
    from scipy.integrate import dblquad
    f = lambda v, u: (2 * (w - u) / w ** 2) * (2 * (t - v) / t ** 2) * m_filaments(l, math.hypot(u, v) + 1e-15)
    val, _ = dblquad(f, 0.0, w, 0.0, t, epsabs=1e-13, epsrel=1e-11)
    return val


@lru_cache(maxsize=None)
def l_disc(l: float, a: float) -> float:
    """Partial self-inductance (nH) of a solid round wire of radius a and length l, uniform current."""
    from scipy.integrate import quad

    def dens(s):
        x = s / (2 * a)
        return 4 * s / (math.pi * a * a) * (math.acos(min(x, 1.0)) - x * math.sqrt(max(0.0, 1 - x * x)))

    val, _ = quad(lambda s: dens(s) * m_filaments(l, s + 1e-15), 0.0, 2 * a, limit=400, epsabs=1e-13, epsrel=1e-11)
    return val


@lru_cache(maxsize=None)
def l_tube(l: float, a: float) -> float:
    """Partial self-inductance (nH) of a thin tube of radius a and length l, uniform current."""
    from scipy.integrate import quad
    val, _ = quad(lambda p: m_filaments(l, 2 * a * math.sin(p / 2) + 1e-15) / (2 * math.pi), 0.0, 2 * math.pi,
                  limit=400, epsabs=1e-13, epsrel=1e-11)
    return val


def square_matching(l: float, target: float, s0: float) -> float:
    """The side s of a square bar of length l whose partial self-inductance (uniform current) equals
    ``target`` (nH), found by the secant method from s0; L falls as s grows, smoothly."""
    s1 = s0 * 1.05
    f0, f1 = l_rect(l, s0, s0) - target, l_rect(l, s1, s1) - target
    for _ in range(40):
        if abs(f1) < 1e-12 * abs(target) or f1 == f0:
            break
        s0, s1, f0 = s1, s1 - f1 * (s1 - s0) / (f1 - f0), f1
        f1 = l_rect(l, s1, s1) - target
    return s1


def hj_z01(u: float) -> float:
    f = 6 + (2 * math.pi - 6) * math.exp(-(30.666 / u) ** 0.7528)
    return ETA0 / (2 * math.pi) * math.log(f / u + math.sqrt(1 + (2 / u) ** 2))


def hj_eeff0(u: float, er: float) -> float:
    a = 1 + math.log((u ** 4 + (u / 52) ** 2) / (u ** 4 + 0.432)) / 49 + math.log(1 + (u / 18.1) ** 3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    return (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)


def microstrip(w: float, t: float, h: float, er: float = 1.0) -> dict:
    """Hammerstad and Jensen (module docstring): Z0 in air, eps_eff, L' (nH/mm, air) and C' (pF/mm,
    in air and on the substrate)."""
    u, tn = w / h, t / h
    du1 = tn / math.pi * math.log(1 + 4 * math.e / (tn / math.tanh(math.sqrt(6.517 * u)) ** 2))
    dur = 0.5 * (1 + 1 / math.cosh(math.sqrt(max(er - 1, 0.0)))) * du1
    z_air = hj_z01(u + du1)
    eeff = hj_eeff0(u + dur, er) * (hj_z01(u + du1) / hj_z01(u + dur)) ** 2
    return dict(z_air=z_air, eps_eff=eeff, L=z_air / C0 * 1e6, C_air=1 / (C0 * z_air) * 1e9,
                C=eeff / (C0 * z_air) * 1e9)
