# MK-543xVL-007 · tools 1.7.0

Seven additions that can be checked without a physical card:

1. DIAG543X **1.4 REGS** and an offline Cirrus MCLK/memory/refresh/timing decoder.
   Added the original 700-page Alpine technical manual: **49 archived PDFs**.
2. **145 critical networks** with routed totals, branches, vias, pin loads and
   cross-probing to the schematic/PCB.
3. **14 ngspice scenarios** for LS38 release and VDD load steps, with netlists,
   plots and analytical cross-checks. Assumed parasitics are clearly labelled.
4. Independent Gerber/PTH connectivity against **1,103 IPC-D-356 endpoints**
   and **425 plated holes**, with explicit NT1 net-tie handling and fault tests.
5. A hash-pinned FreeDOS floppy/Gotek image builder, boot menu and saved logs.
   Both read-only and VRAM-write menu choices are exercised in 86Box.
6. Mechanical dimension intervals and a worst-case clearance calculator;
   unspecified manufacturer/factory tolerances remain unresolved.
7. Dependency-aware CI, hash-bound evidence reuse, and automated live
   Pages/release/downloaded-kit verification.

The site and configuration ZIPs include six new offline reports. Release assets
include the boot-disk builder, IPC-D-356 and machine-readable reports. The
builder downloads the upstream FreeDOS image locally; our ZIP does not contain
the upstream OS. Both Cirrus emulator models pass all six diagnostic commands.

**Four matching Samsung KM416C256BJ-6 chips remain recommended; replacement is
not required.** Mosel remains an experimental preliminary candidate. Board
revision 007, component choices, copper, manufacturing geometry, original
PCI/VLB BIOS binaries and five renders are unchanged.

This remains a prototype prerelease. Simulation, CAD/CAM and emulator checks
do not establish physical timing/noise/supply margins or connector fit.
Factory tolerance confirmation and actual board tests remain pending.
