# Ordering MK-543xVL-003 from JLCPCB

Use the **003** archives. The older 001/002 archives are retained for history;
they do not contain the JLCPCB contact-area and silkscreen corrections.

For bare PCBs, upload either [DW](543xVL-003-U7-DW.zip) or
[NS](543xVL-003-U7-NS.zip). Their copper, mask, silk, outline and drills are
identical. If ordering a stencil, select the archive matching the U7 package.
The two packages are assembly alternatives on the same PCB.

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
| Via covering | Tented on both sides |
| Electrical test | Full test |
| Confirm Production File | Yes |
| Castellated holes / edge plating / impedance control | No |

The **[fabrication notes](543xVL-003-FABRICATION.txt)** are included in both ZIPs.
The bevel is a manufacturing operation; it is not represented by a separate
Gerber layer or simulated in the KiCad renders. Select the order option and
identify the three segments in the order comments.

Suggested order comment:

> MK-543xVL-003, 1.6 mm, 1 oz, green mask, ENIG. Please bevel both faces at
> 30 degrees on the ISA insertion edge and both VLB insertion-edge segments,
> following FABRICATION.txt. Preserve outline, key slot and connector pitch.
> Keep the supplied continuous finger mask windows and 0.12 mm QFP mask dams.
> Do not add order markings in contact areas or shorten fingers further
> without confirmation. Please provide production files for review.

Revision 003 leaves **1.25 mm** between ISA copper and the insertion edge;
the minimum VLB setback remains **1.652 mm**. ISA fingers retain their
trace-side boundary and have **6.497 mm** of copper length. The six mask
windows expose all three tongues on both faces. Visible silk text is at
least 1 mm high with 0.15 mm strokes; unfilled silk outlines are also at
least 0.15 mm wide. The project checks 0.15 mm silk clearance.

Review the factory production files before release: all three bevel segments,
remaining contact length, unchanged key slot/pitch, continuous mask windows,
QFP mask dams, and the absence of a factory order code on the fingers. Do not
substitute a thicker copper or mask process without checking these dimensions.

JLCPCB uses **ENIG**, not electroplated hard gold, on these contacts. Use this
for occasional insertion; frequent mating needs a hard-gold-capable process.
Revision 003 has passed local CAD and CAM checks but is not a factory-approved
or bench-tested design. Build and test an initial prototype batch.

Manufacturer references, checked 2026-12-13:

- [Gold fingers and required mask openings](https://jlcpcb.com/help/article/jlcpcb-gold-fingers).
- [Copper-setback drawing: approx. 1.13 mm at 1.6 mm / 30 degrees](https://rs.jlcpcb.com/static/image/blog/pcb/copper-setback-definition.png).
- [Rigid PCB capabilities, mask and legend limits](https://jlcpcb.com/capabilities/pcb-capabilities).
- [ENIG versus hard gold at JLCPCB](https://jlcpcb.com/blog/pcb-gold-plating-hard-gold-vs-enig).
