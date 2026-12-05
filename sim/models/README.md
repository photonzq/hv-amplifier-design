# Vendor SPICE models: where to download them, and what the scripts change

None of the vendor model files is included with this note, and none is covered by the note's CC0 dedication: each remains under its vendor's terms. To reproduce the simulations:

1. Download each file from the page listed below and save it in this folder under the path in the "Save as" column. The pages and files were checked on 6 November 2026, and each header quoted below is that of the file used here. The vendors' download links may refuse automated downloads; open them in a browser.
2. Install LTspice, whose library supplies the 2N3904 and 2N3906 cards (last section).
3. Run `python scripts/models.py`. It writes the ngspice-ready copies into `sim/models/_lib/`, which the scripts in `scripts/` and the netlists in `netlists/` include.

Every simulation deck that `scripts/hvamp_sim.py` writes includes all of these libraries, so all of them must be present even for a run that uses only some of the parts.

The simulator is ngspice-46, run as the shared library that KiCad 10 installs and driven from Python (`scripts/ngspice_shared.py`). That script sets ngspice's PSpice-compatibility mode (`set ngbehavior=psa`), which the onsemi MOSFET models need (below).

The last column of each table says what `scripts/models.py` changes in a file and why. Anything not listed there is used exactly as downloaded. The only change to a vendor's parameter values is the KSA1381's collector-base capacitance.

## Bipolar transistors from onsemi

`models.py` takes only the `.MODEL` card from each file and drops the header text. It renames the card `<part>_M` and wraps it in a subcircuit `<part>` with the pins in the order collector, base, emitter. Every transistor is then instantiated the same way (`X... c b e <part>`), whatever the vendor named its card.

| Part | Used for | Source page | Save as | What `models.py` changes, and why |
|---|---|---|---|---|
| MJE15034 | NPN output transistor of every bipolar design | https://www.onsemi.com/design/technical-documentation?rpn=MJE15034 (PSpice model, document ID MJE15034.LIB); the file: https://www.onsemi.com/download/models/lib/mje15034.lib | `onsemi/MJE15034_onsemi.lib` | Card renamed `MJE15034_M` and wrapped. It also adds `MJE15034M`, a PNP with the NPN's own card, the exact mirror image of the NPN. This copy is used only by the symmetry checks of Section 5.12 (`scripts/h2_trace.py`). |
| MJE15035 | PNP output transistor | https://www.onsemi.com/design/technical-documentation?rpn=MJE15035 (MJE15035.LIB); the file: https://www.onsemi.com/download/models/lib/mje15035.lib | `onsemi/MJE15035_onsemi.lib` | Card renamed and wrapped. |
| MJE15032, MJE15033 | the comparison of Section 4 (Table 4) | https://www.onsemi.com/design/technical-documentation?rpn=MJE15032 and https://www.onsemi.com/design/technical-documentation?rpn=MJE15033 (MJE15032.LIB, MJE15033.LIB); the files: https://www.onsemi.com/download/models/lib/mje15032.lib and https://www.onsemi.com/download/models/lib/mje15033.lib | `onsemi/MJE15032_onsemi.lib`, `onsemi/MJE15033_onsemi.lib` | Cards renamed and wrapped. |
| KSC3503 | NPN VAS cascodes and driver | https://www.onsemi.com/design/technical-documentation?rpn=KSC3503 (PSpice model KSC3503DS.lib); the file: https://www.onsemi.com/download/models/lib/ksc3503ds.lib, header "Creation: Sep.-01-2011" | `onsemi/KSC3503DS_onsemi.lib` | Card `KSC3503DS` renamed `KSC3503_M` and wrapped as `KSC3503`. It also adds the mirrored `KSC3503M`, used as for the MJE15034. |
| KSA1381 | PNP VAS cascodes and driver | https://www.onsemi.com/design/technical-documentation?rpn=KSA1381, which lists two PSpice files. Take https://www.onsemi.com/download/models/lib/ksa1381.lib (header "Creation: Aug-30-2007 Rev: 2.0", IS = 5.5544E-14, BF = 148), not ksa1381_rev1.lib | `onsemi/KSA1381_onsemi.lib` | Card renamed and wrapped. Its CJC is changed from 1.147 pF to 11.7 pF. With the card's own value, the collector-base capacitance at 30 V is 0.30 pF, a tenth of the data sheet's typical 3.1 pF (onsemi KSA1381 data sheet, p. 2). With 11.7 pF and the card's own VJC and MJC it is 3.1 pF. The cause is most likely a misplaced decimal, and the note's Section 4 (Table 4) shows the check. |

