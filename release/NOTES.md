MK-543xVL-005 tooling 1.3.0 adds seven tools that can be verified without a
physical card:

- A pinned 86Box/FreeDOS bench: the rebuilt VLB ROM boots on GD5430/GD5434 VLB;
  INFO, AUTO, DEEP, MODES and MODETEST pass on both 2 MiB models.
- Sixteen datasheet-based electrical calculations with test conditions,
  source hashes, topology and explicit open items.
- Bidirectional schematic/component/net selection linked to the PCB map.
- Full browser configuration ZIPs using a hash-pinned library and 192
  stencil recipes, including GPU-dependent RAS straps; Python payload parity.
- Local ROM inspection, byte comparison, readback, bank extraction/packing.
- Four troubleshooting paths that export observations without assigning PASS.
- Git revision/layer comparisons and all-layer source-to-Gerber geometry checks.

The Cirrus bench exposed bank aliasing in DIAG543X 1.2. Version **1.3** checks
VBE bank readback and falls back from 101h to 107h when needed, allowing the
full 2 MiB tests to pass. Original BIOS source/binary bytes are unchanged.

Hardware revision remains **005**. **Electrical audit: REVIEW_REQUIRED.**
Conservative LS38 leakage limits leave R33/R31/R35 HIGH margins unconfirmed;
generic GPU/DRAM limits leave zero HIGH noise margin; filtered VDD drops under
load. Full timing/power/signal-integrity review and physical measurements remain
open. No component substitutions are silently made by this tooling release.
Successful CAD, CAM and emulator checks do not establish physical operation,
factory acceptance or chassis fit.
The compatibility matrix contains no invented hardware results.

Select the EPROM/DW, Flash+JP4/DW or Flash+SW1/NS ZIP; extract it completely.
Each kit includes its configuration, purchase/fit BOMs, ROM programming image,
matching Gerbers, DNP-filtered stencil, documents and offline tools. Flash is
programmed externally. Consult START-HERE.md and the included electrical audit
before assembly. For a custom offline browser kit, save **kit.html** and its
matching **kit-library.zip** together, then choose the library in the page.

Use the separately supplied SHA256SUMS to verify release assets and each kit's
MANIFEST.json/SHA256SUMS for its payload. Mechanical models are documented
nominal inspection aids, not manufacturer CAD or a fabrication approval.
