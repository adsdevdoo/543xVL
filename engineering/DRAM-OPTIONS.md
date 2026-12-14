# DRAM populations for PCB 006

Select one matched set of **four** parts for U2–U5. Both populations use the
existing SOJ-40 pads, 256K x16 FPM organisation and 2 MiB total capacity.
The default remains Samsung. Mosel is an explicit **preliminary candidate**,
not a physically qualified replacement. PCB revision, routing, ROM and renders
are unchanged. The schematic and silkscreen retain the default KM416C256 label;
the selected `population.csv` specifies the actual fitted MPN.

| Parameter | Default Samsung | Optional Mosel |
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
| Qualification | Untested physical board; no positive guaranteed HIGH margin | Conditional DC improvement; preliminary document and physical verification open |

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

Use four identical exact parts, including the **SHK50** suffix. Do not mix the
Samsung and Mosel selections or substitute generic HK50, EDO, SDRAM or 3.3 V parts.
The lower AC limits do not justify raising MCLK or changing BIOS timings.
Normal RAS-only and CAS-before-RAS refresh still require 512 cycles within 8 ms.

## Bounded DC calculation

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

## Unresolved manufacturer-document inconsistencies

This PDF is marked **PRELIMINARY**. Preserve these exceptions when purchasing
or reviewing the build:

1. The title page lists 50 ns for grade 50; the detailed p.5 AC table specifies
   **55 ns tRAC**. The calculations use the slower 55 ns limit.
2. The p.2 pin-description table says VCC +3.3 V, while the title describes a
   5 V device and the p.4 DC table specifies **4.75–5.25 V**.
3. The title claims ±10% supply tolerance; the DC table uses **±5%**.
   The narrower DC range is used here.
4. The p.8 self-refresh truth-table entry requires clarification before relying
   on that mode. Full controller/BIOS timing and refresh behaviour remain open.

These conflicts cannot be resolved by the part name or by a passing emulator.
Confirm the exact suffix/lot and applicable specification with the supplier or
manufacturer; a better unambiguous specification would supersede this candidate
assessment. Record supply, HIGH/LOW, setup/hold, refresh and turnaround waveforms
under load, and run the DOS tests on the real card. The passport remains UNTESTED.

## Selecting and building

Choose **V53C16256SHK50** in the assembly map or full-kit generator. The choice
updates U2–U5 together and is saved in configuration/passport JSON. CLI examples:

```sh
python assembly/generate.py --dram mosel --boards 1 --output build/mosel
python release/bundle.py --dram mosel --rom flash --dual-bios --output build/mosel-kit.zip
python release/verify_bundle.py build/mosel-kit.zip
python engineering/electrical.py
```

The full kit includes the selected BOM, matching documents and both memory PDFs
so offline switching does not break datasheet links. Existing configurations
without a `dram` field select Samsung. The 192 stencil geometries are shared:
memory choice changes no pads, solder-paste apertures or fitted count.
