# MK-543xVL-007 · tools 1.9.0

Six additions verified without a physical board:

- ROM/U7/ISA transition envelopes with explicit unknown DIR timing and assumptions.
- DIAG543X 1.6: BLTEXT, 64 seeded overlap/bank-boundary cases and full 128 KiB guards.
- BIOS: 14 functional text/cursor/scroll/font/DAC/pixel cases; five injected failure tests.
- Actual original-ROM I/O traces on GD5430/GD5434, checked against opcodes and original LINK/ASM lines.
- Eight defects in copies of PCB/Gerber/Excellon/kit files; semantic placement validation beyond checksums.
- Locked dependencies/Actions, build-environment metadata and GitHub/Sigstore signed provenance for every release payload.

Four new offline viewers, 28 homepage tools/documents, updated printable guide,
boot menu and four configuration kits. Original TASM/LINK ROM builds retain
byte-for-byte equality; no PCB, BOM, ROM-image or render change.

PCB remains **007**. Samsung KM416C256BJ-6 remains recommended;
**replacement is not required**. Physical qualification is still
**UNTESTED / REVIEW_REQUIRED**. Emulator/model/checker PASS is not a bench result.

See engineering/TOOLS-1.9.md for sources, reproduction and limits.
Verify the complete download with SHA256SUMS and `python release/provenance.py DIR`.
