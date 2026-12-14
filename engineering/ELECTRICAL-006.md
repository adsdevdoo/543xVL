# Revision 006 electrical review — 2026-12-14

Revision 006 corrects seven resistor selections on the existing PCB. The copper,
pad geometry, holes, component positions and all 366 electrical nets are unchanged.
The exact delta is checked against revision 005 commit
`02a1678fb458ff370440ca9836be2122ec7001b9` by
[`validate_revision006.py`](../kicad/validate_revision006.py).
This is a documented prototype correction, **not physical qualification**.

| References | 005 | 006 | Exact manufacturer code |
| --- | --- | --- | --- |
| R33 | 10k | 4.7k, 0805, 1%, 100 ppm/K | CRCW08054K70FKEAC |
| R31, R35 | 12k | 4.7k, 0805, 1%, 100 ppm/K | CRCW08054K70FKEAC |
| R30, R34 | 1k | 100 ohm, 0805, 1%, 100 ppm/K | CRCW0805100RFKEAC |
| R50, R51 | 1 ohm each | HP 0-ohm jumper, 1206, maximum 5 milliohm each | CRCW12060000Z0EAHP |

The [006 BOM](../gerber/543xVL-006.csv), schematic, board and local footprint
values agree. Previous BOMs/Gerbers remain historical. On an existing 005 card,
these are rework candidates requiring subsequent testing; change each MID pair
together and fit **both** R50/R51. Do not mix the 005 BOM with 006 instructions.

## LS38 pull-ups and the complete MID path

[TI SN74LS38, PDF p.4](../datasheets/ti/SN74LS38.pdf) specifies off-state leakage
up to 250 microamp at its 5.5 V test point. R33 feeds U10.3 and inputs U10.4/9;
two HIGH input loads add 40 microamp. With 4.75 V supply and resistor maximum
+1.45% (initial tolerance plus TCR over 0..70 C), the conservative HIGH bound is:

`4.75 - Rmax * (250 + 2*20) microamp`

The old 10k gives **1.808 V**, below VIH=2 V. The new 4.7k gives **3.367 V**,
a **1.367 V** static margin. Maximum conservative LOW load is **1.934 mA**,
below the 12 mA condition for VOL<=0.4 V. R33's bounded DC check now passes.

R31 and R35 are different: the LS38 outputs reach J1 pins 15/12 through
R30/R34, then GPU P3/P1 through R25/R32 (6.8k, 5%, 200 ppm/K;
combined initial/TCR bound +/-5.9%). U13 protects the connector;
P1/P3 are also on J2. A stronger pull-up alone does not fix the whole interface:
the old 1k series resistors can leave an excessive LOW voltage when the LS38
sinks an external pull-up. Therefore R30/R34 become **100 ohm** simultaneously.
Legacy monitor ID grounding and bidirectional LOW paths are retained.

The calculation explicitly assumes:

- No device/cable is attached to J2. Its shared P1/P3 loading is outside this profile.
- External LOW is <=0.4 V at the total sink load; external leakage <=10 microamp.
- Any external pull-ups together are equivalent to **at least 3.3k**, to a rail
  in **4.75..5.25 V**. A 3.3 V or unpowered external pull-up is outside this
  HIGH-bound calculation. This profile does not describe all monitors.
- GPU leakage is bounded by 10 microamp. Another 10 microamp is reserved for U13.
  [TPD4E1U06 p.5](../datasheets/ti/TPD4E1U06.pdf) gives 10 nA only at 2.5 V;
  that number is not extrapolated to 5 V. The 10 microamp reservation is consistent
  with the 5.5 V stand-off test, and remains an explicit design envelope.

Under that profile the GPU HIGH bound is **3.340 V**, external LOW at the GPU
is <=**0.474 V**, and LS38-generated LOW at the GPU is <=**0.637 V**. The card
adds <=**1.164 mA** to an external sink; including the specified external pull-up,
the total is <=**2.755 mA**. Exact unrounded results are in
[electrical.json](electrical.json).

These MID checks remain **CONDITIONAL**. Cable capacitance, rise time, monitor
input thresholds, unpowered behaviour and shared J2 operation need checking.
Neither TTL HIGH margin nor an ideal `0.847*R*C` rise estimate certifies DDC/I2C.
No push-pull contention is permitted. Record the actual display, cable, pull-up
equivalent, HIGH/LOW and rise/fall waveforms at both connector and GPU side.

## GPU to DRAM: stronger drivers do not imply a higher guaranteed HIGH

The [Cirrus v6.0 book, pp.14–16](../datasheets/cirrus/CL-GD543X-4X-v6-1996.pdf)
identifies the actual memory drive classes:

| Pins | Source/sink drive | Specified load |
| --- | --- | --- |
| MD0..63 | 8 mA | 50 pF |
| MA0..9 and WE | 12 mA | 150 pF |
| RAS0/1 and CAS0..7 | 12 mA | 50 pF |

