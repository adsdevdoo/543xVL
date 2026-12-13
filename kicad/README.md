# MK-543xVL-004 — KiCad 9

Open **[`GD5434.kicad_pro`](GD5434.kicad_pro)** in KiCad 9. This is revision 004,
with corrected VGA/header drills, JLCPCB contact/mask/silk preparation, the reviewed DRC/ERC corrections
and a shared wide/narrow U7 footprint. Use the
[JLCPCB ordering guide](../gerber/ORDERING-JLCPCB.md) for manufacturing settings.
The complete change history is in the main
[PCB Revision History](../readme.md#pcb-revision-history).

![Revision 004 perspective](renders/543xVL-perspective.png)

![Revision 004 bare board](renders/543xVL-bare.png)

![Revision 004 top](renders/543xVL-top.png)

![Revision 004 bottom](renders/543xVL-bottom.png)

## Opening the project

Install KiCad 9 with its standard 3D libraries. The schematic and routed board
use the project-local [`Original.kicad_sym`](Original.kicad_sym) and
[`Original.pretty/`](Original.pretty/) libraries. Their tables use `${KIPRJMOD}`;
standard models use `${KICAD9_3DMODEL_DIR}`. The 129 physical footprints are named
by reference. Preserve these locally modified footprints rather than replacing
them with similarly named standard-library parts.

The [original 001 archive](../gerber/543xVL-001.zip), saved in KiCad 5.1.5,
remains unchanged. The initial migration preserved its copper geometry and
component values. Revision 002 subsequently changes U7 lands, mask, zone fill,
redundant routing and markings as recorded in the reviewed change ledger.
Revision 003 prepared ISA contact ends, continuous contact mask windows and printable
silk. Revision 004 changes 15 J1 signal drills to 1.10 mm and ten jumper-header
drills to 1.02 mm. Routing and electrical connections are retained. See the
[mechanical review](../gerber/MECHANICAL.md) for the selected connectors and tolerances.

## U7 packages and fabrication

U7 is a **74LS245, 5 V octal bidirectional three-state bus transceiver**.
It connects the BIOS ROM data pins to ISA D0-D7. `/MEMR` controls direction and
`/EROM` controls output enable. Populate one of these package options:

| U7 device | Body | Lead pitch | Use this archive |
| --- | --- | --- | --- |
| SN74LS245DW / SN74LS245DWR | Wide SOIC-20, 7.5 x 12.8 mm | 1.27 mm | [004 with DW paste apertures](../gerber/543xVL-004-U7-DW.zip) |
| SN74LS245NSR | Narrow SOP-20, 5.3 x 12.6 mm | 1.27 mm | [004 with NS paste apertures](../gerber/543xVL-004-U7-NS.zip) |

**DB/DBR SSOP-20 and PW TSSOP-20 do not fit.** Their lead pitch is different.
Revision 001 supports only the wide DW package. Package compatibility here does
not qualify substitutions from other logic families such as HC/HCT.

The shared 002/003/004 lands are 2.975 x 0.60 mm, centred at ±4.1875 mm across the package.
They cover both lead spans, extending from ±2.70 to ±5.675 mm. Pin numbering,
component centre, rotation and net assignments are unchanged. The shared lands
needed no rerouting of connected signals; the finished board passes clearance
and connectivity checks. Both outlines are available on F.Fab.

The source PCB omits **U7 only** from F.Paste. Hand solder either package, or use
the export script below for a matching stencil. Do not print paste over the
whole elongated pad or use the DW stencil for the NS part. The exporter adds
20 apertures of 2.0 x 0.60 mm at ±4.65 mm for DW, or 1.7 x 0.60 mm at ±3.55 mm
for NS. It exports the variant's **paste layer only**, retaining the shared
source board for all copper, mask, silk, outline and drill files.

Run from the repository root:

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/export_manufacturing.py --u7-package dw
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/export_manufacturing.py --u7-package ns
```

Each ZIP contains two copper layers, two mask layers, two silkscreen layers,
Edge.Cuts, F.Paste, separate plated/non-plated drill files, assembly notes, and fabrication notes.
The two ZIPs describe the **same PCB**; only U7 paste apertures and the assembly
note differ. Use the [004 BOM](../gerber/543xVL-004.csv) and the main
[assembly notes](../readme.md#assembly-notes) when selecting optional parts.

For U1, the PCB uses 0.04 mm solder-mask expansion and a 0.10 mm minimum web.
The resulting nominal mask dams between adjacent QFP pads are 0.12 mm. Confirm
that the PCB process supports these dimensions. Fit **U8 or U8A1**, never both:
their courtyards intentionally overlap. All other courtyard and electrical
clearance checks remain active.

Package references: [TI SN74LS245 datasheet](https://www.ti.com/lit/ds/symlink/sn74ls245.pdf)
and [TI NS mechanical drawing MSOP002A](https://www.ti.com/lit/ml/msop002a/msop002a.pdf).

## Verification

Checked with **KiCad 9.0.2** on 2026-12-13.

| Check | Revision 004 result |
| --- | --- |
| DRC findings | **0** |
| ERC findings | **0** |
| Unconnected PCB items | **0** |
| PCB-to-schematic parity findings | **0** |
| Missing/mismatched footprint-library findings | **0** |
| Physical components / original values | 129 / all preserved |
| Graphic-only footprints | 2 / preserved |
| Electrical pin groups vs original board | 362 / all identical |
| Track/via objects | 3,857 / 68 redundant objects removed |
| Component positions | All preserved |
| Pad geometry | Preserved except the 20 shared U7 lands, 62 shortened ISA contacts and 25 connector/header drills |
| Zone boundaries | 4 / preserved; copper fills recalculated |
| Board drawings | 108 / revision, selectors and LFB table placement updated |
| IC type labels | All 14 IC footprints labelled |
| IC orientation markers | All 14 checked against pad 1 |
| Electrolytic capacitor labels | All seven labelled with capacity and BOM voltage rating |
| Diode type labels | D1 FDLL457A and D2 TMMBAT42; polarity markings retained |
| Silkscreen | 176 visible texts checked: height >=1 mm, stroke >=0.15 mm; 0.15 mm clearance |
| Contact setbacks | ISA 1.25 mm / VLB >=1.652 mm |
| Contact mask windows | Six, continuous, verified in both PCB and Gerber |
| 3D models | 127 references / resolve with installed standard libraries |

There is **one narrow custom rule** in [`GD5434.kicad_dru`](GD5434.kicad_dru):
the mutually exclusive U8/U8A1 ROM courtyards may overlap. No global DRC/ERC
severity was disabled to achieve these results. The only footprints permitted
to share mask apertures are **J0A1/J0B1**, for the deliberately open, unsoldered
contact areas. All other mask-bridge checks remain active. Before revision 002, the
converted project had 297 DRC and 279 ERC findings; their full disposition is
recorded in the main [revision history](../readme.md#pcb-revision-history).

Evidence:

- Current [DRC](validation/drc.json), [ERC](validation/erc.json),
  [geometry](validation/geometry.json) and [netlist](validation/netlist.json).
- [Connector mechanics](validation/mechanical-004.json),
  [preserved 003 CAD reports](validation/revision-003/),
  [003 change ledger](validation/revision-003-delta.json).
- [004 release checks](validation/release-004.json),
  [JLCPCB geometry](validation/jlcpcb-004.json) and
  [independent Gerber/Excellon checks](validation/manufacturing-004.json).
- [002 ROM/source release evidence](validation/release-002.json); the ROM files
  are unchanged in 004. [Preserved 002 CAD reports](validation/revision-002/).
- [Preserved migration baseline reports](validation/migration-001/).
- [Exact reviewed 004 cumulative delta](validation/revision-004-delta.json),
  [changes from 003](validation/revision-004-changes.json),
  [historical 002 delta](validation/revision-002-delta.json),
  [removed routing objects](validation/removed-routing-002.json) and
  [002 net-name mapping](validation/net-renames-002.json).
- [Initial migration name mapping](validation/net-renames.json) and
  [3D model mapping](model-mapping.json).

The 001 migration renamed 106 generated nets. The ERC corrections renamed nine
more in 002. Both operations matched complete physical `(reference, pin)` sets.
The validator compares the current schematic and board with the original ZIP,
requiring all 129 component values and all 362 pin groups to match. It also
requires geometry differences to match the reviewed 004 delta exactly; it no
longer incorrectly expects all 001 geometry to be unchanged.

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_conversion.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_jlcpcb.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_mechanical.py
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' pcb drc --schematic-parity --exit-code-violations --format json --output kicad/validation/drc.json kicad/GD5434.kicad_pcb
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' sch erc --exit-code-violations --format json --output kicad/validation/erc.json kicad/GD5434.kicad_sch
```

For the independent CAM check, install `gerbonara==1.6.3` in a Python 3.10+
environment and run `python kicad/validate_manufacturing.py`. It checks both
archives, mask-window polygons, copper setbacks, unchanged copper/mask/outline,
and exactly 25 intentional drill changes from 003.

After regenerating the release files, `python kicad/validate_release.py` checks
the BOM/index, original PDF hashes, protected ROM/old archives, local document
links and all four render files. It requires Pillow, PyMuPDF and a Git checkout
containing revision 003 commit `563940b`; it writes `validation/release-004.json`.

**CAD checks do not replace a physical prototype test.** Revision 004, its U7
package alternatives and the rebuilt VLB ROM have not yet been bench-tested.

## Rendering and assembly shown

All four images come directly from KiCad's raytracer at 2,968 pixels wide.
The [render script](render_board.py) records camera, size and lighting settings.
No generated or painted component imagery is used.

```powershell
py -3 kicad/render_board.py
# Bare board (requires the Python bundled with KiCad):
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/render_board.py --bare
# For another KiCad installation:
py -3 kicad/render_board.py --cli 'D:/KiCad/9.0/bin/kicad-cli.exe'
```

The render shows GD5434 with **RAS1**, optional U11, **U8 DIP ROM and socket**,
and the **wide U7**. RAS0, R5 and U8A1 models are hidden; their footprints remain
available. These visibility settings do not set BOM/DNP flags. Follow the
assembly notes to select a population.

The bare-board view uses the same camera and lighting as the populated
perspective. The script removes all component models from a temporary PCB copy;
the source PCB and its model assignments are unchanged.

The four SOJ-40 packages and hidden PLCC alternative use simplified local models
from [`models/generate_models.py`](models/generate_models.py). They show
placement, not manufacturer-qualified mechanical envelopes. Standard IC models
do not include device markings; the PCB silkscreen now identifies their types.
The selected connector/socket drawings are authoritative for procurement; the
generic models do not reproduce every vendor option. The VGA connector model is offset 1.12 mm in model Y to match the footprint's
mounting holes. The oscillator model shows package geometry; buy the BOM's
**5 V** ASL device.
