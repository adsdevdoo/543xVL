# Ordering MK-543xVL-007 from JLCPCB

Upload **[543xVL-007-PCB.zip](543xVL-007-PCB.zip)** for a bare-board order.
This is one universal PCB: fit either a wide SN74LS245DW/DWR or a narrow
SN74LS245NSR at U7. Copper, mask, silkscreen, outline and drills are identical
for both packages. The PCB-only ZIP contains no solder-paste layers.

For a stencil, use the [kit generator](https://adsdevdoo.github.io/543xVL/kit.html),
select the actual U7 and component population, then use `manufacturing/stencil/`.
Those F.Paste/B.Paste files exclude DNP and unselected alternatives. Hand
soldering does not require a stencil. This is not a turnkey PCBA order.

Older 001–006 archives are historical releases. Revision 003 prepared contacts
and silkscreen; 004 corrected VGA/header drills; 005 added service/Flash/LED
circuits; 006 corrected seven resistor values; 007 removed SW1 and its locating
holes, retaining JP4 as the only bank selector. Electrical qualification remains
[REVIEW_REQUIRED](../engineering/ELECTRICAL-006.md). See [mechanics](MECHANICAL.md).

| Order setting | Value |
| --- | --- |
| Base material / layers | FR-4 / 2 |
| Finished thickness | 1.6 mm |
| Nominal size | 237.744 x 89.027 mm; use the supplied outline |
| Delivery format | Single PCB; CNC-routed outline, no V-cut |
| Outer copper | 1 oz |
| Solder mask / silkscreen | Green / white |
| Surface finish | ENIG; 2 microinch gold preferred |
| Gold Fingers | Yes |
| Bevel | 30 degrees, both faces, only the three insertion-edge segments |
| Via covering | Tented except supplied back-side TP openings; preserve these openings |
| Drilling | 425 PTH; no NPTH holes |
| Electrical test | Full test |
| Finished-hole tolerance requiring CAM confirmation | J1 signal holes 1.10 +/-0.05 mm; JP1-JP4 holes 1.02 +/-0.05 mm |
| Confirm Production File | Yes |
| Castellated holes / edge plating / impedance control | No |

The **[fabrication notes](543xVL-007-FABRICATION.txt)** are included in the PCB ZIP.
The bevel is a manufacturing operation; it is not represented by a separate
Gerber layer or simulated in the KiCad renders. Select the order option and
identify the three segments in the order comments.

Suggested order comment:

> MK-543xVL-007, 1.6 mm, 1 oz, green mask, ENIG. Please bevel both faces at
> 30 degrees on the ISA insertion edge and both VLB insertion-edge segments,
> following FABRICATION.txt. Preserve outline, key slot and connector pitch.
> Keep the supplied continuous finger mask windows and 0.12 mm QFP mask dams.
> Do not add order markings in contact areas or shorten fingers further
> without confirmation. Confirm finished holes J1 1.10 +/-0.05 mm and JP1-JP4
> 1.02 +/-0.05 mm. There are no NPTH holes. Preserve the
> eight deliberate back-side testpoint mask openings. Please provide production
> files for review.

The retained revision 003 contact geometry leaves **1.25 mm** between ISA copper and the insertion edge;
the minimum VLB setback remains **1.652 mm**. ISA fingers retain their
trace-side boundary and have **6.497 mm** of copper length. The six mask
windows expose all three tongues on both faces. Visible silk text is at
least 1 mm high with 0.15 mm strokes; unfilled silk outlines are also at
least 0.15 mm wide. The project checks 0.15 mm silk clearance.

Review the factory production files before release: all three bevel segments,
remaining contact length, unchanged key slot/pitch, J1/JP hole sizes and tolerances, continuous mask windows,
QFP mask dams, and the absence of a factory order code on the fingers. Do not
substitute a thicker copper or mask process without checking these dimensions.

JLCPCB uses **ENIG**, not electroplated hard gold, on these contacts. Use this
for occasional insertion; frequent mating needs a hard-gold-capable process.
Revision 007 has passed local CAD and CAM checks but is not a factory-approved
or bench-tested design. Build and test an initial prototype batch.

Manufacturer references, checked 2026-12-13:

- [Gold fingers and required mask openings](https://jlcpcb.com/help/article/jlcpcb-gold-fingers).
- [Copper-setback drawing: approx. 1.13 mm at 1.6 mm / 30 degrees](https://rs.jlcpcb.com/static/image/blog/pcb/copper-setback-definition.png).
- [Rigid PCB capabilities, mask and legend limits](https://jlcpcb.com/capabilities/pcb-capabilities).
- [ENIG versus hard gold at JLCPCB](https://jlcpcb.com/blog/pcb-gold-plating-hard-gold-vs-enig).

## Population-specific paste stencil

For the chosen assembly, use `manufacturing/stencil/` from a newly generated
[configuration kit](../release/README.md). It removes DNP and alternative parts
while preserving the selected U7 DW/NS apertures. The generic PCB archives retain
their full optional paste plots. Fabrication copper, mask, outline and drills
are identical between these population choices. Agree stencil thickness and
process with the assembler; this does not supply a turnkey PCBA placement order.
