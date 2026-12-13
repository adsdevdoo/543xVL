# Configuration kits and verified releases

Build a complete kit from the [assembly map's](../assembly/README.md) exported
configuration, or specify options directly. Packaging requires Python 3.10+,
`gerbonara==1.6.3` and `pypdf>=5,<7`; install `release/requirements.txt` for the
complete build/check environment. KiCad is needed to regenerate CAD exports.

```sh
python release/bundle.py --config configuration.json --output release/generated/my-kit.zip
python release/bundle.py --rom flash --dual-bios --bank-select jumper --u7 dw --output release/generated/flash-jp4.zip
python release/bundle.py --rom flash --dual-bios --bank-select switch --u7 ns --output release/generated/flash-sw1.zip
python release/verify_bundle.py release/generated/flash-jp4.zip
```

The options and constraints match [generate.py](../assembly/generate.py).
Explicit command-line options override the JSON. Use `--gpu-mpn` for the actual
GD5430/GD5440 donor marking. No donor compatibility is inferred.

Each ZIP includes:

- Configuration JSON, grouped purchase CSV and full fit/DNP CSV.
- The selected U7 DW/NS Gerber archive and fabrication/ordering instructions.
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
its selected population. The generic DW/NS PCB archives still include optional
paste apertures; their paste layers are not the configuration-specific stencil.
Through-hole parts without native paste apertures still need the chosen assembly
process. Stencil thickness/process approval and component placement are separate;
the kit is not a turnkey PCBA order.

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
python -m pip install -r release/requirements.txt
npm install --no-save playwright@1.62.1
npx playwright install chromium
python release/run.py --offline
```

The original DOS tools must already be cached for `--offline`; omit it for
hash-verified downloads. The full original-tool build runs on Windows. You
can select a nonstandard KiCad install with `--cli` and `--kicad-python`.
`CHROME_PATH` selects an existing Chrome; `PLAYWRIGHT_MODULE` selects an
existing Node package. No 3D library is needed unless you regenerate renders.

The runner fails on fresh ERC/DRC violations, schematic/PCB parity or geometry
differences, manufacturing checks, BOM/datasheet inconsistencies, ROM build
mismatches, diagnostic tests, browser tests, stale map/PDF sources, invalid
kit manifests or broken local documentation links. It regenerates the 005
Gerbers, map, PDFs and validation evidence; inspect these working-tree changes
before committing. It does not rewrite PCB routing or older release archives.

Successful runs create three representative ZIPs (EPROM/DW, Flash+JP4/DW,
Flash+SW1/NS), logs and `pipeline.json` in ignored `release/generated/`.
An error leaves a FAIL report and the stage log; do not distribute its partial
outputs as a completed release.

## GitHub Actions

[Verify and package revision 005](../.github/workflows/release-checks.yml) runs
on pushes to main, pull requests and manual dispatch. Its Windows job rebuilds
PCI/VLB ROMs and DIAG543X with original hash-pinned TASM/LINK tools, checks the
published diagnostic binary and runs emulator tests. Its dependent Ubuntu job
installs KiCad 9, runs fresh CAD/CAM/software/document checks and packages kits.
The Linux runner's `--prebuilt-dos` flag means the Windows job already passed;
it is not a substitute for an original-tool rebuild when used independently.

Download `revision-005-kits-and-checks` from a **successful** Actions run.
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

## Stencils and permanent downloads

To generate only the stencil, without a full kit:

```sh
python release/stencil.py --config configuration.json --output release/generated/my-stencil
```

The filter uses KiCad's component attributes to remove DNP apertures. It rejects
unknown/unattributed objects rather than guessing. Tests compare retained aperture
primitives and positions against the original DW/NS plots, including PLCC, LED
and selector alternatives. Copper, mask and drilling are unaffected.

[Versioned release](https://github.com/adsdevdoo/543xVL/releases/tag/v005-tools-1.2.0)
assets outlive the 30-day Actions artifact retention. `release/version.json`
defines the tooling tag; `release/NOTES.md` defines its notes. To change published
kit contents, increment the tooling version/tag and update the notes and download
links. The workflow preserves an existing release and does not replace its assets.
Hardware revision changes only when the PCB/schematic change.

`publish_assets.py` accepts only a successful pipeline and rechecks kit hashes.
`SHA256SUMS` covers the three ZIPs and standalone tools/documents. Each kit also
has its own payload manifest. Releases remain prereleases until physical
qualification supports changing that status. GitHub Pages setup and local site
preview are documented in [web/README.md](../web/README.md).

The pipeline also checks the committed mechanical models and their source
hashes. To change them, rebuild explicitly with KiCad and FreeCAD as described
in [mechanical/README.md](../mechanical/README.md); CI does not silently regenerate
a new mechanical model from changed dimensions.
