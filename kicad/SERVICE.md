# Revision 005 service features

The new circuitry is included in both U7 Gerber variants. These are prototype
features verified by CAD/CAM and datasheet checks; no assembled 005 card has
yet been measured.

## Test points

All eight points are **0.8 mm exposed SMD copper pads on the back**. They need
no purchased pins or fitted test loops. Find them in the [interactive map](../assembly/README.md)
or the [bottom render](renders/543xVL-bottom.png). Coordinate values below use
the KiCad front-view coordinate system, even when looking at the back.

| Point | Net / use | X, Y (mm) | Expected use |
| --- | --- | --- | --- |
| TP1 | VCC / +5 V | 235.204, 101.1405 | Check the card supply against TP2 |
| TP2 | GND | 239, 101.14 | Local supply-probe return |
| TP3 | RESET | 106.68, 100.076 | Observe reset activity during power-up/reset |
| TP4 | EROM | 134.366, 99.822 | Observe ROM-enable/decode activity during boot |
| TP5 | OSC | 134.366, 98.298 | Nominal 14.31818 MHz reference oscillator output |
| TP6 | LCLK | 74.93, 100.076 | VLB clock supplied by the motherboard; frequency follows its bus setting |
| TP7 | GND | 132, 94.5 | Probe return near EROM/OSC |
| TP8 | GND | 72.8, 100.076 | Probe return near LCLK |

RESET, EROM, OSC and LCLK pads are placed on existing vias, so the timing nets
do not acquire extra branch traces. The layout uses the existing net names;
the slash in a KiCad hierarchical net path is not by itself a polarity marker.
Use a high-impedance, low-capacitance probe with a short ground spring for
clocks. These pads are measurement access, not power-input terminals. Do not
infer a GPU memory-clock measurement from OSC or LCLK: no MCLK point was added
to the existing unconnected MCLK pin.

## Power LED

**D3 APT2012SGC** (green 0805) and **R102 1 kohm** connect +5 V to ground through
the LED. Nominal current is about 3 mA; exact brightness/forward voltage varies
with the part and operating point. Pad 1 is the cathode and connects to GND.
The LED indicates supply presence only, not successful POST or valid clocks.
The default BOM fits both parts; the generator can omit the pair.

## Flash and bank selectors

See [Flash population and programming](../rom/FLASH.md) for the exact ROM,
R103 values, SW1 or JP4 with R104, bank offsets and off-board programming procedure.
R103 is on the back near DIP pin 1. SW1 is a front-side C&K JS102011SAQN with
two 0.9 mm non-plated locating holes; its body and actuator envelope have been
checked against neighbouring fabrication outlines. This does not establish
finger/tool access inside every chassis. Alternatively fit JP4 (M20-9990245,
2.54 mm) and a removable M7566-05 shunt: closed = bank 0, open = bank 1. JP4
holes are 1.02 mm, matching the selected Harwin header. Use one selector only,
with R104=1k and R103=10k; remove power before changing the jumper.

## First prototype checks

With the card disconnected, inspect soldering/orientation, check for a supply
short, verify the generated fit/DNP list and ROM readback. Confirm finished
hole tolerances and bracket fit as described in the [ordering guide](../gerber/ORDERING-JLCPCB.md).
On a suitable test system, verify the +5 V supply, reset, reference and VLB
clock activity; then run the [DOS diagnostic](../diagnostics/README.md). Test
each populated BIOS bank with a separate power-off/change/cold-boot cycle.
Record GPU marking, motherboard, bus frequency, jumper settings and ROM hash.
