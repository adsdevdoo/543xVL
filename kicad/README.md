# 543xVL revision 001 — KiCad 9

Open **[`GD5434.kicad_pro`](GD5434.kicad_pro)** in KiCad 9. This directory contains
the converted schematic and routed PCB, project-local symbol/footprint libraries,
3D models for the previously missing memory packages, and checked renders.
Converted and verified with **KiCad 9.0.2** on 2026-12-13.

![Three-quarter raytraced view](renders/543xVL-perspective.png)

[Top view](renders/543xVL-top.png) · [Bottom view](renders/543xVL-bottom.png)

## Opening the project

Install KiCad 9 with the standard 3D model libraries, then open the project file.
The PCB and schematic do not require the original author's personal libraries:

- [`GD5434.kicad_sch`](GD5434.kicad_sch) contains the converted schematic and
  embedded copies of the original symbols.
- [`Original.kicad_sym`](Original.kicad_sym) was converted from the archived
  `GD5434-cache.lib`, preserving the original custom symbols and pin definitions.
- [`Original.pretty/`](Original.pretty/) contains 129 footprints copied from the
  routed board. Each is named after its reference so local edits are preserved.
  Do not replace these with similarly named current standard-library footprints.
- [`sym-lib-table`](sym-lib-table) and [`fp-lib-table`](fp-lib-table) use relative
  `${KIPRJMOD}` paths. Standard models use `${KICAD9_3DMODEL_DIR}`.

The untouched [original KiCad 5 archive](../gerber/543xVL-001.zip) remains in the
repository. Its board was saved in KiCad 5.1.5 format. The new schematic was
saved by the KiCad 9 editor after binding its symbols to the archived cache;
the PCB and footprint library were saved by the KiCad 9 `pcbnew` API.

## What changed during conversion

The migration preserves the routed geometry and electrical connections. It also
updates format-dependent metadata:

- 106 net names were synchronized with KiCad 9's schematic naming, using exact
  equality of their `(reference, pin)` sets. The [name mapping](validation/net-renames.json)
  records every change. Associated netclass patterns were renamed too.
- Footprint-to-symbol paths now include the new schematic root UUID.
- The two graphic-only logo footprints have unique hidden references and UUIDs
  and are marked board-only. They are excluded from BOM and placement files.
- The schematic's BOM flags for PCB-edge connectors J0A1/J0B1 and copper net-tie
  NT1 now agree with the existing board flags.
- Old model paths were updated. The VGA connector model uses the current
  2.29 x 2.54 mm socket model, offset by 1.12 mm in model Y to align its mounting
  holes with the locally modified footprint. The oscillator model depicts the
  shared package geometry; use the **5 V** device specified in the BOM.

## Verification

The geometry comparison reads the original board directly from the ZIP. It
normalizes renamed nets by their unchanged physical pin groups, then checks
footprint/pad positions and dimensions, tracks/vias, board drawings and zone
boundaries. No tracks were rerouted and no zones were refilled during migration.
KiCad warns that the legacy fill strategy is imported on a best-effort basis;
zone boundary equality is not a claim of bit-identical historical Gerber output.

| Check | Result |
| --- | --- |
| Physical components / original values | 129 / all preserved |
| Graphic-only footprints | 2 / preserved |
| Electrical net pin groups | 362 / all identical to the original board |
| Track segments and vias | 3,925 / unchanged |
| Board drawings | 108 / unchanged |
| Zone boundaries | 4 / unchanged |
| Unconnected PCB items reported by DRC | **0** |
| PCB-to-schematic parity issues | **0** |
| Missing/mismatched footprint-library warnings | **0** |
| 3D model paths | 127 references / all resolve with standard libraries installed |

Evidence: [geometry](validation/geometry.json), [netlist](validation/netlist.json),
[DRC including schematic parity](validation/drc.json), [ERC](validation/erc.json),
and [model references](model-mapping.json).

**This is not a DRC/ERC-clean redesign.** KiCad 9 reports the following remaining
design-rule findings on the preserved geometry. No rule severities or exclusions
were changed to hide them.

| DRC finding | Count |
| --- | ---: |
| Solder-mask bridges | 199 |
| Clearance violations | 36 |
| Overlapping courtyards (alternative DIP/PLCC ROM positions) | 1 |
| Dangling track / via warnings | 31 / 12 |
| Silkscreen edge / copper warnings | 13 / 2 |
| Text height / back-side text warnings | 2 / 1 |
| **Total** | **297: 236 errors, 61 warnings** |

The schematic ERC report has **279 findings: 52 errors and 227 warnings**,
including 216 bus-membership warnings from the legacy bus drawing conventions,
unconnected pins/wires/labels and undriven signal/power inputs. These need a
separate electrical/design review before treating this conversion as a newly
qualified manufacturing release. The existing net connections were preserved.

To repeat the preservation check from the repository root on Windows:

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' kicad/validate_conversion.py
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' pcb drc --schematic-parity --format json --output kicad/validation/drc.json kicad/GD5434.kicad_pcb
& 'C:/Program Files/KiCad/9.0/bin/kicad-cli.exe' sch erc --format json --output kicad/validation/erc.json kicad/GD5434.kicad_sch
```

`validate_conversion.py` fails on geometry or connectivity differences. The
KiCad commands above write reports even when violations exist; add
`--exit-code-violations` to make violations return a nonzero exit status.

## Rendering and assembly shown

The images are produced directly by KiCad 9's raytracer at 2,968 pixels wide,
with shadows and antialiasing. No image generator or painted component geometry
is used. The angled view is orthographic. The [render script](render_board.py)
records the camera, resolution and lighting settings; installed color-theme
settings can affect appearance. See the [KiCad 9 CLI reference](https://docs.kicad.org/9.0/en/cli/cli.html#pcb_render).

```powershell
py -3 kicad/render_board.py
# If KiCad is installed elsewhere:
py -3 kicad/render_board.py --cli 'D:/KiCad/9.0/bin/kicad-cli.exe'
```

The illustrated population is GD5434 with **RAS1**, the optional U11 EEPROM,
and **U8 DIP-28 ROM plus socket**. RAS0, R5 and the overlapping U8A1 PLCC model
are hidden in 3D; their footprints and schematic connections remain available
for the other assembly choices. This visibility choice does not set BOM/DNP
flags. Follow the [assembly notes](../readme.md#assembly-notes), not model
visibility, when preparing an assembly BOM.

The four SOJ-40 chips and hidden PLCC-32 alternative use simplified local models
generated by [`models/generate_models.py`](models/generate_models.py). They
illustrate package placement, not a manufacturer-qualified mechanical envelope.
All other models come from the installed KiCad standard library; they are not
redistributed here. Standard IC package models do not include chip markings.
