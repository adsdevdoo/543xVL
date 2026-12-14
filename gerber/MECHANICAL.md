# Revision 006 connector and purchasing review

Checked against the current KiCad board and the archived manufacturer drawings
on **2026-12-14**. The [machine-readable result](../kicad/validation/mechanical-006.json)
contains every connector pad centre, drill size, nominal body envelope and nearby
F.Fab clearance. Run `kicad/validate_mechanical.py` with KiCad 9 Python to repeat it.

## Selected components

| Position | Manufacturer part | Drawing versus PCB | Result / assembly detail |
| --- | --- | --- | --- |
| J1 | Amphenol **L77HDE15SD1CH4FVGA** | 3 x 5 pins; 2.29 mm pitch, 2.54 mm rows, 1.145 mm stagger. Mount spacing: drawing 24.99 mm, PCB 25.00 mm; mount holes 3.20 mm. Largest nominal grid offset after aligning the mount centres: 0.0405 mm, within the drawing's 0.05 mm layout tolerance. | Revision 004 enlarged all 15 signal holes **1.00 -> 1.10 mm**. Copper land sizes, centres, numbers and nets stay unchanged. FVGA has a blue insulator and a shorter pin 9. |
| J1 alternative | Amphenol **L77HDE15SD1CH4R** | Same grid/drill class; 22.22 mm overall depth versus 20.80 mm for FVGA. | Check the different body depth against the bracket/chassis. The generic render is not an exact model of both options. |
| J2 | Samtec **TST-113-01-L-D** | 2 x 13; 2.54 mm grid, 30.48 mm pin span; drawing 0.040 inch holes = PCB **1.016 mm**. Nominal body 40.64 x 9.27 mm. | Fits the nominal board envelope; optional. **Do not append -26**: that removes pin 26. Check pin 1 and key orientation against the actual mating cable. No add-on has been tested. |
| JP1, JP2 | Harwin **M20-9990245** | 1 x 2, 2.54 mm pitch, 0.64 mm square pins. Drawing specifies 1.02 +/-0.05 mm finished holes. | Revision 004 changed two holes per header **1.00 -> 1.02 mm**. Nominal body 5.08 x 2.54 mm; 6.10 mm mating length above a 2.54 mm insulator. |
| JP3 | Harwin **M20-9980345** | 2 x 3, 2.54 mm grid; same pins and hole recommendation. | Revision 004 changed six holes **1.00 -> 1.02 mm**. Nominal body 7.62 x 5.08 mm. Each pair is a separate LFB address strap. |
| JP4 (optional) | Harwin **M20-9990245** | Same 1 x 2 / 2.54 mm grid and 1.02 +/-0.05 mm finished holes as JP1/JP2. | Alternative to SW1: M7566-05 fitted = bank 0; open = bank 1. Requires R104=1k. Two new PTH holes; original holes unchanged. |
| Removable shunts | Harwin **M7566-05** | 2.54 mm pitch; accepts 0.64 mm square pins; nominal body 5.00 x 2.30 mm. | Five supplied in the default purchase BOM; a JP4 population buys six; install only the number needed for the selected IRQ, clock and LFB settings. They do not add PCB footprints. |
| U8 optional socket | Samtec **ICO-628-SGT** | 28 pins, 15.24 mm row spacing, 2.54 mm pitch, 33.02 mm pin span; standard round solder tails nominally 0.51 mm. PCB holes remain **0.80 mm**. Nominal body 35.56 x 17.65 mm. | Replaces the legacy DILB selection. No **-L** locking suffix: locking leads need larger holes. The 0.80 mm hole choice is a tail-clearance assessment, not a Samtec recommended-layout certification. |
| SW1 (optional) | C&K **JS102011SAQN** | Three 1.25 x 2.5 mm SMD pads, 2.5 mm pitch; two 0.90 mm NPTH pegs at 6.8 mm spacing. | Matched to [JS PDF page 5](../datasheets/ck/JS-series-2022.pdf#page=5). Nominal body plus actuator envelope has no F.Fab overlap. Manual access inside the chassis remains unverified. |
| Slot bracket | Keystone **9200-1** | ISA/EISA Type 9 D-sub cutout; HD15 VGA uses the same shell size as DE9. Catalog gives cutout centre 1.962 inch (49.9 mm rounded) from the folded-end datum. | Retained upstream choice. **9200-2 is the displaced PCI version**, not an equivalent. Full chassis fit remains a physical check. |

Original PDFs: [FVGA](../datasheets/amphenol/L77HDE15SD1CH4FVGA.pdf),
[R](../datasheets/amphenol/L77HDE15SD1CH4R.pdf),
[TST drawing](../datasheets/samtec/TST-drawing.pdf) /
[layout](../datasheets/samtec/TST-footprint.pdf),
[M20-999](../datasheets/harwin/M20-999.pdf),
[M20-998](../datasheets/harwin/M20-998.pdf),
[shunts](../datasheets/harwin/M7565-M7571.pdf),
[ICO](../datasheets/samtec/ICO-catalog.pdf),
[bracket catalog, pages 132-134](../datasheets/keystone/computer-brackets.pdf#page=6).

## Clearance and bracket datums

Nominal selected-body envelopes do not intersect another component's F.Fab
outline. Nearest separations are J1 **6.236 mm**, J2 **4.494 mm**, JP1 **1.001 mm**,
JP2 **1.481 mm**, JP3 **12.069 mm**, JP4 **2.047 mm**, the DIP socket **2.955 mm**, and SW1 **3.025 mm**. This is a
2D nominal check against the project's body outlines, not tolerance-stack or
3D cable-access certification. U8A1 is excluded when checking the DIP socket
because the DIP and PLCC assemblies are mutually exclusive.

J1's mounting-post line is X=258.318 mm; the connector centre is Y=81.226 mm.
Using the FVGA drawing's 11.43 mm post-to-flange reference gives nominal flange
X=269.748 mm. The PCB right edge is X=265.430 mm: the flange overhang is therefore
**4.318 mm**. This overhang is intentional in this drawing comparison; moving
the connector to make its front flush with the PCB would change chassis fit.
The nominal front-shell envelope reaches X=275.548 mm. The flange/body are not
expected to remain entirely inside Edge.Cuts.

The slot-bracket drawing and PCB do not share a complete motherboard/chassis
datum. The board-to-case position also depends on ISA/VLB socket engagement,
bracket thickness and screw seating. No exact case/socket model or measured
assembly is present in this repository, so the bracket stack cannot be signed
off from a render. Before ordering a large batch, use a 1:1 PCB printout or a
prototype with the actual J1 and 9200-1 bracket: check both boardlocks, both
4-40 jack screws, cutout clearance, case fixing screw and full ISA/VLB insertion
without bending or forcing the assembly.

## Hole tolerances for fabrication

The revised Excellon sizes are **finished-hole targets**, not instructions for
the factory's pre-plating drill tooling. The Amphenol recommended layout gives
1.10 +/-0.05 mm signal holes; Harwin gives 1.02 +/-0.05 mm header holes. Ask CAM
to confirm these finished ranges (J1 **1.05-1.15 mm**, JP1-JP4 **0.97-1.07 mm**)
when confirming production files. Nominal DRC success does not prove a factory
can hold a requested tolerance. These requirements are included in both ZIPs.

The current DILB drawing calls for 1.0 mm holes and its 28-pin table has been
corrected to 33.02 mm. Do not silently substitute DILB28P-223TLF into the current
0.8 mm U8 footprint. [PCN 25150](../datasheets/amphenol/DILB-PCN25150.pdf) also
records its end-of-life schedule. The selected standard-tail ICO socket avoids
the locking-lead option and leaves the U8 copper/drilling unchanged.

Revision 006 preserves connector positions, existing hole diameters, card
outline, finger pitch and the revision 003 bevel setbacks/mask windows. Those 005 service/Flash/LED circuits and selector holes are retained. Revision
006 changes seven resistor values, with no mechanical changes.
Physical bracket fit, factory CAM acceptance and the assembled card's operation
remain to be tested; this release is a documented prototype build.

## Nominal assembly model and actual-size template

The [mechanical fit study](../mechanical/README.md) includes STEP/FreeCAD models,
a rotatable offline viewer and a two-page 1:1 fit template with dimensions and
source drawings. Simplified connector/bracket solids are inspection aids;
they do not replace a real bracket, chassis, cable or tolerance-stack check.
