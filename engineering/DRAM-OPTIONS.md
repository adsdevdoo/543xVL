# DRAM populations for PCB 007

Select one matched set of **four** parts for U2–U5. Both populations use the
existing SOJ-40 pads, 256K x16 FPM organisation and 2 MiB total capacity.
**Samsung KM416C256BJ-6 is the recommended standard population and is suitable
for this interface and footprint. Replacement is not required.** The original
author's [assembled card](../photo/543xVL_1.jpg) and
[operating reports](https://github.com/matt1187/543xVL/blob/main/readme.md#feartures)
provide practical evidence for the original design; our revision 007 has not
yet been tested on physical hardware. Mosel is an optional **experimental,
preliminary candidate**, not a proven upgrade or a physically qualified
replacement. The DRAM option itself changes no routing or ROM. Revision 007 separately
removes SW1; this does not alter the memory interface. The schematic and silkscreen retain the default KM416C256 label;
the selected `population.csv` specifies the actual fitted MPN.

| Parameter | Recommended Samsung | Experimental Mosel |
| --- | --- | --- |
| Exact MPN | KM416C256BJ-6 | **V53C16256SHK50** |
| Organisation / package | 256K x16 FPM / SOJ-40 | 256K x16 FPM / SOJ-40 K, 400 mil |
| DC supply / temperature used | 4.75–5.25 V / 0–70 °C | 4.75–5.25 V / 0–70 °C |
| VIH / VIL | 2.4 V / 0.8 V | 2.0 V / 0.8 V |
| VOH / VOL | 2.4 V at −5 mA / 0.4 V at 4.2 mA | 2.4 V at −2 mA / 0.4 V at 2 mA |
| tRAC / tCAC | 60 ns / 15 ns | **55 ns / 14 ns**, detailed AC table |
| tRC / tRP / tRAS minimum | 110 / 40 / 60 ns | 90 / 30 / 50 ns |
| Refresh | 512 cycles / 8 ms | 512 cycles / 8 ms |
| Address / control / I/O capacitance | 5 / 7 / 7 pF | 4 / 5 / 7 pF |
| Qualification | Original memory choice; no replacement required. Revision 007 physical tests pending; worst-case HIGH margin is not established by the cited limits. | Conditional calculated DC margin; preliminary document and physical verification open. Not an established improvement over Samsung. |

Sources: [Samsung KM416C256B](../datasheets/samsung/KM416C256B.pdf),
[Mosel V53C16256SH, Rev. 0.1, December 1998](../datasheets/mosel/V53C16256SH-1998.pdf).
The Mosel file is the original manufacturer document obtained from a
[mirror](https://datasheet4u.com/pdf/295896/V53C16256SH.pdf), 19 pages,
SHA-256 `5d4d492a035026bda10d13133fd9facc777c99f2ca7992ede0e1248ab70125a2`.

## Pinout, footprint and operation

The audit compares all **40 pin functions on each U2–U5** with the Mosel pinout
(PDF p.2): VCC 1/6/20, VSS 21/35/40, NC 11/12/15/30, /WE 13, /RAS 14,
/OE 27, /UCAS 28, /LCAS 29. A0–A8 and all sixteen data pins also agree.
Mosel IO1–IO16 correspond to schematic DQ0–DQ15; they are not shifted pins.

The K package drawing (p.18) specifies 1.27 mm pitch, 10.16 mm body width,
26.04 mm typical / 26.29 mm maximum length and 11.18 ±0.127 mm outer lead span.
The existing pads have 1.27 mm pitch, 10.906 mm row-centre separation and
0.508 × 2.778 mm pad size, covering the lead landing areas in that drawing.
No pad or track changes are introduced. Confirm the received package against
the drawing before soldering.
The model remains illustrative and does not certify a particular NOS lot.

For the experimental Mosel population, use four identical exact parts, including
the **SHK50** suffix. Do not mix the
Samsung and Mosel selections or substitute generic HK50, EDO, SDRAM or 3.3 V parts.
The lower AC limits do not justify raising MCLK or changing BIOS timings.
Normal RAS-only and CAS-before-RAS refresh still require 512 cycles within 8 ms.

## Bounded DC calculation

The calculation below compares worst-case datasheet limits, not measured output
levels. **2.4 - 2.4 = 0 V does not mean that the GPU actually outputs only 2.4 V,
that the actual margin is zero, or that Samsung is incompatible.** Samsung remains
the recommended standard choice. Measurements establish actual noise/timing
margin on a particular assembled card; this open qualification item is not a
requirement to replace the memory.

The [reproducible audit](electrical.json) traces 85 GPU memory signals for each
of GD5430/GD5434/GD5440 and each DRAM choice. It uses Cirrus VOH ≥2.4 V,
VOL ≤0.5 V and the actual 22 Ω termination topology. Four receiver leakages of
10 µA through 22 Ω with ±1.9% tolerance/TCR give a worst series drop of
0.00089672 V:

- Mosel HIGH margin: 2.4 − 2.0 − 0.00089672 = **0.39910328 V**.
- Mosel LOW margin: 0.8 − 0.5 − 0.00089672 = **0.29910328 V**.
- Samsung HIGH margin: 2.4 − 2.4 = 0 V before the series drop, so a positive
  guaranteed margin is not established for the default population.
- DRAM → GPU static margins are 0.4 V HIGH and 0.4 V LOW for both choices.
  Worst fitted 6.8k strap load plus GPU leakage is **0.83047 mA**, below the
  Mosel VOH test load of 2 mA. MD lines have no series 22 Ω resistor.
- Maximum summed control-pin capacitance falls from 28 pF to 20 pF.
  These are pin values, not total routed capacitance; Mosel capacitance is sampled
  at 25 °C. The calculation does not establish edge rate or timing.

These margins apply only if the exact parts meet the cited DC limits at their
actual pins and the GPU meets its cited limits. Ground bounce, supply drops,
overshoot, transmission-line effects and AC current are outside this DC model.
Both the GPU local VDD and DRAM VCC must remain within the applicable ranges.

## Search for the final specification (2026-12-14)

**No final datasheet or manufacturer erratum for the exact SHK50 was found in
the checked public sources.** This is a search result, not proof that no such
document ever existed. The archived 19-page Rev. 0.1 (December 1998) remains
marked PRELIMINARY. Do not treat an aggregator's product record as a production
specification or substitute the non-SH part's datasheet.

| Checked source | Actual document / result |
| --- | --- |
| [Datasheet4U SH PDF](https://datasheet4u.com/pdf/295896/V53C16256SH.pdf) | Archived 19-page preliminary Rev. 0.1, December 1998 |
| [AllDataSheet ID 2375](https://www.alldatasheet.net/html-pdf/2375/MOSEL/V53C16256/104/1/V53C16256.html) | Same SH Rev. 0.1; filename may omit the SH suffix, so check the document header |
| [Datasheet Archive, exact SHK50](https://www.datasheetarchive.com/?q=V53C16256SHK50) | Download: 151,849 bytes, SHA-256 `fdf08dc10fbeb6c3dfca4dd4ef2a4e7fd6f4036008184153974ed73f4fa36474`; 20 PDF pages. Whitespace-normalised text of the first 19 pages matches the archived PDF; page 20 is a distributor advertisement. It is not a later revision. |
| [AllDataSheet ID 2374](https://www.alldatasheet.net/datasheet-pdf/pdf/2374/MOSEL/V53C16256.html) | V53C16256H Rev. 2.3, June 1998, without SH; not the missing final SH specification |

Searches included the exact SHK50 and family SH names with final, errata,
revision, 1999 and 2000. Duplicate mirrors provide provenance corroboration,
not independent electrical qualification. The existing manufacturer PDF is kept
unchanged; no duplicate advertising copy is added to the datasheet library.

## Supply, timing and refresh contradictions

| Conflict | Evidence and project treatment |
| --- | --- |
| 3.3 V or 5 V? | The p.2 pin-description cell says +3.3 V. The p.1 feature list, p.3 capacitance conditions, p.4 DC table and p.5 AC conditions specify 5 V. A copied/editing error on p.2 is the most plausible interpretation, **not a manufacturer-confirmed correction**. Treat as a conditional 5 V candidate; neither test it at 3.3 V as an approved operating mode nor claim unconditional 5 V lot qualification. |
| ±10% or ±5%? | Feature/AC entries allow 5 V ±10%; the DC table is explicitly 4.75–5.25 V. Use their intersection, **4.75–5.25 V at the actual device pins**, for all combined DC/AC estimates. Do not allow 4.5 V on the basis of the title alone. |
| 50 ns or 55 ns? | The title's grade-50 tRAC is 50 ns; detailed p.5 row 19 gives **55 ns**. Use 55 ns; keep tCAC=14 ns, tRC≥90 ns, tRP≥30 ns, tRAS≥50 ns. No evidence supports correcting 55 to 50. This also precludes treating the advertised speed suffix as an overclocking allowance. |
| tRCD maximum | The grade-50 36 ns value is a reference bound for obtaining tRAC, not a hard prohibition on a longer RAS-to-CAS delay (p.7 notes 4/9). The 26 ns tRAD reference and all access-time paths must also be respected. |
| Self-refresh | The p.8 truth table shows both CAS inputs HIGH, but p.16 prose requires CBR entry with RAS and CAS held LOW; p.4 ICCS conditions also specify them LOW. The isolated truth row cannot be used as a complete entry sequence. Keep normal external 512-cycle/8 ms refresh and do not enable self-refresh based on that row. A correct controller sequence and exit behaviour still need validation. |

Detailed AC values assume their stated test load and input transitions (p.7:
one TTL input plus 50 pF for access-time measurements; 3 ns input transitions).
The page-6 28 ns minimum page cycle corresponds to at most **35.714 million
page cycles/s**, not the family's 43 MHz headline, which describes the faster
grade. It is not an allowed GPU MCLK: clock-to-cycle mapping, first access,
setup/hold, turnaround, refresh and board delays remain unverified.

## Conditional four-chip supply budget

The p.4 grade-50 limits, with its notes excluding output current, imply:

| Mode | Per chip | Four chips | At 5.25 V, four-chip VCC input power |
| --- | --- | --- | --- |
| Active / RAS-only refresh at the specified minimum cycle | 160 mA | 640 mA | 3.36 W |
| Fast-page minimum cycle | 150 mA | 600 mA | 3.15 W |
| TTL standby | 2 mA | 8 mA | 42 mW |
| CMOS standby | 1 mA | 4 mA | 21 mW |

These are conditional sums of datasheet limits, not measurements, a full card
power budget or a guarantee of lower consumption than Samsung. Output-load,
transient and other component currents remain additional. DRAM VCC is connected
directly to the VCC rail; R50/R51 feed the separate GPU VDD branch. Therefore do
not apply the four-chip DRAM current to the GPU VDD jumper drop calculation.
At a 4.75 V source the DC range leaves no guaranteed allowance for extra contact
or copper loss: check the local rails under load. Existing decoupling is retained.

The [reproducible audit](electrical.json) now includes these supply and page-cycle
calculations. The approximately 0.399 V HIGH margin remains conditional on the
preliminary specification. Confirm exact suffix/lot and applicable specification
with the supplier or manufacturer; measure levels, setup/hold, refresh and supply
under load before qualifying the population. The passport remains UNTESTED.

## Selecting and building

Keep **KM416C256BJ-6 / samsung** selected for the standard build. Omitting
`--dram` also selects Samsung. CLI examples:

```sh
python assembly/generate.py --dram samsung --boards 1 --output build/samsung
python release/bundle.py --dram samsung --rom flash --dual-bios --output build/samsung-kit.zip
python release/verify_bundle.py build/samsung-kit.zip
python engineering/electrical.py
```

Only for an intentional experimental Mosel build, select **V53C16256SHK50** in
the map/generator or pass `--dram mosel`. This changes U2–U5 together and is
saved in configuration/passport JSON; it is not necessary for a Samsung build.

The full kit includes the selected BOM, matching documents and both memory PDFs
so offline switching does not break datasheet links. Existing configurations
without a `dram` field select Samsung. The 96 stencil geometries are shared:
memory choice changes no pads, solder-paste apertures or fitted count.
