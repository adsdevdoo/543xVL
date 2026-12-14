# MK-543xVL-007 · tools 1.6.1

**Four Samsung KM416C256BJ-6 chips are the recommended standard population.**
They are suitable for the intended 5 V FPM interface and SOJ-40 footprint;
replacement is not required. The original author's working card provides
practical operating evidence. Revision 007 physical tests remain pending.

The zero difference between worst-case GPU/DRAM HIGH limits does not mean that
the GPU outputs only 2.4 V, that actual margin is zero, or that Samsung is
incompatible. The numerical electrical audit and its open qualification items
are preserved. Mosel V53C16256SHK50 remains an experimental preliminary candidate,
not a required replacement or established improvement over Samsung.

This documentation/tooling update carries that guidance into the README and
engineering documents, BOM notes, assembly map, full-kit generator, passport,
printable guide, website and every configuration ZIP. The troubleshooting
wizard also removes stale SW1 instructions and uses only JP4 for revision 007. Standard EPROM and Flash
kits use Samsung; the separately named Mosel kit is experimental.

PCB revision 007, component selections, routing, manufacturing geometry, ROM,
DOS binaries and five renders are unchanged. The release retains four kits,
48 original manufacturer PDFs, 1,152 population cases and 96 stencil recipes.
Previous releases are preserved.

This is a prototype prerelease. CAD/CAM/software checks do not qualify the
physical card's timing, noise margin, supply, factory tolerances or chassis fit.
