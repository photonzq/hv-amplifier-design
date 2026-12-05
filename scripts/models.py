"""Model preparation for the high-voltage amplifier prototypes.

Writes ngspice-ready model files into sim/models/_lib/ (vendor models are kept local and
are not for redistribution):
  lv_models.lib   2N3904 / 2N3906 cards from LTspice's standard.bjt (LTspice-only fields
                  Vceo, Icrating and mfg removed), used for the low-voltage input transistors
  PMBTA42.txt, PMBTA92.txt
                  Nexperia 300-V subcircuit models (pins C, B, E); each copy prefixes the
                  file's internal model names, which the files share
  behavioral.lib  a first-order op-amp macromodel with slew limiting (see OPBEH below)
  onsemi_bjt.lib, diodes_bjt.lib, ti_opamps.lib, onsemi_mos.lib
                  the vendor models described next to the functions that write them
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # the note's folder
MODELS = ROOT / "sim" / "models"
LIB = MODELS / "_lib"
LTSPICE_BJT = Path.home() / "AppData" / "Local" / "LTspice" / "lib" / "cmp" / "standard.bjt"
NEXPERIA = ("PMBTA42", "PMBTA92")

# First-order op-amp macromodel: the differential input drives a tanh-limited current
# into C1, so the gain-bandwidth product is GM/(2 pi C1) and the slew rate IMAX/C1;
# R1 sets the DC gain.  The output is clamped 1.5 V inside the supplies.
OPBEH = """
* first-order op amp with slew limiting: GBW = gm/(2 pi C1), SR = Imax/C1
.subckt OPBEH inp inn out vcc vee params: GBW=75meg SR=15e6 AOL=3e7 ROUT=10
.param C1V=1n
.param IMAX={SR*C1V}
.param GMV={2*3.14159265*GBW*C1V}
BI 0 n1 I={IMAX*tanh(GMV*(V(inp)-V(inn))/IMAX)}
C1 n1 0 {C1V}
R1 n1 0 {AOL/GMV}
BO no 0 V={min(max(V(n1), V(vee)+1.5), V(vcc)-1.5)}
RO no out {ROUT}
.ends
"""


# onsemi / Fairchild cards (sim/models/onsemi, as downloaded) wrapped as subcircuits with
# pins C B E.  The KSA1381 card's CJC (1.147 pF at zero bias) gives 0.30 pF at 30 V, a
# tenth of the data sheet's typical C_ob of 3.1 pF at V_CB = -30 V (onsemi KSA1381 data
# sheet, p. 2); the copy scales CJC to 11.7 pF, which gives 3.1 pF at 30 V with the card's
# own VJC and MJC.  The KSC3503 card gives 2.6 pF at 30 V, as its data sheet (p. 2).
ONSEMI = {  # wrapper name: (file, model name in the file)
    "KSC3503": ("KSC3503DS_onsemi.lib", "KSC3503DS"),
    "KSA1381": ("KSA1381_onsemi.lib", "KSA1381"),
    "MJE15034": ("MJE15034_onsemi.lib", "Qmje15034"),
    "MJE15035": ("MJE15035_onsemi.lib", "Qmje15035"),
    "MJE15032": ("MJE15032_onsemi.lib", "Qmje15032"),
    "MJE15033": ("MJE15033_onsemi.lib", "Qmje15033"),
}


def _onsemi_lib() -> str:
    out = ["* onsemi / Fairchild transistor cards wrapped as subcircuits (pins C B E);",
           "* KSA1381 CJC scaled from 1.147 pF to 11.7 pF (see models.py)"]
    for wrap, (fname, mname) in ONSEMI.items():
        lines = (MODELS / "onsemi" / fname).read_text(encoding="latin-1").splitlines()
        card = []
        on = False
        for ln in lines:
            if ln.upper().startswith(".MODEL"):
                on = True
                card.append(ln)
                continue
            if on and ln.startswith("+"):
                card.append(ln)
            elif on and card:
                on = False
        text = "\n".join(card)
        text = re.sub(r"(?i)^\.model\s+\S+", f".MODEL {wrap}_M", text)
        if wrap == "KSA1381":
            text = re.sub(r"(?i)CJC\s*=\s*1\.147E-12", "CJC = 11.7E-12", text)
            assert "11.7E-12" in text
        out += [f".subckt {wrap} c b e", f"Q1 c b e {wrap}_M", text, ".ends"]
        if wrap in MIRRORED:
            # for diagnosis only: a PNP with the NPN's own card, the exact mirror image of
            # the NPN (h2_trace.py), named <wrap>M
            mtext, n = re.subn(r"(?i)^\.MODEL\s+\S+\s+NPN", f".MODEL {wrap}M_M PNP", text)
            assert n == 1, wrap
            out += [f".subckt {wrap}M c b e", f"Q1 c b e {wrap}M_M", mtext, ".ends"]
    return "\n".join(out) + "\n"


# NPN cards that also get a mirrored PNP copy, for the symmetry checks of h2_trace.py
MIRRORED = ("MJE15034", "KSC3503")


# Diodes Inc. (Zetex) cards for the in-production 400 V SOT-223 pair FZT458 (NPN) and
# FZT558 (PNP), sim/models/diodes/ as downloaded, wrapped as subcircuits with pins C B E.
# The cards use the quasi-saturation extension (QUASIMOD, RCO, GAMMA).
DIODES = {"FZT458": "FZT458.spice.txt", "FZT558": "FZT558.spice.txt"}


def _diodes_lib() -> str:
    out = ["* Diodes Inc. (Zetex) FZT458 / FZT558 cards wrapped as subcircuits (pins C B E)"]
    for wrap, fname in DIODES.items():
        lines = (MODELS / "diodes" / fname).read_text(encoding="latin-1").replace("\r", "").splitlines()
        card, on = [], False
        for ln in lines:
            s = ln.strip()
            if s.upper().startswith(".MODEL"):
                on = True
                card.append(s)
            elif on and s.startswith("+"):
                card.append(s)
            elif on and card:
                on = False
        text = "\n".join(card)
        text = re.sub(r"(?i)^\.model\s+\S+", f".MODEL {wrap}_M", text)
        out += [f".subckt {wrap} c b e", f"Q1 c b e {wrap}_M", text, ".ends"]
    return "\n".join(out) + "\n"


# Texas Instruments op-amp macromodels (sim/models/ti/<part>/, as downloaded), used unchanged.
# The THS3001 file is written for PSpice, and two of its lines look as if ngspice might need
# them changed: a resistor with a model ("Re 28 29 Rt 50", whose model Rt carries a temperature
# coefficient) and model names that include the bare type names NPN and PNP.  ngspice-46 reads
# both correctly: the resistor is 50 ohm (printed by scripts/ths3001_model_check.py), the model
# names stay local to the subcircuit, and a copy with a plain resistor and prefixed model names
# gives the same operating point to six digits.  So no change is made.
TI_OPAMPS = {"THS3001": "THS3001/ths3001.lib"}


def _ti_opamp_lib() -> str:
    out = ["* Texas Instruments op-amp macromodels, unchanged from the downloaded files (see models.py)"]
    for rel in TI_OPAMPS.values():
        out.append((MODELS / "ti" / rel).read_text(encoding="latin-1").replace("\r", ""))
    return "\n".join(out) + "\n"


# onsemi (Fairchild) power-MOSFET models for the MOSFET output stage (sim/models/onsemi/, as
# downloaded from onsemi's model library on 6 November 2026), used unchanged.  Each is a PSpice
# subcircuit with pins D G S around a BSIM3 core written as LEVEL=7, which is PSpice's number for
# BSIM3 version 3.  ngspice's PSpice-compatibility mode (ngbehavior=psa, set by ngspice_shared.py)
# translates LEVEL=7 into its own BSIM3 (level 8).  ngspice-46 has no BSIM3 version 3.1, so it runs
# the cards' VERSION=3.1 as version 3.2.4 and says so in a warning; it also ignores FC, a junction
# parameter without effect here because the cards set CJ=0.  The level must not be edited to 8: in
# this mode ngspice reads LEVEL=8 as PSpice's level 8, which is BSIM4, and the card then fails.
# The resistors with temperature models ("Rdrain 5 16 RdrainMOD 3.9") are read as in the THS3001
# file.  The FQP5N50C card lacks the closing parenthesis of its BSIM3 model, which ngspice accepts.
# scripts/fet_model_check.py compares the three models with their data sheets.
ONSEMI_MOS = {"FQP3P50": "FQP3P50_onsemi.lib", "FDP5N50NZ": "FDP5N50NZ_onsemi.lib",
              "FQP5N50C": "FQP5N50C_onsemi.lib"}


def _onsemi_mos_lib() -> str:
    out = ["* onsemi (Fairchild) power-MOSFET models, unchanged from the downloaded files (see models.py)"]
    for fname in ONSEMI_MOS.values():
        out.append((MODELS / "onsemi" / fname).read_text(encoding="latin-1").replace("\r", ""))
    return "\n".join(out) + "\n"


def _ltspice_cards(names):
    text = LTSPICE_BJT.read_bytes().decode("utf-16-le", errors="replace")
    cards = []
    for name in names:
        m = re.search(r"(?ims)^\.model\s+" + name + r"\s+(npn|pnp)\s*\(.*?\)", text)
        if not m:
            raise KeyError(name)
        card = " ".join(m.group(0).split())
        card = re.sub(r"\s(Vceo|Icrating|mfg)=[^\s)]+", "", card, flags=re.I).replace(" )", ")")
        card = re.sub(r"\s\+\s", " ", card)
        cards.append(card)
    return cards


def prepare() -> Path:
    LIB.mkdir(parents=True, exist_ok=True)
    lv = ["* 2N3904 / 2N3906 cards from LTspice's standard.bjt (LTspice-only fields removed)"]
    lv += _ltspice_cards(("2N3904", "2N3906"))
    # for diagnosis only (h2_trace.py): 2N3904M, a PNP with the 2N3904's own card
    mirror, n = re.subn(r"(?i)^\.model\s+2N3904\s+NPN", ".model 2N3904M PNP", lv[1])
    assert n == 1
    lv.append(mirror)
    (LIB / "lv_models.lib").write_text("\n".join(lv) + "\n", encoding="utf-8")
    for name in NEXPERIA:
        lines = (MODELS / "Nexperia" / f"{name}.txt").read_text(encoding="latin-1").splitlines()
        models = [ln.split()[1] for ln in lines if ln.upper().startswith(".MODEL")]
        out = []
        for ln in lines:
            if not ln.startswith("*") and not ln.upper().startswith((".SUBCKT", ".ENDS")):
                for mname in models:
                    ln = re.sub(r"(?i)\b" + re.escape(mname) + r"\b", f"{name}_{mname}", ln)
            out.append(ln)
        (LIB / f"{name}.txt").write_text("\n".join(out) + "\n", encoding="latin-1")
    (LIB / "behavioral.lib").write_text(OPBEH, encoding="utf-8")
    (LIB / "onsemi_bjt.lib").write_text(_onsemi_lib(), encoding="utf-8")
    (LIB / "diodes_bjt.lib").write_text(_diodes_lib(), encoding="utf-8")
    (LIB / "ti_opamps.lib").write_text(_ti_opamp_lib(), encoding="utf-8")
    (LIB / "onsemi_mos.lib").write_text(_onsemi_mos_lib(), encoding="utf-8")
    return LIB


if __name__ == "__main__":
    print(prepare())
