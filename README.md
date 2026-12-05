# A discrete ±100 V, DC–10 MHz amplifier for piezo and other capacitive loads

This repository holds a design study of two discrete linear amplifiers for piezo actuators and other capacitive loads, together with the ngspice simulations, scripts and results behind it. The amplifiers are meant to match or beat a commercial laboratory amplifier with ±130 V of output and DC–10 MHz of bandwidth. The targets are ±100 V of output on ±120 V rails, a gain of 40 with a 50 Ω input, full swing at 2 MHz into 300 pF, and stability with any capacitive load. Both designs use ordinary silicon bipolar transistors.

> This note was created with significant AI assistance. It may contain errors, so check the cited datasheet pages, tables and scripts before relying on a figure. None of the circuits has been built yet: every result here is verified only in simulation. The note itself is dedicated to the public domain under CC0 1.0; no copyright is reserved. The manufacturers' SPICE models are not covered and not included: each remains under its vendor's terms, and each must be downloaded from its vendor to reproduce the simulations (`sim/models/README.md`).

## The note

**A discrete ±100 V, DC–10 MHz amplifier for piezo and other capacitive loads** ([`HV_piezo_amplifier.md`](HV_piezo_amplifier.md)). Read it as a [web page](https://photonzq.github.io/hv-amplifier-design/) or as a [PDF](HV_piezo_amplifier.pdf).

In simulation, both designs reach or exceed the commercial amplifier's specification. Design A, a symmetric voltage-feedback amplifier, gives 13 MHz of small-signal bandwidth, about 2200 V/µs of slew rate, 98 V of amplitude at 2 MHz into 300 pF with 0.5 % total harmonic distortion, and 0.44 mV rms of output noise. Design B, a discrete current-feedback amplifier, is faster (about 4000 V/µs into 300 pF) but has 1.3 % distortion at 2 MHz. Neither result depends on wide-bandgap devices.

Section 1 of the note sets out what a capacitive load demands, because the load, not the semiconductor technology, decides the current, the heat and the stability problem. Section 2 collects what the documents of the commercial amplifier, called benchmark 1, reveal about its design, and Section 2.1 compares it and design A with benchmark 2, a commercial piezo driver built for laser locking. Section 3 describes the two designs part by part, with the type and rating that each part needs and what must be adjusted in a built amplifier, and Section 4 describes the simulation method. Section 5 presents the results and the problems that the simulations exposed: capacitive loads and the series resistor, distortion, current limiting and the output transistors' safe operating area, in-production substitutes for two discontinued transistors, four modules in parallel and a bridge for 1 nF, an op amp in place of the discrete input stage, step responses, a sustained short and large capacitive loads with a delayed fold-back current limit, the inductance of the leads and traces with a reference layout on two and on four layers, noise, the cable to the load, and a digital protection supervisor. Section 6 explains how the output transistors were chosen, simulates the best MOSFET pair, and asks whether GaN, SiC or a switched-mode stage would help. Section 7 lists what is not yet verified, Section 8 lists the files, and the Appendix collects the pitfalls of ngspice and of vendor models met in this work, together with the simulation techniques.

## What is in this repository

| Path | Contents |
|---|---|
| `HV_piezo_amplifier.md` | The note |
| `HV_piezo_amplifier.pdf`, `index.html` | The note as a PDF and as a web page, with its section, table, figure and equation references as links |
| `figures/` | Figures 1–56 of the note as PNG and PDF, the schematics included |
| `figures/layout_views/`, `figures/layout_pages/` | The views of the reference layout and of its package models, as images and as interactive pages; the pages load `plotly.min.js` (plotly.js v3.1.0), stored beside them |
| `netlists/` | Thirteen standalone, commented ngspice netlists of the designs and their variants, listed in Section 8 of the note |
| `scripts/` | The simulations, the estimates and the figures, each script indexed with its purpose in `scripts/README.md` |
| `scripts_archive/` | The one-off scripts: the edits of the note, diagnostics, checks and helpers, indexed in `scripts_archive/README.md` |
| `parasitics/` | A package for the layout's inductances and capacitances: the geometry, the package models, the inputs, runs and results of FastHenry and FasterCap, the views and the checks, described in `parasitics/README.md` |
| `sim/results/` | The results of the simulations and estimates, mostly as JSON, from which the note's tables and figures are made |
| `sim/models/README.md` | The source page and file link of every vendor SPICE model, where to save it, and what `scripts/models.py` changes in it |
| `part_review.md` | The part-by-part review of the designs that guided the revision of the note |
| `layout_parasitics_plan.md` | The plan for simulating design A with the inductances and capacitances of a two-layer layout, which the note cites |

The data sheets, application notes and other documents read for the note, the vendor SPICE models and the ngspice-ready copies that `scripts/models.py` makes of them, and the decks, logs and solver files that the scripts write to `sim/runs/` and `sim/parasitics/` are not included. The note's References give the source of each document, `sim/models/README.md` gives the source of each model, and running the scripts regenerates the rest.

## Building the PDF and the web page

The PDF and the web page are made from the Markdown by the build of the [photodiode-tia-notes](https://github.com/photonzq/photodiode-tia-notes) repository, its folder `build/`, used unchanged. `build/build_pdf.py` turns the note into HTML with pandoc, with MathML for the equations, and prints it to PDF with headless Chrome; with `KEEP_HTML=1` it keeps the HTML, from which `build/make_web_html.py` makes `index.html`. The build expects the note in a folder beside `build/`, so it runs in a working folder that holds a copy of that `build/` folder and a copy of this repository, here called `hv/`:

```
KEEP_HTML=1 python build/build_pdf.py hv/HV_piezo_amplifier.md
python build/make_web_html.py hv/HV_piezo_amplifier.md --remove-print-html
```

The PDF and `index.html` appear in `hv/`. The scripts need Python 3 with BeautifulSoup and PyMuPDF, and they run `pandoc` and `chrome` from the PATH or as named by the environment variables `PANDOC` and `CHROME`. The site is served as static files, as the empty `.nojekyll` file tells GitHub Pages.

## Reproducing the numbers

The scripts need Python 3 with NumPy, SciPy and Matplotlib, and schemdraw for the schematics. The simulations run ngspice-46 as the shared library that KiCad 10 installs, which `scripts/ngspice_shared.py` finds. The vendor models must first be downloaded and saved as `sim/models/README.md` describes, and `python scripts/models.py` then writes their ngspice-ready copies; the 2N3904 and 2N3906 cards come from the library that LTspice installs. The scripts run from `scripts/` and write into `sim/`. `scripts/README.md` says what each one does, and Section 8 of the note says which tables and figures it produces. The parasitics study runs FastHenry2 through its automation object (with pywin32) and FasterCap, both from the FastFieldSolvers bundle for Windows, as `parasitics/README.md` describes.

## Licence

The note, its figures, scripts, netlists and data are dedicated to the public domain under CC0 1.0 Universal; no copyright is reserved. See [LICENSE](LICENSE). The manufacturers' SPICE models are not covered and not included: each remains under its vendor's terms, which `sim/models/README.md` gives. Nor is `plotly.min.js` in `figures/layout_pages/`, plotly.js v3.1.0, which remains Plotly, Inc.'s under the MIT licence printed at the head of the file.
