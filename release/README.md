# Configuration kits and verified releases

Build a complete kit from the [assembly map's](../assembly/README.md) exported
configuration, or specify options directly. Packaging requires Python 3.10+,
`gerbonara==1.6.3` and `pypdf>=5,<7`; install `release/requirements.txt` for the
complete build/check environment. KiCad is needed to regenerate CAD exports.

```sh
python release/bundle.py --config configuration.json --output release/generated/my-kit.zip
python release/bundle.py --rom flash --dual-bios --bank-select jumper --u7 dw --output release/generated/flash-jp4.zip
python release/bundle.py --rom flash --dual-bios --bank-select jumper --u7 ns --output release/generated/flash-jp4-ns.zip
python release/verify_bundle.py release/generated/flash-jp4.zip
```

The options and constraints match [generate.py](../assembly/generate.py).
Explicit command-line options override the JSON. Use `--gpu-mpn` for the actual
GD5430/GD5440 donor marking. No donor compatibility is inferred.

Each ZIP includes:

- Configuration JSON, grouped purchase CSV and full fit/DNP CSV.
- One universal PCB Gerber archive for either U7 package, plus fabrication/ordering instructions.
- `manufacturing/stencil/`: front/back paste filtered for the selected population,
  unchanged outline, and `stencil.json` with aperture counts per fitted reference.
- `rom/program.bin`: **32 KiB for EPROM**, **64 KiB for Flash**, plus bank images
  and hashes. The default is the rebuilt Alpine 1.10B **VL/ISA** BIOS. Flash
  duplicates it into both banks unless an explicit second image is supplied.
- Printable guide, schematic, both mounting sides and blank test worksheet.
- DIAG543X.COM, report converter, passport helper and configuration-specific
  blank passport plus its offline browser editor. There are no fabricated physical test results.
- Mechanical STEP/FreeCAD study, rotatable viewer and 1:1 fit template; an empty
  compatibility matrix with instructions for publishing reviewed physical evidence.
- A self-contained assembly map preset to the kit configuration, and all
  archived component PDFs so links still work when showing DNP alternatives.
- `START-HERE.md`, `MANIFEST.json` and `SHA256SUMS`. The manifest records source
  commit, worktree state, CAD/BOM source hashes and every payload's size/hash.

Extract the whole ZIP before opening `assembly.html`. Parts PDF links work
offline; links to repository instructions/build sources need internet. Changing
map controls does **not** modify the kit's files. Generate another kit after
changing the configuration. Use the kit's **manufacturing/stencil/** plots for
its selected population. The common `543xVL-007-PCB.zip` includes only PCB
fabrication layers and instructions. DW/NS source exports are retained for
stencil generation; the actual U7 selection does not change the ordered PCB.

Custom images are explicit:

```sh
python release/bundle.py --rom flash --dual-bios --bank0 first.bin --bank1 second.bin --output release/generated/custom.zip
```

Each input must be 32768 bytes, have the `55 AA 40` header and a zero byte
checksum. These are structural checks only; they do not establish chipset,
VLB or motherboard compatibility. A separate bank 1 is rejected unless
two-bank Flash is selected. Flash programming is external, followed by a
whole-device readback comparison. Change bank selection only with power off.

## Full local release check

Install KiCad 9 with its Python modules, Node.js, Playwright/Chromium and the
Python dependencies. For example, in a virtual environment:

```sh
python -m pip install --require-hashes -r release/requirements.lock
npm ci --prefix release --ignore-scripts
node release/node_modules/playwright/cli.js install chromium
python release/run.py --offline
```

The original DOS tools must already be cached for `--offline`; omit it for
hash-verified downloads. The full original-tool build runs on Windows. You
can select a nonstandard KiCad install with `--cli` and `--kicad-python`.
`CHROME_PATH` selects an existing Chrome; `PLAYWRIGHT_MODULE` selects an
existing Node package (set it to the absolute `release/node_modules/playwright` path). No 3D library is needed unless you regenerate renders.

The runner fails on fresh ERC/DRC violations, schematic/PCB parity or geometry
differences, manufacturing checks, BOM/datasheet inconsistencies, ROM build
mismatches, diagnostic tests, browser tests, stale map/PDF sources, invalid
kit manifests or broken local documentation links. It regenerates the 007
Gerbers, map, PDFs and validation evidence; inspect these working-tree changes
before committing. It does not rewrite PCB routing or older release archives.

Successful runs create four representative ZIPs (Samsung EPROM/DW, Flash+JP4/DW,
Flash+JP4/NS, and Mosel Flash+JP4/DW), logs and `pipeline.json` in ignored `release/generated/`.
An error leaves a FAIL report and the stage log; do not distribute its partial
outputs as a completed release.

## GitHub Actions

[Verify and package revision 007](../.github/workflows/release-checks.yml) runs
on pushes to main, pull requests and manual dispatch. Its Windows job rebuilds
PCI/VLB ROMs and DIAG543X with original hash-pinned TASM/LINK tools, checks the
published diagnostic binary, runs DOSBox-X regressions, then boots both Cirrus
VLB models in the pinned 86Box bench. Its dependent Ubuntu job imports the fresh
Cirrus evidence, verifies its hashes, and
installs KiCad 9, runs fresh CAD/CAM/software/document checks and packages kits.
The classifier runs the Windows build and ROM traces when DOS sources, build
tools or emulator inputs change. Documentation, packaging code and a tooling
version bump do not rebuild unchanged ROMs. The Linux runner's `--prebuilt-dos`
flag verifies fresh Windows evidence or the unchanged committed evidence;
source/binary hash mismatches still fail. CAD reuse likewise requires matching
input and output hashes. Packaging and browser checks still run for a release.
Workflow changes, unknown input paths and manual full checks remain conservative.

Download `revision-007-kits-and-checks` from a **successful** Actions run.
`original-tool-evidence` contains the DOS build/test output. Artifacts from a
failed run are diagnostic evidence, not a qualified release. The workflow has
read-only permissions for verification jobs and never commits generated files or
changes physical-test status. After successful checks, a main-branch-only publish
job has permission to create a **prerelease** and deploy GitHub Pages. Pull requests
and other forks do not publish through this job.

The workflow uses the [KiCad 9 Ubuntu PPA](https://www.kicad.org/download/details/ubuntu/)
and [GitHub workflow artifacts](https://docs.github.com/en/actions/tutorials/store-and-share-data).
Exact tool and file hashes are recorded with the resulting evidence. Different
KiCad 9 patch releases can alter PDF/SVG metadata; committed files must be
rebuilt and reviewed when upgrading tools.

## One universal PCB download (1.9.1)

[Download the PCB-only ZIP](https://github.com/adsdevdoo/543xVL/releases/download/v007-tools-1.9.1/543xVL-007-PCB.zip).
Run `python release/pcb_archive.py` after native Gerber/CAM export to package the
nine common layers. Different copper/mask/silk/outline/drills in the DW and NS
sources are rejected; no paste aperture is stretched across the universal pad.
The same archive is in every Python/browser kit and on the site. Its release
signature and SHA-256 are checked along with all other published payloads.
See [all hardware versions](../readme.md#all-pcb-versions) for preserved files.

## Stencils and permanent downloads

To generate only the stencil, without a full kit:

```sh
python release/stencil.py --config configuration.json --output release/generated/my-stencil
```

The filter uses KiCad's component attributes to remove DNP apertures. It rejects
unknown/unattributed objects rather than guessing. Tests compare retained aperture
primitives and positions against the original DW/NS plots, including PLCC, LED
and selector alternatives. Copper, mask and drilling are unaffected.

[Versioned release](https://github.com/adsdevdoo/543xVL/releases/tag/v007-tools-1.9.1)
assets outlive the 30-day Actions artifact retention. `release/version.json`
defines the tooling tag; `release/NOTES.md` defines its notes. To change published
kit contents, increment the tooling version/tag and update the notes and download
links. The workflow preserves an existing release and does not replace its assets.
Hardware revision changes only when the PCB/schematic change.

Pages uses a unique artifact name for each workflow attempt and waits for its
metadata before deployment. On publication retries, `sync_site_release.py`
verifies the published `SHA256SUMS` before copying the release's pages, PDFs and
kit library into the site. This keeps site downloads identical to the immutable
release even when regenerated build timestamps differ.

`publish_assets.py` accepts only a successful pipeline and rechecks kit hashes.
`SHA256SUMS` covers the four ZIPs and standalone tools/documents. Each kit also
has its own payload manifest. Releases remain prereleases until physical
qualification supports changing that status. GitHub Pages setup and local site
preview are documented in [web/README.md](../web/README.md).

The pipeline also checks the committed mechanical models and their source
hashes. To change them, rebuild explicitly with KiCad and FreeCAD as described
in [mechanical/README.md](../mechanical/README.md); CI does not silently regenerate
a new mechanical model from changed dimensions.

## Browser kits and engineering tools (1.8.0)

Open the [complete browser generator](https://adsdevdoo.github.io/543xVL/kit.html),
load its SHA-256-pinned library, choose a population and download a full ZIP.
For offline use save `kit.html` and `kit-library.zip`; the page accepts the ZIP
through its local file field. Current Chrome/Edge with native
`DecompressionStream('deflate-raw')` is required. ROM files stay in the browser.
Python remains available for other environments and batch use.

`python release/build_browser_library.py` builds the library after the map,
engineering pages, Gerbers and printable documents have been regenerated.
Its **96 recipes** include GPU-dependent RAS0/RAS1 paste. Python and JavaScript
share population rules, a START-HERE template and the same archived payloads.
Integration tests verify both ZIP manifests and compare binary/text payloads
byte-for-byte and JSON semantically. Browser ZIPs use stored entries; Python
uses deflate, so whole-archive hashes differ.

The release runner also rebuilds the linked schematic, electrical calculations,
ROM inspector, troubleshooting wizard, emulator results page and default
005-to-007 visual diff. It tests their offline UI, malformed inputs, exported
passports, full readback differences and configuration-specific ZIPs. Kits
include all six engineering pages; the full generator/library are separate
assets to avoid recursively packaging a generator inside its own library.

`pipeline.json: PASS` means the listed checks completed as designed.
It explicitly retains **electrical_qualification: REVIEW_REQUIRED** and
**physical_hardware_tested: false**. Read the
[audit findings](../engineering/README.md#electrical-audit) before ordering.
Portable `emulator/run.py --verify` checks recorded evidence; repeat the actual
emulation on Windows with `python emulator/run.py` (see [bench](../emulator/README.md)).

## Standard Samsung and experimental Mosel memory

**Samsung KM416C256BJ-6 is suitable and recommended for the standard build;
replacement is not required.** Omit `--dram` or use `--dram samsung`. The EPROM
and both standard Flash kits use four matching Samsung chips. The original
author's working card supports this choice; the worst-case margin calculation
does not establish incompatibility, and physical tests of revision 007 remain
pending.

For an intentional experimental build only, pass `--dram mosel` or choose
V53C16256SHK50 in the browser generator. The additional ready-made
`543xVL-007-mosel-flash-jp4-dw.zip` uses Mosel, Flash, JP4 and U7 DW.
The preliminary document and conditional margins are described in
[DRAM options](../engineering/DRAM-OPTIONS.md), included in every kit.
All 49 archived PDFs are retained, including both memory PDFs, so an offline
option change keeps its datasheet available. The 96 paste geometries are shared
by both DRAM choices; no hardware revision or layout change is introduced.


Tools 1.7: [registers, routing, simulation, independent CAM, boot disk, tolerances and CI](../engineering/TOOLS-1.7.md).

Tools 1.8 adds five offline laboratory pages and population-specific
`manufacturing/placement/{cpl-smd.csv,assembly-coordinates.csv,placement.json}`.
The Windows job also exercises BLT and its injected fault builds; the public
boot menu includes BLT among destructive tests. See
[methods and limitations](../engineering/TOOLS-1.8.md).

## Locked build and provenance (1.9.0)

Use a clean virtual environment and `pip install --require-hashes -r
release/requirements.lock`. `requirements.txt` is the readable direct-dependency
list; `python-pins.json` includes transitives. Updating locks is an explicit
reviewed change, not an implicit dependency upgrade. `npm ci --prefix release
--ignore-scripts` installs the pinned Playwright version/integrity tree. Set
PLAYWRIGHT_MODULE to that absolute module directory for local checks.

`lock_dependencies.py` rejects package versions whose PyPI `Requires-Python`
excludes either pinned CI Python version. Quart is pinned to **0.22.0** for
Python 3.12; 0.23.1 requires Python 3.13. The complete lock was also resolved
with hashes for CPython 3.12 on Linux x86-64 before publication.

Before starting the long DOS/ROM/CAD jobs, CI installs both locked dependency
sets on Ubuntu 24.04 with the pinned Python/Node runtimes, runs `pip check`,
audits all versions and imports the Python/native and Playwright modules.
It also checks publication retries and the complete download-to-verifier
handoff, including saving `SHA256SUMS` in a fresh download directory.
Local Windows checks alone do not qualify changes to the Linux release path.
Validate that path with the pinned Linux runtimes/CAD versions before pushing;
publication is complete only after the live-site and signed-download checks pass.

CI pins Action commit SHAs, Python, Node, KiCad and ngspice versions. The Linux
trace job builds a separate read-only observer and supplies fresh original-ROM
traces; the Windows job supplies normal DOS/86Box and failure evidence.
`release/run.py --prebuilt-dos` verifies the committed or separately produced
evidence hashes; it does not run those original-tool jobs itself. Before a
local full release, regenerate the trace on Linux/WSL and emulator/fault/boot
evidence on Windows after changing their inputs. See [commands and methods](../engineering/TOOLS-1.9.md).

`build-environment.json` records actual versions and source commit. New release
payloads are signed with `actions/attest`; `provenance.json` carries the Sigstore
bundle. With GitHub CLI installed, run `python release/provenance.py DIR` on a
complete downloaded release. It verifies cryptography, repository/workflow,
source commit and all signed payload digests. SHA256SUMS additionally hashes the
bundle itself. The signature is a build-origin statement, not hardware approval.
Old release files/signatures are preserved and verified on retry.

OS/compiler support libraries are recorded/platform-managed; universal
cross-platform byte reproducibility of generated PDF/CAD exports is not claimed.
Four new offline pages and three machine reports are included in every kit.

The Linux CI FreeDOS download uses IPv4, a 300-second transfer limit and up to
three attempts per source (5-second retry delay, 120-second connect limit).
It first uses the official ibiblio distribution archive, then the original
download.freedos.org URL if transport fails. Both must match the same pinned
archive digest. A temporary file
is promoted into the cache only after its pinned SHA-256 matches. Test/ROM
timeouts and integrity checks are unchanged.
