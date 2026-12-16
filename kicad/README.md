# MK-543xVL-007 — KiCad 9

Open **[`GD5434.kicad_pro`](GD5434.kicad_pro)** in KiCad 9. Revision 007 removes
SW1, its two locating holes, four exclusive track segments and one via. JP4 is
the only Flash-bank selector. The [006 electrical corrections](../engineering/ELECTRICAL-006.md),
service points, LED and JLCPCB edge geometry are retained.
Use the [007 ordering guide](../gerber/ORDERING-JLCPCB.md) and
[assembly map / population generator](../assembly/README.md).
The complete [PCB Revision History](../readme.md#pcb-revision-history) remains
in the main README.

U2–U5 retain **KM416C256BJ-6**, the suitable and recommended standard Samsung
population. Replacement is not required. The [DRAM notes](../engineering/DRAM-OPTIONS.md)
explain the original author's operating evidence, the worst-case HIGH-margin
calculation and the pending physical tests of revision 007.

![Revision 007 perspective](renders/543xVL-perspective.png)
![Revision 007 bare board](renders/543xVL-bare.png)
![Revision 007 top](renders/543xVL-top.png)
![Revision 007 bottom](renders/543xVL-bottom.png)

[JP4 jumper assembly](renders/543xVL-jumper-bios.png).

[Printable guide and native CAD PDFs](../docs/README.md) ·
[Full release runner](../release/README.md) · [Physical test passport](../testing/README.md).

## Opening the project

Install KiCad 9 and its standard 3D libraries. The schematic and board use
[`Original.kicad_sym`](Original.kicad_sym) and [`Original.pretty/`](Original.pretty/).
Library tables use `${KIPRJMOD}`; standard models use `${KICAD9_3DMODEL_DIR}`.
The 142 non-graphic footprints are named by reference; two logo footprints are
separate. Preserve the locally modified footprints when editing the project.

The [untouched 001 KiCad 5 archive](../gerber/543xVL-001.zip) remains available.
Revision 002 corrected U7 lands, mask, redundant routing and markings; 003
prepared contact ends, mask windows and silk; 004 corrected J1/header drills.
Revision 005 added the service circuitry and U8 pin-1 selection through R103.
Revision 006 changed seven resistor selections. Revision 007 removes only the
SW1 circuit branches; remaining footprints and tracks keep their positions.

## U7 packages and fabrication

U7 is a **74LS245, 5 V octal bidirectional three-state bus transceiver**, between
the BIOS ROM and ISA D0-D7. `/MEMR` controls direction; `/EROM` enables outputs.

Order the **[one universal PCB ZIP](../gerber/543xVL-007-PCB.zip)** for either
of these assembly choices:

| U7 device | Body / pitch |
| --- | --- |
| SN74LS245DW / SN74LS245DWR | Wide SOIC-20, 7.5 x 12.8 mm / 1.27 mm |
| SN74LS245NSR | Narrow SOP-20, 5.3 x 12.6 mm / 1.27 mm |

**DB/DBR SSOP-20 and PW TSSOP-20 do not fit.** Revision 001 only supports DW.
This does not approve other logic families such as HC/HCT.
The shared 002–007 copper lands are 2.975 x 0.60 mm at ±4.1875 mm, spanning
±2.70 to ±5.675 mm. Both outlines are on F.Fab; centre, numbering and nets match.

The source PCB omits **U7 only** from F.Paste. Hand solder it or use the matching
export: 20 apertures of 2.0 x 0.60 mm at ±4.65 mm for DW, or 1.7 x 0.60 mm at
±3.55 mm for NS. Never print paste over the whole elongated shared land.
The variant copy is used only for F.Paste; all other layers come from the source.

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/export_manufacturing.py --u7-package dw
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/export_manufacturing.py --u7-package ns
```

The internal DW/NS stencil-source exports each contain **13 files**: two copper, two mask, two silk, F.Paste, B.Paste,
Edge.Cuts, PTH and NPTH drill files, and two instruction files. Only F.Paste and
the U7 assembly note differ between DW/NS. The board has **425 PTH + 0 NPTH**;
the 420 previous holes are unchanged, with three vias and two JP4 holes added.
Both variants include JP4. Fit it for dual-bank Flash; omit for EPROM.
Mask DNP/alternative apertures for the selected population before paste printing;
these files do not describe a turnkey PCBA order.

After exporting both stencil sources, run `python release/pcb_archive.py`.
It compares all nine fabrication layers and packages them unchanged as
`543xVL-007-PCB.zip` with two instruction files, omitting both paste layers.
All assembly kits use this same PCB ZIP and put their selected paste plots in
`manufacturing/stencil/`.

U1 uses 0.04 mm mask expansion, nominal 0.12 mm dams and a 0.10 mm minimum mask
web. Confirm the process can retain these. Fit U8 **or** U8A1, never both;
their courtyards intentionally overlap. The back-side TP mask openings must stay
exposed; other vias remain tented as plotted. See the fabrication notes in the ZIP.

## Verification

Checked with **KiCad 9.0.2**. Current results:

| Check | Revision 007 |
| --- | --- |
| DRC / ERC / unconnected / schematic parity | **0 / 0 / 0 / 0** |
| Component positions, pad geometry, drills and copper | **142** remaining components preserved from 006; SW1 removed |
| Component value changes | None in 007; seven 006 resistor corrections retained |
| Schematic/PCB electrical pin groups | **365**, all matching |
| Electrical network | Only SW1 endpoints removed; JP4 retained |
| Track/via objects | **3,882**; four SW1 segments and one via removed |
| Board outline / zone boundaries | Boundaries/settings preserved; copper fills regenerated |
| UUID integrity | IDs remain unique; 005 had corrected the legacy duplicates |
| Silk | 193 visible texts; height >=1 mm, stroke >=0.15 mm, clearance >=0.15 mm |
| Gold-finger setbacks / mask windows | ISA 1.25 mm, VLB >=1.652 mm; six continuous windows |
| Manufacturing | Independent Gerber/Excellon checks, including TP openings and all unchanged holes |

The only custom courtyard exception in [`GD5434.kicad_dru`](GD5434.kicad_dru)
is for mutually exclusive U8/U8A1. No global DRC/ERC severity is disabled.
Only J0A1/J0B1 permit shared mask apertures for their exposed edge contacts.

Run from the repository root with a Git checkout containing baseline 006 commit
`89627fea8d4328da19e83669d5d7555d83299fb0`:

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_revision007.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_jlcpcb.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_mechanical.py
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_models.py
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' pcb drc --schematic-parity --exit-code-violations --format json --output kicad/validation/drc.json kicad/GD5434.kicad_pcb
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' sch erc --exit-code-violations --format json --output kicad/validation/erc.json kicad/GD5434.kicad_sch
python kicad/validate_manufacturing.py
python kicad/validate_release.py
```

The independent CAM validator requires `gerbonara==1.6.3`; release checks require
Pillow and PyMuPDF in ordinary Python 3.10+. `validate_revision007.py` verifies the exact current change; older audit scripts
remain for their historical boards.
Checks compare geometry with multiplicity, not only legacy UUIDs; verify all
current schematic pin groups; and reject every CAD change except the seven documented resistor values and
revision markings. See [hardware audit](validation/revision-007-changes.json),
[current geometry](validation/geometry.json), [netlist](validation/netlist.json),
[DRC](validation/drc.json), [ERC](validation/erc.json),
[JLCPCB](validation/jlcpcb-007.json), [mechanics](validation/mechanical-007.json),
[models](validation/models-007.json), [CAM](validation/manufacturing-007.json)
and [release checks](validation/release-007.json).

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
Use `--bare` or `--bank-jumper` to regenerate just one of the
additional views.

Main populated images show GD5434/RAS1, wide U7 and U8 DIP/socket with the
two-bank Flash option: **JP4 and R104 fitted**, R103 selected as
10 kohm. The JP4 header is shown **without a shunt** (bank 1). Optional J2/U11
are also shown for illustration. RAS0, R5 and U8A1 models are hidden.
Visibility is set in temporary copies; source DNP defaults and purchase rules
remain authoritative. Bare rendering clears models only in a temporary copy.
SOJ-40 and PLCC-32 use simplified local models. All models are illustrations;
the [archived drawings](../datasheets/README.md) govern procurement. The generic
ROM model represents either DIP device without chip-specific markings.
The VGA model's Y offset is 1.12 mm to align its mounting holes; buy the selected
connector/socket and **5 V ASL** oscillator rather than inferring parts from models.
