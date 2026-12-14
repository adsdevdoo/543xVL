MK-543xVL-006 / tools 1.4.0 corrects the LS38/MID interface and VDD feed.

- R33/R31/R35 become 4.7k; R30/R34 become 100 ohm together with the MID pull-ups.
  Internal R33 DC margin passes. External MID loading/edges remain conditional.
- R50/R51 become CRCW12060000Z0EAHP, <=5 milliohm each. At the 0.5 A scenario,
  component-only drop is <=1.25 mV instead of nominal 250 mV.
- Pin-specific GPU/DRAM drive/load tracing covers 85 signals in each GPU population.
  Higher drive does not raise the guaranteed 2.4 V HIGH; positive noise margin
  remains unproven. No speculative memory buffer or BIOS changes are included.
- Updated schematic/PCB/BOM, 18 calculations, passport/printable guide, six native
  renders, both Gerber variants, configuration kits, site and revision comparison.
- Exact structural audit: only seven resistor values and revision markings;
  all 143 components, copper/pads/drills/positions and 366 nets retain 005 geometry.
  The 47 archived manufacturer PDFs and previous release archives are preserved.

Electrical qualification remains REVIEW_REQUIRED: actual GPU/DRAM levels/timing,
MID display/cable behaviour, VDD startup/ripple/IR drop, analogue performance and
physical mechanics/factory tolerances still require validation. This is a prerelease
prototype, not a production-qualified board. No physical PASS has been invented.

Original PCI/VLB BIOS sources/images and DIAG543X 1.3 are unchanged. The existing
original-tool and GD5430/GD5434 86Box tests are retained in the release pipeline.
See engineering/ELECTRICAL-006.md and the README PCB Revision History for details.

SHA256SUMS covers every attached asset. Choose a configuration-specific kit, or
use kit.html with its matching kit-library.zip; do not mix revisions or libraries.