The audit now traces **85 GPU memory signals** for each supported population,
through fitted R6–R13, RN1–RN3 and the RAS strap. Every MD line reaches one DRAM
pin. GD5434 has four RAS receivers on RAS1; GD5430/5440 have two per RAS output.
DRAM pin capacitance reaches at most **28 pF** on a control net. The fitted
6.8k MD configuration pull-downs are listed separately as DC loads. The report
does not count a pull-down as a short between signal nets or as another DRAM.

[Samsung KM416C256B, pp.3–4](../datasheets/samsung/KM416C256B.pdf) requires
VIH>=2.4 V. Cirrus p.51 guarantees VOH>=2.4 V; the pin table increases the
applicable drive current, not that voltage. Thus the difference between these
worst-case HIGH limits is **zero**, before noise and interconnect. This is not
a measured output level or actual noise margin. At worst input leakage, the
22-ohm termination (conservative +/-1.9% including the 200 ppm/K arrays) can consume another **0.897 mV** on a four-load line.
LOW and DC current budgets have room, but the published HIGH limits cannot
establish a positive worst-case margin. A typical CMOS waveform is not a guarantee.

**Samsung KM416C256BJ-6 remains suitable for the intended interface and footprint
and is the recommended standard population; replacement is not required.** The
original author's working card is practical evidence for that design. The
calculation does not establish incompatibility or a board failure, and does not
mean that Cirrus actually outputs only 2.4 V. Physical tests of revision 007
remain pending.

No speculative 64-bit buffer bank, extra memory pull-ups, DRAM substitution or
BIOS timing change is made. These can alter bidirectional turnaround, loading,
refresh or timing without resolving the documented guarantee. Existing 5 V,
60 ns FPM DRAM default and memory routing remain unchanged. Tools 1.5.0 additionally
offer the preliminary V53C16256SHK50 population without a CAD change; see
[DRAM options](DRAM-OPTIONS.md) for conditional 0.399/0.299 V forward margins,
55 ns AC timing, exact pinout and conflicting statements in the new Mosel PDF.
The zero difference between published limits above applies specifically to
Samsung; Mosel is an experimental option, not an established upgrade.

For sign-off: measure at DRAM pins across supply/temperature, donors, refresh,
video modes and memory stress. Check VIH/VIL, setup/hold and overshoot with a
low-capacitance probe and local return; include actual MCLK and programmed timing.
Use the full memory tests as additional evidence, not as a substitute for these
waveforms. The 86Box results validate BIOS/software behaviour only.

## VDD feed

Cirrus p.17 identifies U1 pins **1, 64, 83, 121, 146, 178** as digital VDD.
R50/R51 feed these pins and the downstream analogue branches. Cirrus p.33
explicitly calls for a direct VCC-plane connection and local 0.1 uF bypassing
on each digital VDD pin; it specifies 33-ohm filters for the separate clock AVDD
pins. This supports removing the avoidable digital feed resistance while
retaining R14/R21. The original pair
of 1-ohm resistors is nominally 0.5 ohm: **250 mV at 0.5 A**. The book's nominal
ICC examples are not maximum branch-current guarantees.

The selected [Vishay CRCW-HP, pp.2–3](../datasheets/vishay/CRCW-HP-e3.pdf)
jumper is <=5 milliohm each; the parallel pair is <=2.5 milliohm. Component-only
drop is consequently <=**1.25 mV at 0.5 A**, or <=**2.5 mV at 1 A**. These currents
are calculation scenarios, not measured requirements or PCB current ratings.
The part's 10 A rating must not be applied to the copper or connectors. Generic
1206 zero-ohm parts with 20–50 milliohm limits do not meet this selected BOM.

C40–C45, analogue R14/R21 filters, R52 and their capacitors are unchanged.
Replacing the feed removes most of its resistive isolation and inrush damping;
startup, ripple, ground bounce and analogue output quality require measurement.
No ferrite was selected without impedance/resonance and transient evidence.
Jumper TCR is unspecified, so the ordinary resistor tolerance formula is not
used for it; the quoted drop excludes PCB/contact resistance, ageing and thermal effects.

Measure **VDD at C40 pad 1**, with a local GND return at C40 pad 2, during startup,
idle and sustained memory/video load. Compare with upstream TP1/TP2. Required
local VDD is **4.75..5.25 V including ripple**; also check each AVDD branch against
its requirements. At an upstream 4.75 V, even a small nonzero drop prevents a
formal 4.75 V guarantee. This remains a supply/system qualification condition,
not a reason to report the entire power tree as PASS.

## Reproduce and inspect

```powershell
python engineering/export_schematic.py
python engineering/electrical.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_revision006.py
python -m unittest discover -s release/tests -v
```

The current tools 1.5.0 report includes 22 calculations, source hashes, full net endpoints and
population-specific memory pin loads for both Samsung and Mosel. Original 006 resistor PDFs were already archived;
all original **47** are retained with their hashes, plus the Mosel PDF (**48** total).
The updated passport adds explicit
VDD, MID and memory-waveform checks; none is prefilled as a physical PASS.
