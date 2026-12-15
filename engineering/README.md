# Engineering workbench 1.9.0

Revision **007** removes SW1 and its exclusive copper branches; JP4 is retained.
The seven resistor corrections introduced in 006 and BIOS bytes are preserved.
See the [complete electrical review](ELECTRICAL-006.md).
[Open the published workbench](https://adsdevdoo.github.io/543xVL/).
Self-contained HTML tools work from disk; the complete-kit generator additionally
needs its matching `kit-library.zip` (the generator shows the current download size).

| Tool | What it checks / produces |
| --- | --- |
| [86Box bench](../emulator/README.md) | Boots the original-source VLB ROM on GD5430 and GD5434 VLB models and records actual FreeDOS diagnostic logs. |
| [Electrical audit](electrical.html) | Explicit manufacturer limits, calculations, full population-specific endpoint lists and unresolved margins. |
| [Schematic ↔ PCB](schematic.html) | Native KiCad SVG, 148 symbol units and 365 nets. Components, pins and wires cross-probe into the existing map in both directions, including DNP endpoints. |
| [Complete kit generator](https://adsdevdoo.github.io/543xVL/kit.html) | Browser ZIP containing the same configuration payload as the Python generator; uses 96 stencil recipes including the GPU-dependent RAS strap. |
| [ROM inspector](rom.html) | Checks 32/64 KiB headers, declared sizes, checksum, SHA-256 and known images; compares the entire readback, exports 32 KiB banks or a 64 KiB two-bank image. |
| [Troubleshooting wizard](troubleshooting.html) | Four symptom paths, linked circuit locations and explicit observations. Exports a log or adds notes to a board passport. |
| [Revision comparison](revision-diff.html) | Example 006 → 007; footprints, values, nets, drills, tracks/vias, silk, zones and BOM, native layer overlays and source/Gerber comparison. |

No input file is uploaded by these tools. The map's bought/fitted state remains
local to the browser. External datasheet/source links need a network connection.

## Electrical audit

**The audit is REVIEW_REQUIRED, not a complete electrical sign-off.**
[electrical.json](electrical.json) contains 24 bounded calculations, source PDF
pages/hashes, conditions and endpoint lists for DIP, PLCC and Flash populations.
[electrical-limits.json](electrical-limits.json) records the transcribed limits;
recalculate with `python engineering/electrical.py`.

Positive checks include the Flash A15 divider with resistor tolerance/TCR and
input leakage, ROM-to-U7 DC loading, EROM loading and the U14-to-GPU logic path.
Other checks are conditional or open:

* **R33 = 4.7k:** the bounded internal LS38 HIGH/LOW DC check passes;
  minimum calculated HIGH is 3.367 V, compared with 1.808 V for the old 10k.
* **R31/R35 = 4.7k, R30/R34 = 100 ohm:** coordinated MID changes restore
  calculated HIGH/LOW under an explicit external-device profile. Cable timing,
  monitor loading and J2 coexistence remain conditional.
* **GPU → DRAM:** pin-specific drive is now checked: 8 mA MD and 12 mA
  address/control, with actual termination/strap topology. Those current limits
  do not increase the 2.4 V guaranteed HIGH. Positive HIGH noise margin remains
  unproven from these worst-case limits for Samsung. **KM416C256BJ-6 remains
  suitable and recommended for the standard build; replacement is not required.**
  This calculation does not establish incompatibility or zero actual margin.
  The original author's card worked; revision 007 still needs physical tests.
  Experimental V53C16256SHK50 uses VIH=2.0 V and
  gives a conditional 0.399 V HIGH / 0.299 V LOW margin after series drop.
  All 40 pin functions match; the preliminary PDF conflicts and hardware
  checks remain open. See [DRAM options](DRAM-OPTIONS.md). No buffer/BIOS change is made.
* **VDD:** both R50/R51 become specified <=5 milliohm HP jumpers. Component-only
  drop is <=1.25 mV at the 0.5 A scenario. Local VDD must still measure
  4.75..5.25 V including ripple; PCB/contact drop and maximum current are unknown.
* **Timing:** the selected ROM speed plus U7 gives local address-path estimates
  of 82 ns (Flash) or 112 ns (100 ns EPROM), but the LS245 AC table is specified
  only at 5 V / 25 °C. ISA access/turnaround, programmable DRAM timings, MCLK,
  parasitic loading and the complete temperature envelope remain unclosed.

The analysis distinguishes specified limits, conservative bounds, test-condition
restrictions and missing data. It does not extrapolate an absolute maximum rating
into an operating guarantee or label all 365 nets electrically qualified.
Resolve these findings before treating the design as ready for a production order.

## Browser kits

Build the matching offline library/page with:

```powershell
python release/build_browser_library.py
```

Open `release/generated/browser-kit/kit.html`, load its `kit-library.zip`, select
the complete GPU marking and population, and download the kit. From the website
the library can be fetched directly. The page checks the library's SHA-256,
every payload hash and ZIP CRC before use. It fails closed on a mismatched version.
Current Chrome/Edge with native `DecompressionStream('deflate-raw')` are required.
The output uses stored ZIP entries for portability, so it is larger than the
Python ZIP; binary payloads/CSVs and parsed JSON configurations are equivalent.

Custom banks must be valid 32 KiB images. A separate bank 1 requires two-bank Flash.
Without custom files the original rebuilt VLB image is used, duplicated for Flash.
All 49 archived PDFs remain included, as do matching DW/NS Gerbers, DNP-filtered
paste, instructions, printable guides, diagnostic and preset map/passport.
After changing options, generate a new ZIP. Verify a downloaded browser kit with:

```powershell
python release/verify_bundle.py downloaded-kit.zip
```

## Revision comparisons

The default compares immutable revision-005 commit
`02a1678fb458ff370440ca9836be2122ec7001b9` with `WORKTREE` (current 007 source).
The working-tree endpoint is explicitly labelled and bound to PCB/BOM SHA-256;
it is not presented as an immutable commit. You can also compare two Git commits
containing supported KiCad 9 revisions 004/005/007:

```powershell
python engineering/revision_diff.py --before COMMIT_A --after COMMIT_B --output comparison.html
python engineering/revision_diff.py --before COMMIT_A --after COMMIT_B --gerber candidate.zip --u7-package ns --output comparison.html
```

The tool reads Git objects (or the explicitly selected current tree) without
checkout or running old code. UUID-only changes
are ignored; actual placement, pad geometry/connectivity, silk, copper objects,
zone definitions/fills and BOM changes are retained. Gerber verification rebuilds
the **after** source and compares all plotted primitives, drill geometry, order
and polarity at 0.00001 mm normalization precision. It excludes timestamps,
generator metadata and `.txt` instructions; a missing/different layer returns a
nonzero exit code. Bottom overlays use the same board coordinate system, not a
mirrored physical bottom view. Review the numeric report as well as the overlay.
The old 004 archive lacks B.Paste; choosing it as the **after** archive therefore
reports MISSING_LAYER against a current exporter that includes both paste sides.

## Regeneration and tests

```powershell
python engineering/export_schematic.py
python engineering/electrical.py
python engineering/build_web.py
python engineering/revision_diff.py
python -m unittest discover -s release/tests -v
node engineering/test_browser.cjs
```

KiCad 9 CLI/Python and `release/requirements.txt` are required for CAD/CAM exports;
Node/Playwright is required for browser tests. `release/run.py` runs the complete
sequence, rebuilds the library and site, and checks both the standalone tools
and generated kits. Source, derivative and emulator-evidence hashes prevent
silently publishing stale project data.

Revision 007 removes SW1 and preserves the 006 electrical corrections. The audit
now has 24 calculation rows, including conditional Mosel four-chip supply and
page-cycle budgets. Only the preliminary SH Rev. 0.1 was found; the
[document audit](DRAM-OPTIONS.md) distinguishes evidence from interpretation.


Tools 1.7: [registers, routing, simulation, independent CAM, boot disk, tolerances and CI](../engineering/TOOLS-1.7.md).

## Tools 1.8

[Six additions, methods and repeatable checks](TOOLS-1.8.md): hardware BitBLT,
memory fault candidates, static bus logic, receiver paths, population CPL and
session comparison. All five new pages work offline and are included in kits.

## Tools 1.9

[Six additions and full methods](TOOLS-1.9.md): temporal ROM/U7/ISA envelopes,
64-case BitBLT, 14-case BIOS suite, real original-ROM trace, eight real-file
mutations and locked/signed releases. New offline viewers: [timing](bus-timing.html),
[diagnostics](diagnostic-coverage.html), [trace](rom-trace.html), [mutations](mutations.html).
Physical status remains REVIEW_REQUIRED; Samsung replacement is not required.