## Power MOSFETs from onsemi (Section 6.2)

| Part | Used for | Source page | Save as | What `models.py` changes, and why |
|---|---|---|---|---|
| FQP3P50 | P-channel output transistor | https://www.onsemi.com/products/discrete-power-modules/mosfets/high-voltage-mosfets/fqp3p50 (Technical Documentation, PSpice model fqp3p50.lib); the file: https://www.onsemi.com/download/models/lib/fqp3p50.lib, header "Creation: Mar.-16-2012". The LTspice file that onsemi also hosts under this name holds an FQD3P50 model and is not the one used | `onsemi/FQP3P50_onsemi.lib` | Nothing. |
| FDP5N50NZ | N-channel output transistor (the die of the FDD5N50NZ) | https://www.onsemi.com/products/discrete-power-modules/mosfets/high-voltage-mosfets/fdp5n50nz (Technical Documentation, PSpice model); the file: https://www.onsemi.com/download/models/lib/fdp5n50nz.lib, header "Creation: Sep.-28-2010" | `onsemi/FDP5N50NZ_onsemi.lib` | Nothing. |
| FQP5N50C | N-channel alternative | The part no longer has a product page; search for FQP5N50C under Simulation Models in onsemi's technical documentation, https://www.onsemi.com/design/technical-documentation. The file: https://www.onsemi.com/download/models/lib/fqp5n50c.lib, header "Creation: Oct-13-2008" | `onsemi/FQP5N50C_onsemi.lib` | Nothing. |

These models need no edit, but ngspice must run in PSpice-compatibility mode, for the following reasons:

- **BSIM3 level.** Each model is a PSpice subcircuit with the pins drain, gate, source around a BSIM3 core written as `LEVEL=7`, which is PSpice's number for BSIM3 version 3. In PSpice-compatibility mode ngspice maps `LEVEL=7` to its own BSIM3 (level 8).
- **Do not edit the level.** The level must not be changed to 8. In this mode ngspice reads `LEVEL=8` as PSpice's level 8, which is BSIM4, and the card then fails.
- **Warnings that need no action.**
  - ngspice-46 has no BSIM3 version 3.1, so it runs the cards' `VERSION=3.1` as version 3.2.4 and says so in a warning.
  - It ignores `FC`, a junction parameter that has no effect here because the cards set `CJ=0`.
  - The resistors with temperature models, such as `Rdrain 5 16 RdrainMOD 3.9`, are read correctly.
  - The FQP5N50C card lacks the closing parenthesis of its BSIM3 model, which ngspice accepts.

`scripts/fet_model_check.py` compares the three models with their data sheets (Table 53 of the note).

## Bipolar transistors from Diodes Incorporated (Section 5.7)

| Part | Used for | Source page | Save as | What `models.py` changes, and why |
|---|---|---|---|---|
| FZT458 | NPN in the fixed-voltage positions of designs A1 and A2, the four modules and the bridges | https://www.diodes.com/part/view/FZT458 (Technical Documents, SPICE Model); the file: https://www.diodes.com/spice/download/2532/FZT458.spice.txt, "v3.0 Last Revised 20/09/2007" | `diodes/FZT458.spice.txt` | Takes the `.MODEL` card, renames it `FZT458_M` and wraps it in a subcircuit with the pins collector, base, emitter. The carriage returns of the file are removed. |
| FZT558 | the PNP partner | https://www.diodes.com/part/view/FZT558 (Technical Documents, SPICE Model); the file: https://www.diodes.com/spice/download/2577/FZT558.spice.txt, "v3.0 Last Revised 20/09/2007" | `diodes/FZT558.spice.txt` | As for the FZT458. |

