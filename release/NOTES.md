# MK-543xVL-007 · tools 1.9.1

One universal PCB download for either supported U7 package:

- `543xVL-007-PCB.zip` contains the nine common copper/mask/silk/outline/drill files and fabrication instructions. It contains no paste layers.
- Wide SN74LS245DW/DWR and narrow SN74LS245NSR share the existing PCB lands. All Python/browser assembly kits now include the same PCB ZIP.
- Population-specific stencils remain under `manufacturing/stencil/` and match the actual U7 package and fitted parts.
- README and the homepage link directly to the current Gerber and preserved revisions 001–007. Revision 000 has no recovered manufacturing files.
- Checks reject differing DW/NS PCB geometry and accidental paste in the PCB-only archive; browser checks cover the current download and revision links.

PCB revision stays **007**. No copper, holes, component values, ROM bytes or renders changed. Samsung KM416C256BJ-6 remains the recommended memory; replacement is not required.

This package retains tools 1.9 functionality, locked dependencies and signed release provenance. Physical qualification remains UNTESTED / REVIEW_REQUIRED.
