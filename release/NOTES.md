# MK-543xVL-007 · tools 1.8.0

Six additions that can be verified without a physical card:

- DIAG543X 1.5 hardware BitBLT: ten CPU-reference cases, guarded register access,
  bounded timeout and mode restoration. Positive GD5430/GD5434 runs in 86Box;
  separate corruption/timeout negative builds on GD5434.
- Memory-error records linked to GPU/DRAM pins. Ambiguous CPU-word-to-MD mapping
  remains explicit; no unsupported single-chip diagnosis.
- Static ROM/U7, LS38 and F260 model with schematic pin checks and negative cases.
- 116 GPU-to-DRAM receiver paths per GPU population, via transitions, series
  resistors and receiver length spread; delay requires stackup assumptions.
- Population-specific SMD CPL, assembly coordinates and JSON in Python/browser
  kits, plus a pin-1 direction viewer. Factory library rotation review is required.
- Local diagnostic-session comparison, including registers, modes, errors,
  calculated settings, input hashes and test conditions.

Five new offline pages are included in the site, release and kits. The write-test
boot menu includes BLT. README/history, reproducible checks and release/live-site
validation are updated. See engineering/TOOLS-1.8.md for methods and boundaries.

PCB revision remains **007**. No schematic, copper, ROM-image or render change.
Four Samsung KM416C256BJ-6 remain recommended; **replacement is not required**.
Mosel remains experimental. Physical qualification is still
**UNTESTED / REVIEW_REQUIRED**. Emulator/static-model PASS is not a bench result.

The release includes four configuration kits, standalone tools, printable
instructions, diagnostic binary, boot-image builder, evidence and SHA256SUMS.
