# Engineering workbench 1.3.0

These tools extend PCB **005** without changing its copper, components or BIOS.
[Open the published workbench](https://adsdevdoo.github.io/543xVL/).
Self-contained HTML tools work from disk; the complete-kit generator additionally
needs its matching `kit-library.zip` (about 33 MiB compressed).

| Tool | What it checks / produces |
| --- | --- |
| [86Box bench](../emulator/README.md) | Boots the original-source VLB ROM on GD5430 and GD5434 VLB models and records actual FreeDOS diagnostic logs. |
| [Electrical audit](electrical.html) | Explicit manufacturer limits, calculations, full population-specific endpoint lists and unresolved margins. |
| [Schematic ↔ PCB](schematic.html) | Native KiCad SVG, 149 symbol units and 366 nets. Components, pins and wires cross-probe into the existing map in both directions, including DNP endpoints. |
| [Complete kit generator](https://adsdevdoo.github.io/543xVL/kit.html) | Browser ZIP containing the same configuration payload as the Python generator; uses 192 stencil recipes including the GPU-dependent RAS strap. |
| [ROM inspector](rom.html) | Checks 32/64 KiB headers, declared sizes, checksum, SHA-256 and known images; compares the entire readback, exports 32 KiB banks or a 64 KiB two-bank image. |
| [Troubleshooting wizard](troubleshooting.html) | Four symptom paths, linked circuit locations and explicit observations. Exports a log or adds notes to a board passport. |
| [Revision comparison](revision-diff.html) | Example 004 → 005; footprints, values, nets, drills, tracks/vias, silk, zones and BOM, native layer overlays and source/Gerber comparison. |

No input file is uploaded by these tools. The map's bought/fitted state remains
local to the browser. External datasheet/source links need a network connection.

## Electrical audit

**The audit is REVIEW_REQUIRED, not a complete electrical sign-off.**
[electrical.json](electrical.json) contains 16 bounded calculations, source PDF
pages/hashes, conditions and endpoint lists for DIP, PLCC and Flash populations.
[electrical-limits.json](electrical-limits.json) records the transcribed limits;
recalculate with `python engineering/electrical.py`.

Positive checks include the Flash A15 divider with resistor tolerance/TCR and
input leakage, ROM-to-U7 DC loading, EROM loading and the U14-to-GPU logic path.
Other checks are conditional or open:

* **R33 = 10k:** with LS38 maximum off-state leakage (250 µA at the datasheet's
  5.5 V test point) and two input loads, the conservative HIGH bound falls below
  the 2 V input threshold. A 4.7k candidate restores calculated margin under the
  same assumptions. This release records the design review; it does **not**
  silently change the 005 BOM or claim a measured failure.
* **R31/R35 = 12k:** the same conservative leakage bound does not establish a
  HIGH margin even before adding monitor/cable loading. Review the complete
  MID/DDC interface, including external pull-ups, before selecting a change.
* **GPU → DRAM:** generic VOH minimum 2.4 V equals Samsung VIH minimum 2.4 V.
  A positive noise margin requires pin-specific drive information and waveform
  validation; reverse-direction margins are positive under the stated loads.
* **VDD via R50 || R51:** the nominal 0.5-ohm feed causes load-dependent voltage
  drop. A 4.75 V input does not guarantee 4.75 V at the GPU. Measure the actual
  VDD rail; the nominal-frequency ICC table is not a guaranteed maximum branch
  current. TP1 alone is insufficient for this check.
* **Timing:** the selected ROM speed plus U7 gives local address-path estimates
  of 82 ns (Flash) or 112 ns (100 ns EPROM), but the LS245 AC table is specified
  only at 5 V / 25 °C. ISA access/turnaround, programmable DRAM timings, MCLK,
  parasitic loading and the complete temperature envelope remain unclosed.

The analysis distinguishes specified limits, conservative bounds, test-condition
restrictions and missing data. It does not extrapolate an absolute maximum rating
into an operating guarantee or label all 366 nets electrically qualified.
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
All 47 component PDFs remain included, as do matching DW/NS Gerbers, DNP-filtered
paste, instructions, printable guides, diagnostic and preset map/passport.
After changing options, generate a new ZIP. Verify a downloaded browser kit with:

```powershell
python release/verify_bundle.py downloaded-kit.zip
```

## Revision comparisons

The example compares immutable revision-004 commit
`03733dbb5a83b9ace5f4edd46fac8e6c2945c310` with `v005-tools-1.2.0` (hardware 005).
Compare any two commits containing supported KiCad 9 revisions 004/005:

```powershell
python engineering/revision_diff.py --before COMMIT_A --after COMMIT_B --output comparison.html
python engineering/revision_diff.py --before COMMIT_A --after COMMIT_B --gerber candidate.zip --u7-package ns --output comparison.html
```

The tool reads Git objects without checkout or running old code. UUID-only changes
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
