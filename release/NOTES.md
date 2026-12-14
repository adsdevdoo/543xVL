# MK-543xVL-007 · tools 1.6.0

Revision 007 removes SW1 completely from the circuit and PCB. JP4 is the only
optional Flash-bank selector. Its position/routing and the 006 electrical fixes
are preserved. Four switch-only segments, one via and two NPTH holes are gone.

Updated DW/NS Gerbers, BOM, assembly map, kit generators, printable documents,
mechanical exports and five native KiCad renders. Old switch configurations are
rejected. There are 135 purchase rows, 425 PTH/no NPTH, 365 matched pin groups,
1,152 population cases and 96 stencil recipes. All 48 archived PDFs are retained.

V53C16256SHK50 remains a preliminary candidate: the final exact specification
was not found. Independent mirrors contain the same Rev. 0.1 (December 1998).
Use the conservative 4.75–5.25 V DC range and 55 ns tRAC; the documentation records
all conflicts and adds conditional four-chip power and page-cycle calculations.

The release remains a prototype prerelease. CAD/CAM/software checks do not
establish real-board electrical margins, timing, supplier provenance, factory
finished-hole acceptance or chassis fit. Original BIOS and DOS sources/binaries
are unchanged; physical qualification remains UNTESTED / REVIEW_REQUIRED.