The values are unchanged. The cards use the quasi-saturation extension of the bipolar model (`QUASIMOD`, `RCO`, `GAMMA`), which ngspice supports.

## Bipolar transistors from Nexperia

| Part | Used for | Source page | Save as | What `models.py` changes, and why |
|---|---|---|---|---|
| PMBTA42 | the device comparison of `scripts/device_check.py` | https://www.nexperia.com/product/PMBTA42 (Documentation, SPICE model); the file: https://assets.nexperia.com/documents/spice-model/PMBTA42.txt, "Extraction date (week/year): 48/2012" | `Nexperia/PMBTA42.txt` | Prefixes each internal model name with the part name, for example `PMBTA42_DIODE`. |
| PMBTA92 | as above | https://www.nexperia.com/product/PMBTA92 (Documentation, SPICE model); the file: https://assets.nexperia.com/documents/spice-model/PMBTA92.txt, "Extraction date (week/year): 10/2019" | `Nexperia/PMBTA92.txt` | As for the PMBTA42. |

The two files give their internal models the same names, for example `DIODE`. When both files are included, the second definition would replace the first, so the prefix keeps the two transistors apart. The subcircuits themselves, their pins (collector, base, emitter, as numbered 1, 2, 3 in the files) and the values are unchanged.

## Operational amplifier from Texas Instruments (design C, Section 5.10)

| Part | Used for | Source page | Save as | What `models.py` changes, and why |
|---|---|---|---|---|
| THS3001 | the op amp of designs C1 and C2 | https://www.ti.com/product/THS3001 (Design & development, THS3001 PSpice model, SLOJ001). The link https://www.ti.com/lit/zip/sloj001 serves the current package, sloj001a.zip (6303 bytes), the file used here | `ti/THS3001/ths3001.lib`, from the PSpice model package SLOJ001 | Nothing. |

The file is written for PSpice, and two of its lines look as if ngspice might need them changed:

- a resistor with a model, `Re 28 29 Rt 50`, whose model `Rt` carries a temperature coefficient;
- model names that include the bare type names `NPN` and `PNP`.

ngspice-46 reads both correctly. `scripts/ths3001_model_check.py` prints the resistor as 50 Ω, and a copy with a plain resistor and renamed models gives the same operating point to six digits. So no change is made.

The file's own licence grants a non-transferable licence to use the model, and TI's notice on its design resources forbids other reproduction (THS3001 data sheet, SLOS217I, p. 43).

## 2N3904 and 2N3906 from LTspice's library

The input transistors and the bias spreader use the 2N3904 and 2N3906 cards of LTspice's library file `lib/cmp/standard.bjt`, which LTspice installs. Download LTspice from https://www.analog.com/en/resources/design-tools-and-calculators/ltspice-simulator.html. `models.py` reads the file from LTspice's default location on Windows, `%LOCALAPPDATA%\LTspice\lib\cmp\standard.bjt`; for another location, change `LTSPICE_BJT` in `models.py`.

`models.py` makes four changes:

- It decodes the file from UTF-16, which is how LTspice stores it.
- It removes the fields `Vceo`, `Icrating` and `mfg` from the two cards. These are LTspice's own annotations, the voltage and current ratings and the manufacturer, not model parameters, and ngspice does not know them.
- It joins the continuation lines.
- It adds `2N3904M`, a PNP with the 2N3904's own card, for the symmetry checks of Section 5.12 only.

## The note's own model

`behavioral.lib` holds a first-order op-amp macromodel with slew limiting (`OPBEH`), which `models.py` writes from its own text. It belongs to the note and is covered by its CC0 dedication.
