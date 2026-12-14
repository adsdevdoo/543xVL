# Mechanical fit study / revision 007

Open the [offline rotatable assembly](viewer.html), download the [STEP assembly](543xVL-007-mechanical.step)
or edit [the FreeCAD model](543xVL-007-mechanical.FCStd). Use the [two-page actual-size template](fit-template-007.pdf)
with printing set to **100% / Actual size**, never Fit. Check its 50 mm bar with a ruler.

The PCB outline and J1 holes come directly from KiCad. J1 is a nominal envelope
based on the [Amphenol revision 2 drawing](../datasheets/amphenol/L77HDE15SD1CH4FVGA.pdf).
The bracket uses the manufacturer's [legacy inch drawing](reference/keystone-brackets-cutouts.pdf),
[original URL](https://www.keyelco.com/pdfs/prod45-compbrkts.pdf), pages 1-3. The
[current catalog](../datasheets/keystone/computer-brackets.pdf), pages 6-7, rounds
the bracket length and cutout position. Compare the actual supplied part.

| Datum | Nominal value |
| --- | --- |
| J1 PCB mounting holes | X=258.318 mm, Y=68.726 / 93.726 mm; 25.00 mm pitch |
| Connector drawing post pitch | 24.99 mm |
| Connector flange | X=269.748 mm; 4.318 mm beyond PCB edge |
| Connector front extent | X=275.548 mm |
| Connector overall depth / flange width | 20.80 +/-0.38 / 30.81 +/-0.38 mm |
| Bracket steel, legacy nominal | 0.032 inch = 0.8128 mm |
| Type-9 cutout screw centres | 0.984 inch = 24.9936 mm |
| Cutout centre from folded-end datum | 1.962 inch = 49.8348 mm |

The model's J1 shell uses the drawing's **inner 16.33 mm span**, not a certified
outer shell envelope. Shell corners, flange thickness, screw heads, bracket
toe and bend radii are simplified. The bracket cutout has sharp simplified
corners. The PCB solid includes the J1 holes, not every drill. These solids
are **inspection aids, not manufacturer CAD or fabrication drawings**.

The modeled solids have zero nominal intersection after placing the threaded
shanks through the bracket holes and screw heads outside the plate. This does
not certify shell clearance or a tolerance stack. The viewer does not contain
a motherboard, chassis, cable hood or screwdriver model. Those dimensions
cannot be inferred from the available drawings. JP4 access is to be checked
on the selected assembly using the [assembly map](../assembly/README.md).

For the physical check, record: actual shell/cutout clearance, connector seating,
both boardlocks, 4-40 screw engagement, cable/screwdriver access, bracket bend
and toe, case fixing screw and full ISA/VLB insertion depth without bending.
Attach observations/photos to the passport's `mechanics` check. No measurement
has been prefilled as a hardware PASS.

Rebuild from the repository root (use the appropriate executable paths):

```sh
# KiCad 9 Python
python mechanical/export_geometry.py
# FreeCAD 1.0 Python with FreeCAD and Part modules
python mechanical/build_model.py
# Ordinary Python with reportlab and pypdf
python mechanical/build_documents.py
python mechanical/check.py
```

`manifest.json` tracks sources and exports. `model-sources.json` prevents new
documentation from silently accepting stale STEP models. The mechanical study
does not modify the manufacturing PCB, its footprints or the main board renders.


The [tolerance report and calculator](../engineering/tolerances.html) now record
manufacturer intervals and missing bounds separately. Nominal fit does not
establish minimum clearance; see [machine-readable inputs](tolerances.json).
