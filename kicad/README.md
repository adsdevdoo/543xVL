# MK-543xVL-006 — KiCad 9

Open **[`GD5434.kicad_pro`](GD5434.kicad_pro)** in KiCad 9. Revision 006 corrects seven resistor selections in the
[LS38/MID interface and VDD feed](../engineering/ELECTRICAL-006.md).
The 005 service points, power LED, Flash/bank options and JLCPCB geometry remain.
Use the [006 ordering guide](../gerber/ORDERING-JLCPCB.md) and
[assembly map / population generator](../assembly/README.md).
The complete [PCB Revision History](../readme.md#pcb-revision-history) remains
in the main README.

![Revision 006 perspective](renders/543xVL-perspective.png)
![Revision 006 bare board](renders/543xVL-bare.png)
![Revision 006 top](renders/543xVL-top.png)
![Revision 006 bottom](renders/543xVL-bottom.png)

Optional bank-selector populations:
[SW1 slide switch](renders/543xVL-dual-bios.png) ·
[JP4 jumper header](renders/543xVL-jumper-bios.png).

[Printable guide and native CAD PDFs](../docs/README.md) ·
[Full release runner](../release/README.md) · [Physical test passport](../testing/README.md).

## Opening the project

Install KiCad 9 and its standard 3D libraries. The schematic and board use
[`Original.kicad_sym`](Original.kicad_sym) and [`Original.pretty/`](Original.pretty/).
Library tables use `${KIPRJMOD}`; standard models use `${KICAD9_3DMODEL_DIR}`.
The 143 non-graphic footprints are named by reference; two logo footprints are
separate. Preserve the locally modified footprints when editing the project.

The [untouched 001 KiCad 5 archive](../gerber/543xVL-001.zip) remains available.
Revision 002 corrected U7 lands, mask, redundant routing and markings; 003
prepared contact ends, mask windows and silk; 004 corrected J1/header drills.
Revision 005 added the service circuitry and U8 pin-1 selection through R103.
Revision 006 retains all 005 positions, pad geometry and connections; only seven
resistor values and revision markings change.

## U7 packages and fabrication

U7 is a **74LS245, 5 V octal bidirectional three-state bus transceiver**, between
the BIOS ROM and ISA D0-D7. `/MEMR` controls direction; `/EROM` enables outputs.

| U7 device | Body / pitch | Archive |
| --- | --- | --- |
| SN74LS245DW / SN74LS245DWR | Wide SOIC-20, 7.5 x 12.8 mm / 1.27 mm | [006 DW](../gerber/543xVL-006-U7-DW.zip) |
| SN74LS245NSR | Narrow SOP-20, 5.3 x 12.6 mm / 1.27 mm | [006 NS](../gerber/543xVL-006-U7-NS.zip) |

**DB/DBR SSOP-20 and PW TSSOP-20 do not fit.** Revision 001 only supports DW.
This does not approve other logic families such as HC/HCT.
The shared 002–006 copper lands are 2.975 x 0.60 mm at ±4.1875 mm, spanning
±2.70 to ±5.675 mm. Both outlines are on F.Fab; centre, numbering and nets match.

The source PCB omits **U7 only** from F.Paste. Hand solder it or use the matching
export: 20 apertures of 2.0 x 0.60 mm at ±4.65 mm for DW, or 1.7 x 0.60 mm at
±3.55 mm for NS. Never print paste over the whole elongated shared land.
The variant copy is used only for F.Paste; all other layers come from the source.

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/export_manufacturing.py --u7-package dw
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/export_manufacturing.py --u7-package ns
```

Each ZIP contains **13 files**: two copper, two mask, two silk, F.Paste, B.Paste,
Edge.Cuts, PTH and NPTH drill files, and two instruction files. Only F.Paste and
the U7 assembly note differ between DW/NS. The board has **426 PTH + 2 NPTH**;
the 420 previous holes are unchanged, with four vias and two JP4 holes added.
Both variants include SW1 and JP4 footprints. Fit **one selector**, or omit both.
Mask DNP/alternative apertures for the selected population before paste printing;
these files do not describe a turnkey PCBA order.

U1 uses 0.04 mm mask expansion, nominal 0.12 mm dams and a 0.10 mm minimum mask
web. Confirm the process can retain these. Fit U8 **or** U8A1, never both;
their courtyards intentionally overlap. The back-side TP mask openings must stay
exposed; other vias remain tented as plotted. See the fabrication notes in the ZIP.

## Verification

Checked with **KiCad 9.0.2**. Current results:

| Check | Revision 006 |
| --- | --- |
| DRC / ERC / unconnected / schematic parity | **0 / 0 / 0 / 0** |
| Component positions, pad geometry, drills and copper | All **143** preserved from 005 |
| Component value changes | Exactly **7**: R30, R31, R33, R34, R35, R50, R51; no added footprints |
| Schematic/PCB electrical pin groups | **366**, all matching |
| Electrical network | All 005 connections preserved |
| Track/via objects | **3,887**, unchanged from 005 |
| Board outline / zone boundaries | Preserved, including existing filled polygons |
| UUID integrity | IDs remain unique; 005 had corrected the legacy duplicates |
| Silk | 195 visible texts; height >=1 mm, stroke >=0.15 mm, clearance >=0.15 mm |
| Gold-finger setbacks / mask windows | ISA 1.25 mm, VLB >=1.652 mm; six continuous windows |
| Manufacturing | Independent Gerber/Excellon checks, including TP openings and all unchanged holes |

The only custom courtyard exception in [`GD5434.kicad_dru`](GD5434.kicad_dru)
is for mutually exclusive U8/U8A1. No global DRC/ERC severity is disabled.
Only J0A1/J0B1 permit shared mask apertures for their exposed edge contacts.

Run from the repository root with a Git checkout containing baseline 005 commit
`02a1678fb458ff370440ca9836be2122ec7001b9`:

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_revision006.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_jlcpcb.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_mechanical.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_models.py
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' pcb drc --schematic-parity --exit-code-violations --format json --output kicad/validation/drc.json kicad/GD5434.kicad_pcb
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' sch erc --exit-code-violations --format json --output kicad/validation/erc.json kicad/GD5434.kicad_sch
python kicad/validate_manufacturing.py
python kicad/validate_release.py
```

The independent CAM validator requires `gerbonara==1.6.3`; release checks require
Pillow and PyMuPDF in ordinary Python 3.10+. `validate_revision006.py` verifies the exact current change; older audit scripts
remain for their historical boards.
Checks compare geometry with multiplicity, not only legacy UUIDs; verify all
current schematic pin groups; and reject every CAD change except the seven documented resistor values and
revision markings. See [hardware audit](validation/revision-006-changes.json),
[current geometry](validation/geometry.json), [netlist](validation/netlist.json),
[DRC](validation/drc.json), [ERC](validation/erc.json),
[JLCPCB](validation/jlcpcb-006.json), [mechanics](validation/mechanical-006.json),
[models](validation/models-006.json), [CAM](validation/manufacturing-006.json)
and [release checks](validation/release-006.json).

Previous reports remain in [revision-005](validation/revision-005/), [revision-004](validation/revision-004/),
[revision-003](validation/revision-003/), [revision-002](validation/revision-002/)
and [migration-001](validation/migration-001/). Their old clean results do not
substitute for validating the current board.

**Physical testing remains pending:** factory finished-hole confirmation,
actual chassis/bracket fit, and operation of the assembled card, Flash/banks,
rebuilt VLB BIOS and DOS utility on Cirrus hardware.

## Rendering and assembly shown

All images are native KiCad raytraces at 2,968 pixels wide; no component imagery
is painted into them. Camera/lighting settings are in [render_board.py](render_board.py).

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/render_board.py --all
```

Without `--all`, the script regenerates the perspective, top and bottom views.
Use `--bare`, `--dual-bios` or `--bank-jumper` to regenerate just one of the
additional views.

Main populated images show GD5434/RAS1, wide U7 and U8 DIP/socket with the
two-bank Flash option: **JP4 and R104 fitted, SW1 omitted**, R103 selected as
10 kohm. The JP4 header is shown **without a shunt** (bank 1). Optional J2/U11
are also shown for illustration. RAS0, R5 and U8A1 models are hidden.
Only the separate `dual-bios` image shows the SW1/R104 alternative with JP4
omitted. Visibility is set in temporary board copies; the PCB's DNP defaults
and purchasing configuration are unchanged. Use the generator's list.

Bare rendering clears models only in a temporary copy. SOJ-40, PLCC-32 and SW1
use simplified local models generated by [models/generate_models.py](models/generate_models.py).
The installed standard library did not include the SW1 model named by its
footprint, so the local model provides the documented body/actuator envelope.
Models are illustrations, not manufacturer-certified mechanical assemblies;
the [archived drawings](../datasheets/README.md) govern procurement. The generic
ROM model represents either DIP device without chip-specific markings. SW1's
illustrated slider position does not certify which bank is selected.
The VGA model's Y offset is 1.12 mm to align its mounting holes; buy the selected
connector/socket and **5 V ASL** oscillator rather than inferring parts from models.
