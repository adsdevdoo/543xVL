# MK-543xVL-007 assembly kit

Configuration: {{gpu_mpn}}; DRAM {{dram_mpn}} (U2-U5); ROM {{rom}}; U7 {{u7}}; {{boards}} board(s).

Memory: {{dram_note}}
The recommended standard population is four Samsung KM416C256BJ-6 chips. They are suitable for this interface and footprint; replacement is not required. The original author's card provides practical operating evidence. A zero difference between worst-case HIGH limits does not mean zero actual margin or incompatibility. Revision 007 physical tests remain pending; Mosel is experimental.
The PCB/schematic/silkscreen retain the default Samsung marking. For the Mosel option, population.csv identifies the four replacements on the same pads. Read engineering/DRAM-OPTIONS.md before buying or fitting them.

1. Extract this ZIP completely. Open assembly.html locally; it starts with this kit's configuration.
2. Buy from purchase.csv, fit according to population.csv. Configuration changes in the map do not update this ZIP: generate a new kit.
3. Before ordering, review engineering/electrical.html: revision 007 corrects R33/MID resistors and the VDD feed; external MID timing/loading, GPU/DRAM noise margin and measured local VDD remain open. See engineering/ELECTRICAL-006.md. The universal PCB archive is manufacturing/{{gerber}} for either U7 package; confirm the documented JLCPCB hole tolerances. For the stencil use manufacturing/stencil/; its paste files exclude DNP apertures.
4. Read documents/assembly-guide-007.pdf. Set R103 to {{r103}}.
5. Bank selection: {{selector}}. R104 {{r104}}. Change the selector only with power off.
6. Program rom/program.bin ({{image_bytes}} bytes) off-board using the exact device profile. Read back and compare every byte.
7. Set JP1/JP2/JP3 for the actual motherboard/software using the PCB diagram and guide; their settings are not inferred by the generator.
8. Open passport.html, fill identity/measurements, import DOS logs and save the resulting self-contained passport JSON. The printed worksheet and CLI helper remain available.
9. Use mechanical/viewer.html and its actual-size template for connector/bracket inspection; actual chassis fit remains pending.
10. Open engineering/schematic.html for component/net cross-probing, rom.html for whole-device readback comparison, or troubleshooting.html for a measurement plan. These generic engineering views include all design alternatives; population.csv defines this kit's assembly.

ROM SHA-256: {{rom_sha256}}
This is a prototype kit, not a hardware qualification or turnkey PCBA order. Custom ROMs receive structural checks only.
All archived component PDFs are included so DNP datasheet links also work offline. The GitHub instruction link needs a network connection.
The printed guide/drawings show all alternatives; the configuration-specific population.csv is authoritative for what to fit.
MANIFEST.json and SHA256SUMS cover every payload file. Use release/verify_bundle.py from the repository to verify this ZIP.
