

![543xVL revision 007 — JP4 jumper assembly, KiCad 9 raytraced render](kicad/renders/543xVL-perspective.png)

![543xVL revision 007 — bare board without components](kicad/renders/543xVL-bare.png)

![543xVL revision 007 — JP4 jumper assembly, top view](kicad/renders/543xVL-top.png)

![543xVL revision 007 — JP4 jumper assembly, bottom view](kicad/renders/543xVL-bottom.png)

The populated views show the two-bank Flash option with **JP4 as the only bank selector**.
JP4 is open (shunt removed, bank 1). SW1 and its locating holes have been removed.

[KiCad 9 project and verification](kicad/README.md) ·
[Bare board](kicad/renders/543xVL-bare.png) ·
[Top view](kicad/renders/543xVL-top.png) ·
[Bottom view](kicad/renders/543xVL-bottom.png) ·
[Optional JP4 assembly](kicad/renders/543xVL-jumper-bios.png)


# 543xVL — Cirrus Logic Alpine VLB graphics card

A two-layer VESA Local Bus graphics card based on Cirrus Logic Alpine chips,
with 2 MiB of DRAM. This fork contains the revised KiCad 9 project, assembly
information and reproducible builds of the original Alpine BIOS sources.

Current PCB revision: **MK-543xVL-007**; tools **1.9.1**.
[Open the project tools](https://adsdevdoo.github.io/543xVL/) ·
[Versioned downloads and SHA-256](https://github.com/adsdevdoo/543xVL/releases/tag/v007-tools-1.9.1) ·
[Mechanical model and 1:1 template](mechanical/README.md) ·
[Physical compatibility records](compatibility/README.md).
 [Assembly map and population generator](assembly/README.md) ·
[Flash BIOS / two banks](rom/FLASH.md) · [Test points and power LED](kicad/SERVICE.md) ·
[DOS diagnostic](diagnostics/README.md).
[Printable assembly guide](docs/print/assembly-guide-007.pdf) ·
[Configuration kits and release checks](release/README.md) · [Board test passport](testing/README.md).

## Download the PCB

**[Download the latest Gerber ZIP — revision 007, universal U7 footprint](https://github.com/adsdevdoo/543xVL/releases/download/v007-tools-1.9.1/543xVL-007-PCB.zip)**

Upload this one ZIP to order the bare PCB. It contains copper, solder mask,
silkscreen, outline and drill files. The same board accepts **one** wide
SN74LS245DW/DWR (SOIC-20) or narrow SN74LS245NSR (SOP-20); both have 1.27 mm pitch.
The U7 lands have supported both packages since revision 002.

Solder paste follows the installed component's leads. For a stencil, choose the
actual U7 package in the [kit generator](https://adsdevdoo.github.io/543xVL/kit.html)
and use `manufacturing/stencil/` from that kit. The PCB ZIP has no paste layers;
hand soldering does not need a stencil. All kit configurations contain the same
`543xVL-007-PCB.zip`. See [JLCPCB order settings](gerber/ORDERING-JLCPCB.md).

### All PCB versions

Use **007** for the current board. Older rows preserve their original files.

| PCB revision | Main change | Gerber download | Source snapshot |
| --- | --- | --- | --- |
| 007 | Current: JP4-only BIOS bank selection | [ZIP](https://github.com/adsdevdoo/543xVL/releases/download/v007-tools-1.9.1/543xVL-007-PCB.zip) | [v007](https://github.com/adsdevdoo/543xVL/tree/v007) |
| 006 | LS38 interface and VDD feed corrections | [ZIP](https://github.com/adsdevdoo/543xVL/raw/refs/tags/v006/gerber/543xVL-006-U7-DW.zip) | [v006](https://github.com/adsdevdoo/543xVL/tree/v006) |
| 005 | Test points, Flash BIOS, bank selection and power LED | [ZIP](https://github.com/adsdevdoo/543xVL/raw/refs/tags/v005/gerber/543xVL-005-U7-DW.zip) | [v005](https://github.com/adsdevdoo/543xVL/tree/v005) |
| 004 | VGA/header finished-hole corrections | [ZIP](https://github.com/adsdevdoo/543xVL/raw/refs/tags/v004/gerber/543xVL-004-U7-DW.zip) | [v004](https://github.com/adsdevdoo/543xVL/tree/v004) |
| 003 | JLCPCB contact ends, mask and silkscreen | [ZIP](https://github.com/adsdevdoo/543xVL/raw/refs/tags/v003/gerber/543xVL-003-U7-DW.zip) | [v003](https://github.com/adsdevdoo/543xVL/tree/v003) |
| 002 | Universal U7 lands and CAD corrections | [ZIP](https://github.com/adsdevdoo/543xVL/raw/refs/tags/v002/gerber/543xVL-002-U7-DW.zip) | [v002](https://github.com/adsdevdoo/543xVL/tree/v002) |
| 001 | Upstream board; U7 wide package only | [ZIP](https://github.com/adsdevdoo/543xVL/raw/refs/tags/v001/gerber/543xVL-001.zip) | [v001](https://github.com/adsdevdoo/543xVL/tree/v001) |

Historical 002–006 ZIPs include the original DW paste plot alongside their
PCB layers; the bare-board geometry also accepts NS. The 001 archive includes
Gerbers and the original CAD/PDF files. Revision **000** is mentioned upstream,
but its CAD/Gerber files are not present in Git, so no download is offered.
[All GitHub tags](https://github.com/adsdevdoo/543xVL/tags) ·
[Tooling releases](https://github.com/adsdevdoo/543xVL/releases).

**Use four matching Samsung KM416C256BJ-6 chips for the standard build.**
This is the original memory choice and remains suitable for the board's FPM
interface and SOJ-40 footprint. The original author's assembled card provides
practical evidence of operation; **replacing Samsung is not required**.
See [memory selection and the meaning of the voltage-margin calculation](#optional-memory-population).

The hardware remains a prototype. CAD and software checks pass, including
booting the rebuilt VLB ROM on two emulated Cirrus models. The new
[electrical audit](engineering/README.md#electrical-audit) is **REVIEW_REQUIRED**:
Revision 006 corrected LS38 pull-ups/series resistors and reduces the VDD feed
drop. The worst-case datasheet comparison does not establish a positive
GPU-to-Samsung HIGH margin; it does not establish incompatibility or a measured
failure. Actual memory timing/levels on revision 007, external MID loading and
local supply/ripple remain physical checks. Mosel V53C16256SHK50 remains an
optional experimental candidate with unresolved preliminary-document conflicts,
not a required upgrade. See [DRAM options and document conflicts](engineering/DRAM-OPTIONS.md)
and the [006 electrical review](engineering/ELECTRICAL-006.md). Factory
hole-tolerance confirmation and physical card tests are also pending. Passing
DRC or emulation does not close these items.

[Schematic ↔ PCB](https://adsdevdoo.github.io/543xVL/schematic.html) ·
[Full kit generator](https://adsdevdoo.github.io/543xVL/kit.html) ·
[ROM inspector](https://adsdevdoo.github.io/543xVL/rom.html) ·
[Troubleshooting wizard](https://adsdevdoo.github.io/543xVL/troubleshooting.html) ·
[86Box results](https://adsdevdoo.github.io/543xVL/emulator.html) ·
[Electrical calculations](https://adsdevdoo.github.io/543xVL/electrical.html) ·
[Revision comparison](https://adsdevdoo.github.io/543xVL/revision-diff.html).



[Register/timing decoder](https://adsdevdoo.github.io/543xVL/registers.html) ·
[Critical routing](https://adsdevdoo.github.io/543xVL/routing.html) ·
[LS38/VDD simulations](https://adsdevdoo.github.io/543xVL/simulations.html) ·
[Gerber connectivity](https://adsdevdoo.github.io/543xVL/cam-connectivity.html) ·
[Tolerance stack](https://adsdevdoo.github.io/543xVL/tolerances.html) ·
[Bootable diagnostic image builder](diagnostics/BOOTDISK.md).

Tools 1.9 add [ROM/U7 timing scenarios](engineering/bus-timing.html),
[64-case BitBLT and 14-case BIOS regression](engineering/diagnostic-coverage.html),
[original-ROM I/O traces with ASM lines](engineering/rom-trace.html),
[real-file mutation checks](engineering/mutations.html), locked dependencies and
signed release provenance. [Methods and limitations](engineering/TOOLS-1.9.md)
distinguish software evidence from physical qualification.

Tools 1.8 add BitBLT testing, memory-pin mapping, bus logic, receiver routing,
placement exports and session comparison. The
[methods and limitations](engineering/TOOLS-1.8.md) distinguish geometry,
calculation and emulator evidence from actual measurements. Board revision,
component population and renders remain **007**.

[GPU→DRAM paths](https://adsdevdoo.github.io/543xVL/memory-paths.html) ·
[Memory faults→pins](https://adsdevdoo.github.io/543xVL/memory-faults.html) ·
[Bus logic](https://adsdevdoo.github.io/543xVL/bus-logic.html) ·
[Placement/CPL](https://adsdevdoo.github.io/543xVL/placement.html) ·
[Compare sessions](https://adsdevdoo.github.io/543xVL/compare.html).

The photographs below show the original author's hardware, not revision 007.

![543xVL component side](photo/543xVL_1.jpg)
![543xVL solder side](photo/543xVL_2.jpg)


# PCB Revision History

## First prototype batch — awaiting order approval (2026-12-16)

Order details and status reported by the maintainer on **2026-12-16**:

| Item | First-batch selection |
| --- | --- |
| Manufacturer | JLCPCB |
| PCB revision / quantity | MK-543xVL-007 / **5 boards** |
| Surface finish | **HASL with lead**, including the edge connector fingers |
| Gold plating | **None; no ENIG** |
| Edge bevel | **30 degrees**, both faces of all three insertion-edge segments (one ISA and two VLB) |
| Shipping method | **ePost** |
| Order status | **Awaiting JLCPCB approval** |
| Payment status | **Not yet paid; payment planned after order approval** |

The leaded HASL finish is specific to this prototype batch and overrides the
ENIG finish in the standard fabrication notes for this order. PCB revision
remains **007**.

## Tools 1.9.1 — one universal PCB download and revision links (2026-12-16)

- Added one PCB-only Gerber ZIP for either supported U7 package. Its nine
  fabrication layers are taken unchanged from the checked exports; the builder
  rejects any DW/NS copper, mask, silkscreen, outline or drill difference.
- Python and browser kits now use the same PCB ZIP. Package- and population-
  specific paste stays in `manufacturing/stencil/`, with DNP apertures removed.
- Added direct current Gerber links and revision 001–007 downloads/source tags
  to this README and the site. Revision 000 has no recoverable CAD/Gerber files.
- Added checks for changed copper, unexpected paste in the PCB ZIP, download
  integrity, and the website's current/historical links. The signed tooling
  release is **v007-tools-1.9.1**. Board/schematic revision remains **007**;
  the universal U7 footprint, copper, components and renders are unchanged.


## Tools 1.9.0 — six verification additions, PCB 007 unchanged (2026-12-15)

- **ROM/U7 temporal model:** ten transition-envelope scenarios cover EPROM/Flash,
  delayed EROM, early host drive and explicit DIR assumptions. Reports separate
  active drive from valid data, possible contention from guaranteed overlap,
  and missing limits from datasheet values. The archived LS245 table has no
  separate DIR-switching bound; physical qualification remains REVIEW_REQUIRED.
- **Extended BitBLT:** DIAG543X **1.6** adds `BLTEXT`, 64 seeded 8-bit cases with
  seven ROPs, forward/reverse overlap and 64 KiB crossings. Every case compares
  all 128 KiB, including guards, against a separate CPU reference. Pitch ≤255,
  bank readback, bounded timeout and mode restoration are checked.
- **VGA BIOS regression:** `BIOS` checks 14 text/cursor/scroll/string/DAC/font/pixel
  cases, with direct VRAM/port checks. Both new commands join the write-test boot
  menu. Logs include case IDs and restoration; Python/browser parsers reject
  incomplete successful captures. Positive GD5430/GD5434 runs and five injected
  corruption/timeout/BIOS-failure runs are preserved separately.
- **Original ROM trace:** a pinned 86Box source build records actual VGA/enable
  I/O during POST and boot to a DOS marker. Every write is checked against the
  unchanged ROM opcode and original LINK source line. The viewer compares
  GD5430/GD5434, shows ASM lines and exports complete compressed logs. This is
  event order in an emulator, not physical timing. Clean original-tool PCI/VLB
  builds retain byte-for-byte equality; the VLB line map is also reproduced.
- **Mutation tests:** eight defects in copies of PCB, Gerber, Excellon and kits
  must be detected after clean baselines. Kit checking now validates population,
  MPN/package, coordinates and both CPL/assembly CSVs even when an invalid kit's
  hashes were recomputed. Canonical fabrication inputs remain unchanged.
- **Reproducibility/publication:** exact Python dependency versions/distribution
  hashes, npm integrity lock, full Action SHAs and pinned CI runtimes/CAD packages.
  Releases include actual build-environment metadata and GitHub/Sigstore
  provenance; publication verifies signature identity, source commit and every
  payload digest. Existing immutable versions are preserved on retry.
- **CI compatibility:** FreeDOS downloads use bounded retries and an official
  mirror with the same pinned SHA-256. Quart 0.22.0 supports the pinned Python
  3.12 runtimes; lock generation rejects incompatible Python requirements.
  A Linux dependency install/version/import gate runs before long build jobs.
  Publication checks retain the downloaded manifest before signature verification;
  a fresh-directory regression test runs in the early gate.
- **Delivery and limits:** four new offline viewers bring the site to **28**
  tools/documents. Updated README, methods, guides, four configuration kits and
  release **v007-tools-1.9.0**. No schematic/copper/BOM/render revision is needed.
  Samsung KM416C256BJ-6 remains recommended; replacement is not required.
  Physical results remain **UNTESTED / REVIEW_REQUIRED**.

[Methods, source pages and reproduction](engineering/TOOLS-1.9.md).

## Tools 1.8.0 — six diagnostic and assembly additions, PCB 007 unchanged (2026-12-14)

- **Hardware BitBLT:** DIAG543X 1.5 adds ten CPU-reference cases: copy, four
  raster operations, black/white fills, forward/reverse overlapping copies and
  constant pattern fill. Uses the common GD5430/5434 registers and a pitch
  compatible with the documented early-GD5434 restriction. Guards, bounded
  timeout, engine reset and queried mode restoration are included. Both Cirrus
  models pass; separate injected corruption/timeout builds fail as expected.
- **Memory fault map:** reads word-bit distributions and samples, links GPU/DRAM
  nets and pins. CPU-word-to-MD mapping remains ambiguous; the tool keeps all
  candidates unless a physical MD line is independently identified. It does not
  turn an error bit into an unsupported single-chip replacement instruction.
- **Digital bus model:** checked schematic pin contracts, eight ROM/U7 states,
  eight LS38 states and 32 F260 states. Added wrong-direction, wrong-OE,
  double-ROM, host-contention and missing-pull-up fault scenarios. GPU decode
  and propagation-delay/transient contention remain outside the static model.
- **GPU-to-DRAM paths:** 116 receiver routes for each GPU population, with
  actual copper/layer connectivity, fitted series resistors, via transitions
  and within-signal receiver length spread. Delay requires an explicit stackup
  coefficient; geometric paths are not electrical timing qualification.
- **Placement exports:** 131 footprint anchors/angles cross-checked against
  KiCad POS. Each selected population produces SMD CPL, assembly CSV and JSON;
  DNP and duplicate socket/ROM placements are excluded; the legacy SOJ anchor
  offset is corrected to the body centre and Gerber/CPL share one origin. Added a pin-1 direction
  viewer and Python/browser parity checks. Factory rotation review remains required.
- **Session comparison:** local TXT imports compare registers/decoded settings,
  modes, results, errors and timing counters, preserving hashes and user-entered
  conditions. Missing tests and changed test sequences are marked explicitly.
- Added five offline/site/release pages, CPL in every generated kit, BLT in the
  write-test boot menu, source-bound fault evidence and regression/browser tests.
  Updated instructions and publication checks. No schematic, copper, ROM image
  or render change: hardware stays **007**, tools advance to **1.8.0**.
  **Samsung remains recommended; replacement is not required. Physical testing
  remains UNTESTED / REVIEW_REQUIRED.**

## Tools 1.7.0 — seven offline engineering improvements, PCB 007 unchanged (2026-12-14)

- **Cirrus readback:** added `DIAG543X REGS` in version 1.4. The bounded snapshot
  reads SR0F/16/1E/1F, CR11/27 and GR18 only on its supported family, restores
  index/unlock state and never writes clock/timing values. Unsupported chips
  are rejected. Added an offline decoder for MCLK, memory organization,
  refresh, VLB delays and a documented subset of Samsung timing bounds.
- **Register reference:** archived the original 700-page Cirrus Alpine Technical
  Reference (1995), with provenance, SHA-256 and the U1 index. The archive now
  contains **49 PDFs**; previous document bytes remain intact. GD5430/5440
  ambiguity and the nominal-clock/timing-model limitations are explicit.
- **Routing inventory:** generated per-layer centreline totals, via counts,
  branch junctions and endpoint links for **145 critical DRAM/ROM/clock nets**.
  Added per-GPU Samsung pin loads. Network totals include branches and DNP
  lands; they are not point-to-point delays, skew or measured capacitance.
- **Local simulations:** added **14 ngspice cases**, reproducible netlists,
  waveform charts and JSON. LS38 release timing is checked against its RC
  solution; VDD settling against Ohm's law. Capacitive/inductive loading and
  contact impedance are labelled scenario assumptions, not measurements.
- **Independent CAM connectivity:** reconstructed front/back copper and PTH
  connectivity from both Gerber variants, compared **1,103 component endpoints**
  and **425 plated holes** with IPC-D-356, and added the production netlist.
  Explicit NT1 GND/GNDA tying is accounted for; extra bridges inside that tied
  group are outside this comparison. Fault tests inject opens, shorts and
  missing barrels. Manufacturing geometry itself is unchanged.
- **Diagnostic boot disk:** added a hash-pinned FreeDOS 1.4 image builder for
  a floppy/Gotek, a default read-only menu, optional VRAM-write tests and
  per-command logs. Both menu paths are exercised in 86Box; the original VLB
  BIOS and DIAG543X also run on both GD5430/GD5434 models. Upstream OS binaries
  are downloaded locally, not included in our builder distribution.
- **Tolerance stack:** added manufacturer dimension intervals, nominal pitch
  mismatches, missing-tolerance records and an interactive worst-case rigid-pin
  clearance calculation. Unknown hole, pin, boardlock, bracket and chassis
  tolerances remain unresolved instead of becoming a fit approval.
- **CI/publication:** classify CAD, DOS and documentation dependencies. Reuse
  evidence only when its exact inputs and outputs still match; new versions
  and unclassified changes force full checks. Added durable live Pages/release
  SHA checks and a browser test that downloads and verifies a generated kit.
- Added six site/report pages, matching offline kit contents, builder ZIP,
  updated README/release instructions and automated negative/browser tests.
  **Samsung remains recommended and replacement is not required.** No copper,
  schematic, BOM selection, BIOS binary or render change; physical qualification
  remains **UNTESTED / REVIEW_REQUIRED**.


## Tools 1.6.1 — standard Samsung clarified, PCB 007 unchanged (2026-12-14)

- Made four Samsung KM416C256BJ-6 chips the explicit recommended standard in
  the documents, website, assembly map, kit generator, BOM notes and printable
  guide. They are suitable for the intended interface/footprint; replacement
  is not required. Mosel remains an experimental option, not a proven upgrade.
- Explained that the zero difference between worst-case HIGH limits does not
  establish incompatibility or zero measured margin. Preserved the numerical
  calculations and pending physical qualification of revision 007, separately
  from the original author's working-card reports.
- Corrected stale SW1 references in the troubleshooting wizard; revision 007
  uses only the JP4 jumper for bank selection.
- Regenerated the offline map/passport, electrical pages, printable documents
  and kit payloads. Published matching site and versioned downloads under
  **v007-tools-1.6.1**. Hardware, BOM selections, ROM and renders are unchanged.
- Fixed Pages publication retries: each attempt uses a unique artifact name,
  waits for artifact metadata, and verifies/copies immutable release assets
  so site downloads match the published release.

## 007 — JP4-only BIOS bank selection and DRAM document audit (2026-12-14)

- Removed the optional C&K SW1 from the schematic, PCB and active BOM. Removed
  its three SMD lands, two 0.90 mm NPTH locating holes, four exclusive track
  segments and one 0.30 mm via. Deleted the unused SW1 pin-3 net and obsolete
  bank legend; the power-off reminder now names JP4.
- Kept JP4 at the same position and preserved its routing. With Flash and
  R103=10k/R104=1k, JP4 closed selects bank 0 and open selects bank 1. Change it
  only with power off. EPROM populations omit JP4/R104 and use R103=0R.
- Preserved every remaining component position/value, pad and routed segment,
  board outline, JLCPCB edge-contact geometry and zone boundaries/settings.
  Refilled the four copper zones after removal. Counts: 142 electrical
  footprints, 365 pin groups, 3,882 track/via objects, 425 PTH and no NPTH holes.
- Bumped PCB/schematic markings to **MK-543xVL-007** and tools to **1.6.0**.
  Regenerated DW/NS Gerbers, current BOM (135 purchase rows), schematic/PCB PDFs,
  mechanical exports, assembly maps and all five current renders. The old SW1
  render is kept only under `renders/revision-006/` for historical reference.
- Removed switch choices from Python/browser kit generators. Old switch
  configurations are rejected; 1,152 option combinations (576 valid, 576
  rejected) and 96 stencil recipes cover JP4 configurations and both DRAM options.
- Rechecked the exact V53C16256SHK50 document across independent mirrors:
  no final specification or manufacturer erratum was found. The exact-part
  archive contains the same preliminary December 1998 Rev. 0.1 text plus an
  advertising page. Retained 4.75–5.25 V, tRAC=55 ns and candidate status;
  documented the 3.3 V, 50 ns and self-refresh contradictions, and added
  conditional four-chip current/power and page-cycle calculations.
- Clarified the standard memory recommendation: retain four Samsung
  KM416C256BJ-6 chips; replacement is not required. Distinguished the original
  author's working hardware from the worst-case datasheet margin calculation
  and the pending physical tests of revision 007. This README clarification
  changes no BOM, CAD, ROM or board revision.
- DRC/ERC, connectivity/parity, exact CAD delta, CAM, model, BOM/document,
  generator and browser checks are reproduced by the release pipeline.
  Hardware qualification remains **UNTESTED / REVIEW_REQUIRED**; no physical
  timing, supply or chassis-fit result is claimed.


## Tools 1.5.0 — optional DRAM, PCB 006 unchanged — 2026-12-14

| Area | Change and evidence |
| --- | --- |
| Memory population | Added **four matched V53C16256SHK50** for U2–U5 as an optional, preliminary candidate. Samsung KM416C256BJ-6 remains the default. Both use the existing SOJ-40 pads and 2 MiB FPM organisation. No PCB, schematic, silk, ROM, Gerber geometry or render change. |
| Datasheet | Archived the 19-page Mosel Rev. 0.1 December 1998 PDF, with source URL, SHA-256 and position index: **48 PDFs** total. Recorded conflicting supply and speed statements; use the detailed DC range 4.75–5.25 V and AC tRAC **55 ns**, pending confirmation. |
| Electrical review | **22 calculations**; all 40 pin functions checked for each memory device. 85 memory signals traced for each GPU and both DRAM choices. Mosel forward HIGH/LOW margins are approximately **0.399/0.299 V** after worst series-resistor leakage drop. Readback load is at most **0.831 mA**, below the 2 mA VOH test load. Timing and physical qualification stay open. |
| BOM and assembly tools | Added the memory selector to Python, map and full-kit generator; U2–U5 change together. Updated CSV notes, selected datasheet links, saved configuration, passport and printable guide. Existing configurations without a DRAM choice still select Samsung; the CAD labels remain the default type. |
| Validation | Expanded Python/JavaScript parity to **2304 combinations: 1152 valid, 1152 rejected**. Added memory grouping, wrong-option rejection, browser selection/export, both-direction DC and unchanged stencil checks. The **192 stencil geometries** are shared across memory choices. |
| Delivery | Added a fourth ready-made kit: Mosel + Flash + JP4 + U7 DW. All kits retain both memory PDFs for offline option changes. Site, library, release notes and versioned downloads move to **v006-tools-1.5.0**; prior releases are preserved. |

Selection, calculations and unresolved specification conflicts: [DRAM options](engineering/DRAM-OPTIONS.md).
This is a population/tooling update; hardware revision remains **006**.

## MK-543xVL-006 — 2026-12-14

Electrical corrections on the existing layout; use the **006 BOM and Gerbers**.
Tools **1.4.0** carry the matching calculations, assembly data and test procedures.
Revision 005 release files remain available as history.

| Area | Change and evidence |
| --- | --- |
| Internal LS38 pull-up | **R33 10k → 4.7k**, CRCW08054K70FKEAC. With 250 microamp off-state leakage, two input loads and resistor tolerance/TCR, the conservative HIGH bound improves from 1.808 V to **3.367 V**; the bounded DC check passes. |
| MID/DDC interface | **R31/R35 12k → 4.7k**, and **R30/R34 1k → 100 ohm** together. Checked HIGH, LOW in both directions, series voltage drop, GPU input and external sink loads. Conditional external profile and J2 restrictions are explicit; monitor/cable waveforms still need testing. |
| GPU memory drivers | Identified actual **8 mA MD / 12 mA address-control** drivers from Cirrus pin tables. Added population-specific tracing of **85 signals** through fitted 22-ohm terminations and RAS straps. More drive does not increase the guaranteed 2.4 V HIGH; Samsung also requires 2.4 V, so a positive worst-case HIGH noise margin is not established by these limits. This is not evidence of incompatibility or a requirement to replace Samsung. Memory routing, chips and BIOS are unchanged. |
| VDD feed | **R50/R51 1 ohm → CRCW12060000Z0EAHP** jumpers, maximum 5 milliohm each. The pair changes from nominal 0.5 ohm to <=2.5 milliohm: component drop <=1.25 mV at a 0.5 A calculation scenario, versus nominal 250 mV. Analogue filters and decoupling retained. Actual VDD, ripple, startup and current remain physical checks. |
| CAD scope | Exactly **seven resistor values** plus board/schematic revision markings. All **143 components**, their positions, copper, vias, pads, drills and **366 nets** retain 005 geometry/connectivity. An exact structural comparison rejects any additional CAD change. |
| Assembly and documents | Updated 136-row BOM, full MPNs, datasheet position index, map, Python/browser kits, printable drawings/guide and passport. The existing **47 manufacturer PDFs** cover the new selections; original document bytes are retained. Added separate local VDD, MID and memory waveform checks. |
| Fabrication and renders | Regenerated both DW/NS Gerber/drill/paste archives and all six native KiCad renders, including the bare board and JP4/SW1 populations. Revision comparison now shows **005 → 006**, with content hashes and fresh Gerber geometry verification. |
| Publication | Matching versioned tools, downloadable configuration kits, Pages site and prerelease. Original PCI/VLB ROMs and DIAG543X 1.3 code/binaries are unchanged. Software/emulator checks do not establish physical electrical margins. |

Details, assumptions and measurement points: [electrical review](engineering/ELECTRICAL-006.md).
Evidence: [exact CAD delta](kicad/validation/revision-006-changes.json),
[electrical calculations](engineering/electrical.json), [DRC](kicad/validation/drc.json),
[ERC](kicad/validation/erc.json), [CAM](kicad/validation/manufacturing-006.json),
[release audit](kicad/validation/release-006.json).
The design remains a prototype with **REVIEW_REQUIRED** electrical qualification.


## MK-543xVL-005 — 2026-12-13

Added service access, electrically erasable BIOS support, optional bank selection,
and tools for purchasing, assembly and diagnosis. The **005 BOM and Gerbers**
are historical; use revision 007 for new assemblies. Previous release archives and original ROM source bytes are preserved.

| Change | Details |
| --- | --- |
| Test points TP1-TP8 | Eight exposed **0.8 mm back-side pads**: +5 V, three GND returns, RESET, EROM, 14.31818 MHz OSC and VLB LCLK. Signal pads sit on existing vias; no clock branch traces were added. They are PCB features, not purchase parts. Locations and probe guidance are in [SERVICE.md](kicad/SERVICE.md). |
| Electrically erasable ROM | Added the **SST27SF512-70-3C-PGE**, 5 V / 70 ns / 64 KiB DIP-28 donor/NOS option, erased/programmed in an external programmer. It uses the existing U8 socket position. There is no in-system flashing circuit. DIP and PLCC remain mutually exclusive. |
| R103 and U8 pin 1 | Isolated U8 pin 1 from its old direct VCC connection. New back-side **R103 = 0 ohm for EPROM** (VPP=VCC), or **10 kohm for Flash** (A15 pull-up). U8 symbol pin 1 is labelled VPP/A15; silk lists both DIP device families. Three old VCC segments were replaced; existing address/data/clock routing was preserved. |
| Optional two-bank selector | Added **SW1 JS102011SAQN** and **R104 1 kohm**, default DNP. Contacts 1-2 select lower bank 0; 2-3 or omitted SW1 select upper bank 1. The 10k/1k divider makes A15 low; R104 limits current if the EPROM population is mistakenly used. Switch only with power off. Two new **0.9 mm NPTH** locating holes match the switch drawing. |
| JP4 jumper alternative | Added **M20-9990245**, 1 x 2 / 2.54 mm, as an alternative to SW1 on the same PCB. Shunt fitted selects bank 0; open selects bank 1. Requires R104=1k and R103=10k. Fit one selector only. The generator adds a sixth M7566-05 shunt for this population. |
| Power indicator | Added **D3 APT2012SGC** green 0805 LED and **R102 1 kohm**, default fitted. Approximately 3 mA indicates +5 V supply presence, not GPU readiness. The generator can omit both together. |
| Routing and project integrity | Added 14 physical footprints/symbols, including the eight TP pads, and four vias. All 129 old component values, positions, pad geometry and drills are preserved. Replaced **211 duplicate legacy UUID definitions** with unique internal IDs without moving geometry. Board/schematic marking is now **005**; project-local libraries match. |
| BOM and datasheets | **136 purchase rows** including Flash and optional bank/LED parts. Archived SST, Kingbright and C&K manufacturer PDFs: **47 PDFs**, with provenance, hashes and a complete purchase-position index. Flash availability remains NOS-dependent. |
| Offline assembly map | Self-contained HTML using actual KiCad geometry and pad/net names; pin picking, exact net search, connected-pad highlighting across both sides and DNP endpoint lists; front/back view, pan/zoom, search, component selection, IC pad-1 markers, DNP display and datasheet links. Bought/fitted marks are saved per population and board instance, with JSON backup/restore. |
| Population generator | Shared rules for Python and browser: GPU donor marking/RAS strap, ROM/socket, U7 DW/NS, optional J2/U11, LED, two-bank Flash and switch/jumper selector. Exports grouped purchase CSV, full fit/DNP CSV and configuration JSON. All **1152** option combinations checked across both engines; **576 valid / 576 rejected**. |
| ROM bank packer | Validates 32 KiB header/length/checksum and builds a 64 KiB image with bank 0 then bank 1. Included image duplicates the rebuilt VLB BIOS in both banks so the default upper bank is usable. Existing PCI/VLB single-bank images are unchanged. |
| DOS diagnostic | **DIAG543X 1.3**, built with original TASM/LINK: VGA/banked VRAM tests, configurable BURN cycles, first-mismatch bank/offset/expected/actual, cumulative errors, elapsed BIOS ticks and Esc cancellation. MODES enumerates VBE modes; MODETEST sets/queries supported graphics modes. JSON/CSV conversion of structured output. Emulator tests cover exit codes **0–5**, injected corruption/BIOS failure/cancellation, bank readback/fallback and argument overflow. See the 1.3 history below for the Cirrus bench results; physical operation remains untested. |
| Configuration kits | Generates a ZIP for the actual population: purchase/fit CSVs, matching DW/NS Gerber, 32 KiB EPROM or 64 KiB Flash programming image, preset offline map, PDFs, diagnostic and blank passport. Complete SHA-256 manifest, deterministic archive metadata and a verifier. |
| Printable documentation | Added a seven-page assembly guide with polarity/strap notes and native vector CAD appendices, separate front/back mounting views and schematic, plus a three-page test worksheet. Source/PDF hashes and page counts are recorded. |
| Physical test passport | Per-board JSON template and evidence attachment tool. Records donor/system/jumper identity, measurements, ROM hashes and diagnostics by bank/environment. Every check starts NOT_RUN; emulator logs never silently qualify hardware. |
| Automated release | Fresh ERC/DRC, geometry/parity, CAM, BOM/datasheet, original ROM/DOS builds, browser, PDF and kit checks in one runner. GitHub Actions uses Windows for original tools and Ubuntu/KiCad 9 for checks and three configuration artifacts. Hardware revision remains 005. |
| Manufacturing and renders | Regenerated both DW/NS archives: **426 PTH + 2 NPTH**; original 420 holes retained; two new 1.02 mm JP4 holes added. Included **B.Paste** as well as U7-specific F.Paste; mask DNP apertures for the selected assembly. Regenerated all six native KiCad renders. The main perspective/top/bottom views now show JP4/R104 fitted with SW1 omitted; the switch remains a separate alternative image. The bare-board view shows both footprints. |
| Verification | **DRC 0, ERC 0, unconnected 0, schematic parity 0**. All **366** current schematic/PCB pin groups match. Independent CAM parsing checks outline, finger setbacks/windows, added holes and all eight TP mask openings. Browser tests cover offline use, backup/restore, exports, selection and mobile layout. |

### Tools 1.3.0 — 2026-12-13

Seven additions that can be implemented and checked without a physical card.
PCB/schematic, component values, manufacturing geometry and the original BIOS
images remain unchanged; hardware revision stays **005**.

| Addition | Implementation, evidence and limits |
| --- | --- |
| Original BIOS in 86Box | Pinned **86Box 6.0 build 9001**, FreeDOS 1.4 and AMI SiS471 / i486DX2-66 configuration. Both **GD5430 VLB and GD5434 VLB**, with 2 MiB VRAM, boot the unmodified rebuilt VLB image. INFO, AUTO, DEEP, MODES and MODETEST return zero on both models. Scripts, exact DOS logs, configuration and dependency/source hashes are in [emulator/](emulator/README.md). The Windows CI job repeats both runs. |
| Datasheet electrical audit | **16 calculations**, source PDF pages/test conditions, resistor tolerance/TCR and active net endpoints for DIP, PLCC and Flash. Covers Flash bank levels, LED/current limits, ROM fanout and local access times, LS38 pull-ups, GPU/DRAM levels, oscillator load and VDD drop. [JSON and explanation](engineering/README.md#electrical-audit) explicitly distinguish PASS, CONDITIONAL, OPEN and REVIEW_REQUIRED. Full timing, signal integrity and power/thermal qualification remain open. |
| Linked schematic and PCB | Native KiCad schematic SVG with **149 symbol units and 366 nets**. Component and pin/net selection propagates in both directions to the existing board map, including back-side/DNP endpoints. Search, pan/zoom and deep links; all data is embedded for offline use. |
| Complete browser ZIP generator | Builds the same configuration payload as Python, including ROM, BOM, matching DW/NS Gerber, DNP-filtered stencil, documents, tools and an untested passport. A SHA-256-pinned downloadable library provides **192 stencil recipes**, including GPU-dependent RAS0/RAS1 straps. Custom ROMs remain local. Browser/Python tests compare payload bytes and JSON contents; ZIP compression/JSON whitespace can differ. |
| Browser ROM workbench | Checks 32/64 KiB images, signatures, declared size, checksums and SHA-256; identifies the included PCI/VLB images. Compares every byte, exports changed ranges, extracts banks and packs a two-bank Flash image. Whole-device readback catches errors in either bank. Structural validity is not hardware compatibility. |
| Troubleshooting wizard | Four paths: no POST/video, stripes/noise, VRAM errors and BIOS-bank failure. Steps link to actual components/nets and record observations. Export adds notes to a new or existing passport while preserving check statuses/evidence; it never sets PASS. Without physical measurements the steps remain NOT_RUN. |
| Visual revision comparison | Reads two Git commits without checking them out or executing historical scripts. Compares footprints/values/pads/nets, holes, tracks/vias, silk, zones and BOM. Four native layer overlays and machine-readable differences. The included **004 → 005** comparison verifies all **11 Gerber/drill layers** against a fresh export of the selected source, ignoring metadata only. |

The Cirrus bench exposed a real diagnostic bug: **DIAG543X 1.2** treated mode
101h's 8-bit, 4 KiB bank selector as if it could address all 2 MiB. The upper
megabyte aliased the lower one. **DIAG543X 1.3** verifies each bank via VBE 4F05h
readback and switches to mode **107h** (16 KiB granularity) when 101h cannot
represent the final bank. Both emulated cards now pass AUTO/DEEP over all 2 MiB.
New injected-wrap and fallback regressions accompany the original TASM/LINK build;
the BIOS bytes are unchanged. Physical Cirrus operation remains untested.

The electrical audit found no guaranteed HIGH margin for R33=10k and the
R31/R35=12k MID branches under conservative LS38 leakage limits; the latter also
depend on the external monitor. Generic GPU VOH equals DRAM VIH (zero computed
HIGH noise margin), and R50||R51 drops VDD below VCC under load. These are
documented design-review items, not observed board failures or silently approved
component substitutions. No new PCB revision or render is claimed for this tools update.

Reproduction and limits: [engineering tools](engineering/README.md),
[86Box bench](emulator/README.md), [diagnostic changes](diagnostics/README.md),
[release pipeline](release/README.md). The site, printable guide, kits and
prerelease **v005-tools-1.3.0** carry these limits forward.

### Tools 1.2.0 — 2026-12-13

These seven additions extend assembly and verification tools. PCB copper,
schematic, component BOM, BIOS images and hardware revision **005** are unchanged.

| Addition | Implementation and limits |
| --- | --- |
| Population-specific stencils | The kit generator filters native DW/NS paste plots by the actual fitted references. Its `manufacturing/stencil/` directory contains front/back paste, the unchanged outline and per-reference aperture counts. DNP parts and the unused ROM/selector are excluded; the selected U7 aperture geometry is preserved. Generic PCB Gerber ZIPs still contain all optional paste apertures. |
| Routed copper in the map | Added all **3,544 tracks, 343 vias and four filled-zone polygons**, including zone holes. Display front/back copper, zones and a selected net. Geometry comes from KiCad; highlighting does not measure continuity on the assembled board. |
| Mechanical fit study | Added editable FreeCAD and STEP assemblies, an offline rotatable viewer and a two-page **1:1** PCB/bracket template with a scale bar. Dimensions reference the selected Amphenol connector and Keystone bracket drawings. Connector shell, bends and screws are simplified; actual case/cable fit and tolerances remain physical checks. |
| Browser board passport | An offline editor records identity, configuration, measurements, DOS logs, photographs and scope captures. A single exported JSON embeds evidence bytes and SHA-256 hashes. Import and Python validation check hashes and parsed logs. No result becomes PASS automatically; records are not uploaded by the editor. |
| Deeper DOS memory tests | Added **WALK**, deterministic **RANDOM**, word-oriented **MARCH C-**, and combined **DEEP**. Reports include mismatches by logical bank and bit, plus the first 64 error events per stage. Original TASM/LINK builds and injected-error emulator tests cover the new paths. They do not identify a faulty physical DRAM chip or qualify real Cirrus hardware. |
| Compatibility matrix | Added a searchable offline matrix and a publisher accepting reviewed passports with actual hardware logs, system identity and ROM hashes. Public projections omit operator names, photos and raw logs. The initial matrix is **empty** because no physical results have been submitted. |
| Website and persistent releases | GitHub Pages brings together the tools and documents. After successful CI, the main-branch workflow publishes three configuration ZIPs, standalone tools/documents and SHA-256 checksums under a versioned prerelease. Existing release assets are preserved; a changed kit requires a new tooling version. |

Build and validation instructions: [release pipeline](release/README.md),
[DOS tests](diagnostics/README.md), [passport](testing/README.md),
[mechanical study](mechanical/README.md), [website](web/README.md).

Evidence: [hardware change audit](kicad/validation/revision-005-changes.json),
[JLCPCB geometry](kicad/validation/jlcpcb-005.json),
[mechanics](kicad/validation/mechanical-005.json),
[CAM](kicad/validation/manufacturing-005.json),
[release checks](kicad/validation/release-005.json),
[DOS build/tests](diagnostics/bin/build.json).
These checks do not establish physical bracket fit, factory acceptance, or
successful operation of an assembled 005 card and its rebuilt VLB BIOS.

## MK-543xVL-004 — 2026-12-13

Reconciled connector mechanics and the purchase BOM with manufacturer drawings.
The [004 BOM](gerber/543xVL-004.csv) and [DW](gerber/543xVL-004-U7-DW.zip) /
[NS](gerber/543xVL-004-U7-NS.zip) archives are preserved as historical releases.
Use revision 007 for the current board.

| Change | Details |
| --- | --- |
| J1 VGA holes | Enlarged the 15 signal drills **1.00 -> 1.10 mm** to match the Amphenol recommended layout. Selected **L77HDE15SD1CH4FVGA**; documented the deeper R alternative. Retained the 3.20 mm mounting holes, 25.00 mm mount spacing, all pad centres, copper lands and nets. Compared the 2.29/2.54 mm grid and 1.145 mm stagger with both drawings. |
| Jumper headers | Selected **M20-9990245** for JP1/JP2 and **M20-9980345** for JP3. Enlarged their ten holes **1.00 -> 1.02 mm**, matching Harwin's nominal recommendation. Added the manufacturer's finished-hole tolerance to fabrication notes. |
| J2 feature connector | Selected **TST-113-01-L-D**, a complete 26-pin Samtec header matching the existing 2.54 mm grid and 1.016 mm drills. The optional `-26` suffix removes pin 26 and must not be used. No J2 CAD change. |
| DIP ROM socket | Replaced the legacy DILB purchase selection with standard-tail **ICO-628-SGT**. Its 0.51 mm round tails suit the retained 0.80 mm holes by clearance assessment; locking `-L` versions are excluded. Archived the corrected DILB revision F drawing and end-of-life notice. |
| Complete purchase codes | Replaced ambiguous, shortened and supplier-prefixed entries with full manufacturer codes; clarified **107 MPN cells**. Specified donor/NOS GPU and 60 ns FPM DRAM targets, 100 ns DIP/PLCC EPROM options, full KEMET/AVX capacitor and Vishay resistor codes. Capacities, resistances and CAD component values remain unchanged. |
| C2/C6 standard grade | Selected **C0805C225K4RACAUTO** in place of the legacy custom 3123 suffix: same 2.2 uF, 16 V, X7R, 10%, 0805 requirements. The standard automotive family and PCN 083022 are archived; the unavailable 3123-specific sheet is no longer required for the selected BOM. This replacement has not been tested on an assembled card. |
| Quantities and alternatives | Filled item/quantity columns for a GD5434 + DIP-ROM population, separated assembly notes from MPNs, and added **M7566-05 removable shunts**. The CSV now has **129 purchase rows and eight columns**; Qty 0 marks DNP/optional/alternative rows. U7 NS and PLCC ROM remain assembly alternatives. |
| Mechanical review | Checked all connector pin grids, hole sizes and nominal body envelopes against nearby F.Fab outlines; no nominal overlap found. Recorded J1 flange overhang and bracket datums. Full case fit still requires an actual bracket/chassis check; a generic 3D render is not a dimensional approval. |
| Datasheet archive | Added **13 original PDFs**, bringing the archive to **44**, with URLs, page counts and SHA-256 hashes. All 129 purchase rows map to the selected device or manufacturer family documents. Both J1 options, selected headers/socket/shunts and the DILB/KEMET change notices are stored locally. |
| Revision and outputs | Updated PCB marking and both CAD title blocks to **004**; synchronized all four edited local footprints. Regenerated DW/NS Gerber archives and all four native KiCad renders. Updated assembly, purchasing and JLCPCB instructions. |
| Regression checks | **DRC 0, ERC 0, unconnected 0, schematic parity 0.** Preserved all 129 CAD component values, 362 electrical pin groups, 3,857 track/via objects, component positions, board outline and pad copper sizes. Exactly **25 of 420 hole diameters** changed. Independent CAM checks preserve 003 copper, mask, outline, back silk and U7 stencils. |

Evidence: [connector mechanics](gerber/MECHANICAL.md),
[mechanical measurements](kicad/validation/mechanical-004.json),
[changes from 003](kicad/validation/revision-004-changes.json),
[CAM check](kicad/validation/manufacturing-004.json),
[release check](kicad/validation/release-004.json).
This is a checked **prototype release**. Factory confirmation of finished-hole
tolerances, physical bracket fit and operation of assembled hardware remain pending.


## MK-543xVL-003 — 2026-12-13

Prepared the current board for a **JLCPCB 2-layer, 1.6 mm, 1 oz, green-mask,
ENIG order with 30-degree finger bevels**. Use the
[003 fabrication notes](gerber/543xVL-003-FABRICATION.txt) and the historical
[DW](gerber/543xVL-003-U7-DW.zip) / [NS](gerber/543xVL-003-U7-NS.zip) archives.
The 001/002 archives remain unchanged as historical releases.

| Change | Details |
| --- | --- |
| ISA bevel clearance | Shortened the insertion ends of all **62 ISA contacts**. Copper-to-edge setback is now **1.25 mm**, increased from 0.127 mm. Each finger is **1.78 x 6.497 mm**, with its trace-side boundary fixed at Y=124.206 mm. Pitch, numbering, connected nets, board outline and key slot are unchanged. The remaining contact length needs verification in the first physical prototype. |
| VLB contact geometry | Retained the original VLB copper geometry; its minimum insertion-edge setback is **1.652 mm**, already above the JLCPCB drawing's approximately 1.13 mm for a 1.6 mm board and 30-degree bevel. |
| Continuous contact mask openings | Added **six filled mask windows**: front and back of the ISA tongue and both VLB tongues. There are no mask bridges between fingers. Enabled KiCad's bridged-aperture permission **only on J0A1/J0B1**, since these are unsoldered card contacts. Global bridge checking and soldered-component mask checks remain enabled. |
| Printable text | Enlarged all **39 undersized labels** to at least **1.0 mm text height / 0.15 mm stroke**, including IC types, orientation numerals, electrolytic ratings, diode types and both RAS selector labels. D1 remains vertical beside the diode; FDLL457A remains horizontal below it. |
| Printable outlines and spacing | Increased **352 unfilled silk outline strokes** from 0.12 to 0.15 mm. Repositioned crowded references/type labels and moved six competing passive-outline strokes to F.Fab. Moved two out-of-board connector construction lines to F.Fab. Shifted the complete LFB address legend down **0.6 mm** to make room below U14. |
| Manufacturing constraints | Enforced **0.15 mm silk clearance**, **1.0 mm minimum text height**, **0.15 mm text stroke**, **0.10 mm minimum copper clearance** and **0.09 mm mask-to-other-copper clearance**. Existing larger netclass clearances are retained. U1 still has nominal 0.12 mm mask dams; use green mask and 1 oz copper. |
| Revision and release files | Board marking and both CAD title blocks now identify **003**. Added 003 BOM and DW/NS Gerber archives with fabrication notes and an ordering guide. Regenerated all four native KiCad renders, including the bare-board view. BOM selections are unchanged from 002. |
| Regression checks | **DRC 0, ERC 0, unconnected items 0, schematic parity 0.** All 129 component values, 362 electrical pin groups, 3,857 track/via objects and 420 drill holes are preserved. Only ISA pad-end geometry changed electrically from 002. Independent Gerber/Excellon parsing verifies both setbacks, all six mask windows, unchanged outline/drills and matching DW/NS PCB layers. |

Evidence: [JLCPCB geometry checks](kicad/validation/jlcpcb-003.json),
[independent CAM checks](kicad/validation/manufacturing-003.json),
[reviewed changes from 002](kicad/validation/revision-003-changes.json),
[cumulative geometry delta](kicad/validation/revision-003-delta.json).
The fabrication notes identify the three bevel segments; the bevel must be
selected as an order option and is not simulated by the KiCad 3D renderer.
**This is a locally checked prototype release, not factory CAM approval or a
bench-tested card.** JLCPCB's ENIG contacts are intended for occasional insertion.

## MK-543xVL-002 — 2026-12-13

This fork's first revised PCB after the KiCad 9 migration. The board marking and
both CAD title blocks identified **002**. It included the hardware, schematic,
BOM, ROM and documentation work below. The original 001 archive is retained
unchanged for comparison. The retained 002 Gerber archives predate the JLCPCB
preparation above; the current KiCad project and ordering files are revision 007.

### PCB and assembly changes

| Change | Details |
| --- | --- |
| U7 supports two package widths | Replaced the wide-only land pattern with shared lands for **SN74LS245DW/DWR (SOIC-20, 7.5 x 12.8 mm)** and **SN74LS245NSR (SOP-20, 5.3 x 12.6 mm)**. Both have 1.27 mm pitch and the same pin numbering. Each 0.60 mm-wide land extends from 2.70 to 5.675 mm from the package centre. Component centre, rotation and all 20 signal assignments are preserved. SSOP DB and TSSOP PW do not fit. |
| U7 solder paste | The shared source footprint has no U7 paste apertures to avoid printing paste across the whole elongated land. The export script generates **separate DW and NS stencil variants**. Copper, solder mask, silk and drilling are the same for both packages. Hand soldering works with either package. |
| QFP solder mask | Fixed 199 mask-bridge findings around U1. U1 now uses 0.04 mm mask expansion; minimum mask web is 0.10 mm. At 0.50 mm lead pitch and 0.30 mm pad width this leaves nominal **0.12 mm mask dams**. The fabricator must support these mask dimensions. Copper clearance rules were not relaxed. |
| Copper zones | Refilled the four legacy zones in KiCad 9, removing 36 clearance findings caused by the old fill. Zone outlines and net assignments are preserved. J1 ground pad 10 now has a solid zone connection, fixing the single-spoke thermal revealed by the refill. |
| Routing cleanup | The initial report contained **31 dangling-track and 12 dangling-via findings**. Removing their connected redundant tails required deleting **68 objects in total: 56 track segments and 12 vias**, including unassigned copper remnants and zero-length segments. Cleanup was checked after every pass: no pad-to-pad connection was lost. The PCB now has 3,857 track/via objects. The exact [removal ledger](kicad/validation/removed-routing-002.json) is retained. |
| Silkscreen cleanup | Moved 13 edge-clipped and two mask-clipped outline segments to F.Fab. Enlarged both RAS selector labels from 0.5 to 0.8 mm and repositioned them clear of the pads. Mirrored the existing back-side copper layer-number text. |
| IC type labels | Added visible type labels for **all 14 IC footprints**: U1 CL-GD5434; U2-U5 KM416C256; U7 74LS245; U8 27C256 DIP; U8A1 27C256 PLCC; U9 LM334M; U10 74LS38; U11 93C46A; U12/U13 TPD4E1U06; U14 74F260. U11 remains optional; U8/U8A1 remain mutually exclusive. |
| Label placement | Moved U3 and U9-U14 type labels below their packages, making the four DRAM labels consistent. Moved the J1 reference away from the connector body. Retained both ROM type labels because both alternative footprints are on the same PCB. |
| Electrolytic capacitor labels | Added capacity and rated-voltage labels for all seven electrolytics, matching the selected BOM parts: **C1/C3/C7 10uF 16V**, **C4 33uF 25V**, **C90/C91/C92 47uF 16V**. Original reference and polarity markings are retained. These are capacitor ratings, not the voltage of the connected rail. |
| Diode identification | Added **FDLL457A** horizontally below D1 and **TMMBAT42** below D2, matching the selected BOM parts. Placed the D1 reference vertically to the right of its body and the D2 reference above its body; retained both polarity markings. |
| C92 label placement | Moved the **47uF 16V** label closer to the lower edge of the C92 body. |
| IC orientation markings | Added clear pin-1 dots and numerals beside all 14 IC footprints, including the alternative ROM footprint, and checked their positions against the actual pad numbering. |
| Alternative ROM courtyard | Added one explicitly scoped rule allowing only the U8/U8A1 courtyards to overlap. This models the existing choice of **one** DIP or PLCC ROM. It does not disable electrical clearance or other courtyard checks. |

### Schematic and ERC corrections

| Finding in the converted 001 schematic | Correction |
| --- | --- |
| 216 bus-membership warnings | Defined unprefixed MEMORY, VLB, ISA and FEATURE bus aliases with their complete member names. Existing signal connections are preserved. |
| 16 unconnected and 16 undriven DRAM NC pins | Corrected U2-U5 pins 11, 12, 15 and 30 to no-connect type. Also corrected DRAM DQ pins to bidirectional and VCC/VSS pins to power-input types using the Samsung pinout. The project library and embedded symbols agree. |
| Five other unconnected pins | Marked unused U14 pin 6, RN1 pin 8 and ISA connector pins 11/13/14 explicitly NC. No functional signal was disconnected. |
| Seven undriven power nets | Added supply declarations for the external 5 V/GND rails and the downstream passive-filter/net-tie rails. VLB connector supply contacts are passive contacts, rather than bidirectional logic pins. |
| GND/GNDA name conflict | Replaced the old GNDA power symbols on the already-common ground with GND and named the separate NT1 pin-2/U1 pin-104 net `/GNDA`. This clarifies the original circuit without splitting or merging any physical pin group. |
| Seven dangling-end and two dangling-wire warnings | Removed five unused short wire segments; the warning counts overlapped on two isolated segments. |
| Six dangling address labels | Removed unused stubs on SA27-SA30 and ISA A15/A16 contacts and marked those contacts NC. Each was already a single-contact net. |
| Two local/global label conflicts | Made P1 and P3 local labels consistently on this single-sheet schematic. |
| One unattached no-connect marker | Removed the marker that was not attached to a pin. |

Nine resulting net-name changes were synchronized with the PCB and netclass
patterns by **identical `(reference, pin)` sets**, not by similar names. The
[002 name mapping](kicad/validation/net-renames-002.json) records them.

### KiCad 9 migration, models and renders

- Converted the archived KiCad 5.1.5 schematic, board and symbol cache to native
  KiCad 9, with project-local symbol and footprint libraries. The initial
  migration preserved all routed geometry before the 002 edits above.
- Preserved 129 physical component values and 362 electrical pin groups.
  Synchronized 106 automatically generated net names during migration, corrected
  symbol paths, assigned unique hidden IDs to the two board-only logos and
  aligned the edge-connector/net-tie BOM flags.
- Updated 3D model paths, aligned the VGA connector model, added local SOJ-40
  memory and PLCC-32 models, and selected a GD5434/RAS1/DIP-ROM render population.
  Simplified local models illustrate placement; they are not qualified package
  drawings. The oscillator BOM specifies the required 5 V part.
- Regenerated **all three** KiCad raytraced views after the 002 edits and embedded
  the perspective, top and bottom images directly in this README.
- Added a **bare-board render** alongside the populated perspective, using the
  same camera and lighting. Models are removed only from a temporary render copy;
  the source PCB retains its component models.

### BOM, documentation and ROM work included in this fork

- Reconciled resistor values and packages against both schematic and PCB:
  R23 100 ohm; R29 15 ohm; R16-R18/R30/R34 1 kohm;
  R19/R26/R27/R33/R41 10 kohm; R31/R35 12 kohm; R52 0 ohm.
  Corrected their manufacturer order codes.
- Corrected C4 to a 33 uF 5 x 5.8 mm can and C90-C92 to 47 uF cans of the same
  size, D1 to the MiniMELF FDLL457A, U7 to the specified LS family, and X1 to a
  5 V ASL oscillator. Clarified F1 hold/trip ratings, configuration straps,
  optional Microwire EEPROM and mutually exclusive ROM packages. Removed the
  unsupported PLCC socket purchase row. The 002 BOM adds the U7 NS alternative
  in the same purchase row; choose one device.
- Corrected U11's purchase code from **93C46AXT-I/SN** to
  **93C46AT-I/SN**. The X variant has rotated pin assignments and does not match
  this PCB. The required standard pinout is CS=1, CLK=2, DI=3, DO=4, GND=5,
  NC=6/7 and VCC=8. No schematic or copper change is needed.
- Archived component datasheets and mechanical drawings in
  [datasheets/](datasheets/README.md), with a complete BOM-to-document index,
  source URLs and SHA-256 checksums. Distinguished generic header examples from
  specified purchase parts. Confirmed that C1/C3/C7's EEEHP1C100R parts are
  **bipolar**, despite the original polarized CAD symbol.
- Fixed download links that were incorrectly rendered as images. Added chipset
  compatibility notes distinguishing the project's GD5430/5434/5440 options from
  unqualified substitutes.
- Reviewed the complete README against the current CAD, BOM and ROM files.
  Replaced vague price/performance claims with factual descriptions, identified
  historical motherboard reports as upstream results, clarified driver status,
  documented optional J2, and removed an inaccessible external image embed.
- Added the original Cirrus/Quadtel Alpine BIOS 1.10B assembly sources with their
  copyright notices and provenance, plus repeatable Windows build instructions.
- Rebuilt the PCI ROM using original **TASM 4.1 / Microsoft LINK 3.65 / EXE2BIN /
  Cirrus CHKSUM 1.30**. The 32 KiB image matches the first half of `japan.BIN`,
  and the padded 64 KiB dump matches all of `japan.BIN`, with zero differing bytes.
- Rebuilt the **VLB/ISA** variant with the same tools; it matches the archived
  `VGA.BIN` byte for byte. Documented the source switches and byte-level
  differences from the PCI variant in [rom/VLB.md](rom/VLB.md).
- Added 27C256 preparation, header/checksum verification, correct handling of
  the two 64 KiB donor dumps, programming offsets and read-back comparison.
  ROM reproduction is a software verification result, not a hardware test.

### Verification status

| Check | Converted 001 | Revision 002 |
| --- | ---: | ---: |
| DRC findings | 297 (236 errors, 61 warnings) | **0** with the one documented alternative-ROM courtyard rule |
| ERC findings | 279 (52 errors, 227 warnings) | **0** |
| Unconnected PCB items | 0 | **0** |
| PCB/schematic parity findings | 0 | **0** |
| Electrical pin groups matching the original board | 362 | **362** |
| Original component values preserved | 129 | **129** |

The [preserved 002 validation reports](kicad/validation/revision-002/)
record the status of this historical release.
**Revision 002 and the rebuilt VLB ROM have not been tested on a physical card.**
The upstream 50 MHz and motherboard reports below describe earlier hardware.

## 543xVL-001 — upstream revision

Corrected a configuration strap and modified the RAS0/RAS1 selector. This is the
revision supplied in the [original source/Gerber archive](gerber/543xVL-001.zip).
The upstream history does not identify further changes in detail. It is the
baseline used for our schematic, BOM and connectivity comparisons.

## 543xVL-000 — upstream initial draft

Initial board draft, as recorded by the original author. No more detailed
change list is available in the supplied history.

# Features and limitations

- VESA Local Bus interface and a two-layer PCB.
- CL-GD5430, CL-GD5434 or CL-GD5440, as specified by the upstream design;
  see the compatibility and RAS-selector notes below.
- **2 MiB DRAM** with four 256K x 16-bit memory chips.
- Integrated VGA RAMDAC. The GD5434 data book specifies pixel clocks up to
  135 MHz; supported display modes depend on the chip, memory and driver.
- Components may be sourced from suitable PCI donor cards. Check each donor's
  part number, package, memory and supply requirements against the BOM.
- Optional internal VGA Feature Connector J2; external VGA output is J1.

The [original author reports](https://github.com/matt1187/543xVL/blob/main/readme.md#feartures)
50 MHz VLB operation with zero wait states on an
ASUS 486 VLB motherboard (report dated 2025-12-05), and successful operation on
an Alaris Leopard 486SLC2 system. These are historical reports for the original
hardware, not a tested frequency or motherboard compatibility guarantee for 007.

The upstream notes also report lower performance with GD5430 than with S3 Trio
cards and occasional stripes/noise on TFT displays with some donor chips.
This repository does not contain a controlled benchmark or a verified fix for
that analogue-output issue. No physical tests of revision 007 have been run.


# Assembly notes

- Use CL-GD5430, CL-GD5434 or CL-GD5440; see the chipset compatibility notes below before choosing a donor.
- R1-R5, R100 and R101 are configuration straps. Fit R1-R4, R100 and R101; leave R5 unpopulated.
- Fit only one RAS selector: RAS0 for GD5430/GD5440, or RAS1 for GD5434. Both are listed in the BOM to cover the chipset variants.
- U11 is an optional 93C46A **Microwire (3-wire)** EEPROM, separate from the video BIOS EPROM. Use **93C46AT-I/SN** with the standard SOIC-8 pinout. The **93C46AX** rotated-pinout variant does not fit electrically.
- J2 is an optional 26-pin VGA Feature Connector carrying digital pixel data and timing/control signals for compatible video add-ons. It is not required for normal VGA output and may be left unpopulated. Add-on compatibility has not been tested; verify its pinout before connecting anything.
- Electrolytic labels match the BOM ratings: C1/C3/C7 **10 uF, 16 V**; C4 **33 uF, 25 V**; C90/C91/C92 **47 uF, 16 V**. The specified EEEHP1C100R parts at C1/C3/C7 are **bipolar**. C4 and C90-C92 are polarized; follow their polarity marks. The original CAD symbols and pads retain their polarity markings.
- U7 is a 5 V 74LS245 bus transceiver between the ROM data pins and the ISA data bus. On **revisions 002–007**, fit either SN74LS245DW/DWR (wide SOIC-20) or SN74LS245NSR (narrow SOP-20); both use 1.27 mm pitch. Use the matching DW or NS paste/stencil export. SSOP DBR and TSSOP parts do not fit. The original 001 PCB supports the wide package only. See [U7 packages and fabrication](kicad/README.md#u7-packages-and-fabrication).
- The selected ROMs are **M27C256B-10F1** (100 ns, UV-erasable FDIP-28) or **M27C256B-10C1** (100 ns, OTP PLCC-32). The PLCC part cannot be UV-erased. The optional DIP socket is **ICO-628-SGT**, without a locking-lead suffix.
- Fit one BIOS ROM: U8 (27C256 or SST27SF512, DIP-28, 15.24 mm row spacing) or U8A1 (27C256, PLCC-32). The footprints overlap and are alternatives. U8A1 is a direct-solder PLCC footprint; the project does not specify a compatible socket. The unsupported PLCC socket purchase row has been removed from the BOM.
- For Flash, fit **SST27SF512-70-3C-PGE** in the U8 socket and **R103 = 10 kohm**. For either EPROM option, retain **R103 = 0 ohm**. Optional **JP4**, with R104, selects two banks. See [population and off-board programming](rom/FLASH.md); U11 is separate from this BIOS storage.
- D3/R102 are the optional +5 V indicator pair. TP1-TP8 are exposed copper pads on the back and require no fitted components. See [service features](kicad/SERVICE.md).
- X1 requires a **5 V**, 14.31818 MHz, 7.0 x 5.08 mm SMD oscillator. Pin 1 is enable, pin 2 GND, pin 3 output and pin 4 VCC. The footprint name contains `ASV`, but the 3.3 V Abracon ASV series is not suitable for this board's 5 V supply. The BOM specifies the 5 V ASL series with the matching pinout; the complete ASL-14.31818MHZ code uses the default +/-100 ppm, -10 to +70 C, tri-state, bulk configuration.

## Jumper settings

JP1 connects the card IRQ to the ISA interrupt line when closed; leave it open
unless the intended software needs that interrupt. JP2 is the original **>33 MHz**
bus-timing strap; its label is not a guarantee that a particular motherboard or
chip will run above 33 MHz. JP3 uses three independent pairs, **1-2, 3-4, 5-6**;
follow the PCB's **64 MB / 32 MB / 2 GB LFB address** diagram. Those labels are
linear-framebuffer base addresses, not fitted DRAM capacities. Choose an address
compatible with the system memory map and driver. The generator buys five shunts
but does not choose or certify a motherboard-specific strap combination.

## Chipset compatibility

| Chip | Status for this PCB |
| --- | --- |
| CL-GD5430 / CL-GD5434 / CL-GD5440 | The three chipsets specified by this project. Select the RAS strap for the installed chip as described above. |
| CL-GD5436 | Not a supported substitute. The January 1996 data book explicitly excludes it from VL-Bus support. Earlier preliminary documents list VLB more broadly, so they are not sufficient evidence of compatibility. |
| CL-GD5446 | Experimental candidate only, not a qualified substitute. Its manual describes VLB operation but explicitly states that the device is marketed as PCI-compatible only and VLB functionality is not guaranteed. Pin functions, straps, memory configuration and BIOS would need checking, followed by hardware testing. |

References: Cirrus Logic [CL-GD543X/'4X Preliminary Data Book v6.0, January 1996, Features](https://www.dosdays.co.uk/media/cirrus_logic/CL-GD543X_Preliminary_Data_Book_V6.0_Jan1996.pdf#page=1)
and [CL-GD5446 Technical Reference, November 1996, section 4.1, page 4-5](https://vgamuseum.info/images/doc/cirrus/cl-gd5446technical.pdf#page=80).
No additional chipset has been validated on this board as part of this review.

## Connector selection and mechanics

Use J1 **L77HDE15SD1CH4FVGA**, optional J2 **TST-113-01-L-D**, JP1/JP2
**M20-9990245**, JP3 **M20-9980345**, and **M7566-05** shunts. The
[mechanical review](gerber/MECHANICAL.md) records pin grids, body clearances,
socket and bracket selection, and finished-hole tolerances. Revision 004 corrects
J1 and jumper drills. Confirm the connector/bracket fit with the actual chassis
before committing to a large PCB batch.

# Bill of materials and design files

- [Revision 007 bill of materials (CSV)](gerber/543xVL-007.csv)
- [Connector mechanics and purchasing details](gerber/MECHANICAL.md)
- [JLCPCB ordering settings and fabrication notes](gerber/ORDERING-JLCPCB.md)
- [Component datasheets, drawings and complete BOM index](datasheets/README.md)
- [KiCad 9 project, local libraries, 3D renders and validation](kicad/README.md)
- [Revision 007 universal PCB Gerbers/drills — direct ZIP](https://github.com/adsdevdoo/543xVL/releases/download/v007-tools-1.9.1/543xVL-007-PCB.zip)
- [All PCB versions and source tags](#all-pcb-versions)
- [Historical revision 001 archive: Gerbers, KiCad 5 sources and PDFs](gerber/543xVL-001.zip)

The BOM was initially reconciled on 2026-12-13 against **both** `GD5434.sch` and
`GD5434.kicad_pcb` inside the revision 001 archive. The archive contains older
documentation too. The revision 002 BOM carries these corrections forward and
adds U7's narrow NS package and corrects U11's pinout-specific order code for
the current KiCad 9 PCB. Revision 003 retained those selections; revision 004 adds exact connector, memory, ROM and passive order codes plus removable shunts. Revision 005 adds the service/Flash/LED parts and explicit population rules. Revision 006 corrected the LS38/MID resistors and VDD feed; revision 007 removes SW1 and keeps only JP4; see the electrical review before assembly.

| References | Value/package in the schematic and PCB | Corrected manufacturer part |
| --- | --- | --- |
| R23 | 100 ohm, 0805 | CRCW0805100RFKEAC |
| R29 | 15 ohm, 0805 | CRCW080515R0FKEAC |
| R16-R18, R30, R34 | 1 kohm, 0805 | CRCW08051K00FKEAC |
| R19, R26-R27, R33, R41 | 10 kohm, 0805 | CRCW080510K0FKEAC |
| R31, R35 | 12 kohm, 0805 | CRCW080512K0FKEAC |
| R52 | 0 ohm jumper, 0805 | CRCW08050000Z0EAC |
| C4 | 33 uF, 5 x 5.8 mm can | EEEFPE330UAR (25 V, polarized) |
| C90-C92 | 47 uF, 5 x 5.8 mm can | EEEFPC470UAR (16 V, polarized) |
| D1 | FDLL457A, MiniMELF / SOD-80 | FDLL457A |
| U7 | 74LS245, shared SOIC-20 DW / SOP-20 NS, pitch 1.27 mm (002–007 PCB) | SN74LS245DWR **or** SN74LS245NSR |
| U11 | Optional 93C46A, standard SOIC-8 pinout | 93C46AT-I/SN; do not use the rotated-pinout AX variant |
| D3, R102 | Optional green 0805 power LED, 1 kohm series resistor | APT2012SGC, CRCW08051K00FKEAC |
| R103 | Back-side 0805: 0 ohm EPROM / 10 kohm Flash | CRCW08050000Z0EAC / CRCW080510K0FKEAC |
| R104 | Optional Flash bank pull-down, 1 kohm, used with JP4 | CRCW08051K00FKEAC |
| U8 Flash alternative | 64 KiB, 70 ns, 5 V read, DIP-28 | SST27SF512-70-3C-PGE (obsolete/NOS) |
| X1 | 14.318 MHz label, 7.0 x 5.1 mm SMD footprint | ASL-14.31818MHZ (5 V; full frequency retained from the original BOM) |

The capacitor replacements preserve the 5 mm can diameter and 5.8 mm height;
observe polarity when assembling C4 and C90-C92. C1, C3 and C7 retain the original
bipolar 10 uF EEEHP1C100R parts. U7 now specifies the LS device shown in the CAD files instead
of silently substituting the HCT device from the old BOM.

Some schematic symbols do not specify an exact orderable device. FB1 is labelled
`Ferrite_Bead` without an impedance specification; its original 10 uH
MLZ2012N100LTD25 inductor selection is retained and is not a newly qualified
ferrite-bead replacement. U10 uses a generic `7438` label and retains the original
74LS38 selection; U11 uses `93CxxA` and retains the optional 93C46A selection.
F1's existing 0805L020/16YR is specified as **200 mA hold / 500 mA trip** to remove
the ambiguity in the old `~500mA` description.

The CSV keeps its export metadata before the `Item,Qty,Reference(s),...` header.
Import the component table starting at that header; each subsequent non-empty
row has **eight comma-separated fields**. There are **135 purchase rows**, including
optional/alternative devices, the bracket and five removable shunts. This is not
135 simultaneously fitted PCB components. The item and quantity columns describe
the GD5434 + DIP/socket + LED population; Qty 0 marks DNP/optional/alternative rows. The MPN
column contains manufacturer codes, and the final column explains population
choices. The base CSV uses the recommended Samsung population. The generator
also retains Mosel as an experimental option; selecting it is not required for
the standard build. Retain the same exact DRAM type/speed
across U2-U5. GPU and DRAM entries are
donor/NOS targets; actual stock and assembled-board operation are not guaranteed.

## Optional memory population

**Recommended population: four Samsung KM416C256BJ-6 chips (U2–U5). No memory
replacement is required.** They provide the intended 5 V, 256K x16 FPM interface,
60 ns access grade and SOJ-40 package, with 2 MiB total capacity. The original
author's [assembled card](photo/543xVL_1.jpg) and operating reports above support
this choice. Our revised PCB 007 has not yet been tested on physical hardware.

The electrical audit compares the Cirrus guaranteed output HIGH of at least
2.4 V with Samsung's required input HIGH of at least 2.4 V. The resulting
**2.4 - 2.4 = 0 V** before the small series-resistor leakage drop means that
these worst-case limits do not prove a positive static HIGH noise margin.
It does **not** mean that the GPU actually outputs only 2.4 V, that the actual
margin is zero, or that Samsung is unsuitable. The actual margin and signal
quality require measurements on the assembled card. Keep this calculation as
an engineering qualification item, not as an instruction to replace working
memory.

| Choice for all U2–U5 | Selection | Limits / status |
| --- | --- | --- |
| KM416C256BJ-6 | **Recommended default** / `--dram samsung` | Original 5 V FPM, 60 ns, SOJ-40 choice; suitable for the existing interface and footprint. No replacement required. Worst-case margin limitation is explained above. |
| V53C16256SHK50 | Experimental option / `--dram mosel` | 5 V FPM, SOJ-40 candidate; VIH 2.0 V gives about 0.399 V calculated HIGH margin under the cited conditions. Use **55 ns** tRAC from the AC table. Preliminary document conflicts and hardware validation remain open; not an established improvement over Samsung. |

Both selections fit the existing footprint; choose four matching parts. Do not
substitute generic HK50, EDO or 3.3 V devices. The schematic/silkscreen retain the
Samsung default label. See [pinout, calculations, datasheet caveats and commands](engineering/DRAM-OPTIONS.md).

Standard Samsung configuration (also selected when `--dram` is omitted):

```sh
python assembly/generate.py --dram samsung --output build/samsung
python release/bundle.py --dram samsung --rom flash --dual-bios --output build/samsung-kit.zip
```

Component selection is based on the CAD files and manufacturer data; the changed
selections have not been bench-tested on an assembled card. References used:

- [Vishay CRCW-C resistor values, size codes and ordering information](https://www.vishay.com/docs/28773/crcwce3.pdf)
- [Panasonic EEEFPE330UAR: 33 uF, 25 V, 5 x 5.8 mm](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEEFPE330UAR)
- [Panasonic EEEHP1C100R: 10 uF, 16 V, 5 x 5.8 mm](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEEHP1C100R)
- [Panasonic EEEFPC470UAR: 47 uF, 16 V, 5 x 5.8 mm](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEEFPC470UAR)
- [onsemi FDLL457A, MiniMELF / SOD-80](https://www.onsemi.com/download/data-sheet/pdf/fdll457a-d.pdf)
- [Texas Instruments SN74LS245DWR, SOIC-20](https://www.ti.com/product/SN74LS245/part-details/SN74LS245DWR)
- [Abracon ASL oscillator: supply, package, pinout and ordering](https://abracon.com/Oscillators/ASL.pdf)
- [TDK MLZ2012N100LTD25 inductor specifications](https://product.tdk.com/en/search/inductor/inductor/smd/info?part_no=MLZ2012N100LTD25)
- [Littelfuse 0805L hold/trip current definitions](https://www.littelfuse.com/assetdocs/littelfuse_ptc_0805l_datasheet.pdf?assetguid=3b1fa5dc-24aa-4363-b543-edb057c2fffa)
- [Microchip 93C46A, Microwire EEPROM](https://www.microchip.com/en-us/product/93C46A)

# Assembly tools and diagnostics

[Download the self-contained assembly map](https://github.com/adsdevdoo/543xVL/raw/refs/heads/main/assembly/assembly.html)
and open the saved HTML locally. GitHub's file preview does not execute it.
The [map/generator instructions](assembly/README.md) cover pin/net tracing, component search,
front/back views, saved mounting progress and purchase/fit CSV exports.

[![Interactive assembly map](assembly/preview.png)](assembly/README.md)

```sh
python assembly/generate.py --rom flash --dual-bios --u7 ns --output assembly/generated/dual
```

Use [DIAG543X.COM and its source](diagnostics/README.md) from real DOS for ROM/VBE
information, VGA/banked VRAM checks and visual patterns. These destructive VRAM
tests clear the screen and do not replace physical prototype qualification.

# Drivers and ROM

- [Cirrus Logic BIOS dumps from PCI donor cards (ZIP)](rom/rom.zip)

The original project lists Windows 3.1, Windows 9x, Windows NT 3.51 and NT 4.0
drivers. Driver packages are **not included** in this repository and have not
been tested with revision 007 in this work. Select drivers for the installed
chip and operating system. The files linked below are BIOS ROMs, not drivers.

For the new electrically erasable DIP option, follow [Flash population, bank
packing and programmer instructions](rom/FLASH.md). The supplied
[64 KiB image](rom/rebuilt/alpine-1.10b-vlb-dual.bin) contains two identical VLB
banks; the ordinary 27C256 preparation instructions below still use 32 KiB.

## ROM source code

The [Cirrus/Quadtel Alpine BIOS 1.10B sources](rom/src/alpine-1.10b/) are now
included in this repository, with the original bytes and copyright notices
preserved. They come from the
[archive hosted by DOS Days](https://www.dosdays.co.uk/media/cirrus_logic/CL543X110B_Firmware.ZIP).
Its `ALPBIOS.DOC` release notes date version 1.10B to 1994-06-28.

See [the build instructions and comparison results](rom/BUILD.md). On 64-bit
Windows with native **Python 3.10+**, run `py -3 rom/build_rom.py` from the repository root.
The script fetches hash-pinned original **TASM 4.1, Microsoft LINK 3.65,
EXE2BIN and Cirrus CHKSUM 1.30**, runs them in DOSBox-X, and builds all 28 linked
assembly modules without source changes. The [32 KiB rebuilt ROM](rom/rebuilt/alpine-1.10b-pci.bin)
matches the first half of `japan.BIN` **byte for byte**. The
[64 KiB rebuilt dump](rom/rebuilt/japan-rebuilt.bin) also matches the complete
`japan.BIN` after adding its erased `FF` upper half. Both comparisons have
**zero differing bytes**; see the [report](rom/rebuilt/comparison.json) and
[original tool output](rom/rebuilt/build-original.log).

The [32 KiB VLB ROM](rom/rebuilt/alpine-1.10b-vlb.bin) is also rebuilt with the
same original tools. It matches the archive's **VL/ISA `VGA.BIN` byte for byte**.
Build it with `py -3 rom/build_rom.py --variant vlb`; see the
[VLB build instructions and PCI comparison](rom/VLB.md). This image already
has the correct size and checksum for a 27C256; no trimming is necessary.
It has not yet been tested on a physical 543xVL board.

The first 32 KiB of this repository's `japan.BIN` match
`AVGA/54XX-046/VGAPCI34.BIN` and `AVGA/54XX-046/VGA_PCI.BIN` in that archive
**byte for byte** (SHA-256
`c62f7aefa62a241943c56e93514d6540fed27fd727db048c249f2d155954446d`).
The original-tool rebuild now reproduces these bytes as well, with a valid
header and checksum. Two clean builds produced identical results. This verifies
reproduction of the supplied image; no new hardware compatibility is claimed.
Sources matching the other supplied BIOS, version 1.22, have not been located.

The historical build uses DOS tools including TASM, `link4`, `make`, `exe2bin`
and `chksum`. The release notes distinguish `BIOS.BAT` for VL/ISA output
(`VGA.BIN`) from `BIOS.BAT P` for PCI output (`VGA_PCI.BIN`). These are build
variants, not confirmation that every resulting image works on this PCB.
The source files retain Cirrus/Quadtel copyright notices; public availability
does not make them open-source software or place them under this project's license.

[SeaVGABIOS](https://github.com/coreboot/seabios) is an open-source alternative
codebase, but its [Cirrus configuration](https://github.com/coreboot/seabios/blob/master/vgasrc/Kconfig)
explicitly targets QEMU/Bochs emulation and is not intended for real Cirrus
hardware. It is not a ready-to-program replacement for this board's BIOS.

## Preparing a 27C256 image

The 27C256 holds **32 KiB (32,768 bytes)**. Both files in `rom/rom.zip` are 64 KiB
dumps with a 32 KiB option ROM at offset zero. Keep bytes `0x0000` through
`0x7FFF` for programming; do not load the full 64 KiB dump into a 27C256 buffer.

| Archive member | BIOS version string | Bytes 0x8000-0xFFFF |
| --- | --- | --- |
| `CL_GD5430PCI_generic.BIN` | 1.22 | Duplicate of the first 32 KiB |
| `japan.BIN` | 1.10B | All `FF` |

These are alternative BIOS images, not two halves to concatenate. Select the BIOS
appropriate to your hardware; the project does not provide a compatibility matrix
for both images across all three chipsets. A valid checksum establishes image
integrity, not hardware compatibility.

Save the following as a temporary Python script and run it with Python 3 **from
the repository root** (`python path/to/script.py`, or `py -3 path/to/script.py` on
Windows). It reads the original ZIP without modifying it, checks the exact input
hashes, header, length and checksum, then writes both 32 KiB images to
`rom/prepared/`. Existing generated files with those names are replaced.

```python
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

expected = {
    "CL_GD5430PCI_generic.BIN": "9a2c64402a18800acade30931e283bed6b97b34edafe24d70044a20aa34df530",
    "japan.BIN": "eb94c0429e842287503bb2af8ab92d3756b6a195e4a94e536418dbf379e76447",
}
images = []
with ZipFile("rom/rom.zip") as archive:
    for name, digest in expected.items():
        data = archive.read(name)
        if len(data) != 65536 or sha256(data).hexdigest() != digest:
            raise ValueError(f"Unexpected input dump: {name}")
        image = data[:32768]
        if image[:3] != bytes.fromhex("55 AA 40"):
            raise ValueError(f"Invalid 32 KiB option-ROM header: {name}")
        if sum(image) % 256 != 0:
            raise ValueError(f"Invalid option-ROM checksum: {name}")
        images.append((Path(name).stem + "_27C256.bin", image))

output = Path("rom/prepared")
output.mkdir(parents=True, exist_ok=True)
for name, image in images:
    target = output / name
    target.write_bytes(image)
    print(f"{target}: {len(image)} bytes, SHA-256 {sha256(image).hexdigest()}")
```

Expected SHA-256 hashes of the prepared files:

| Output file | SHA-256 |
| --- | --- |
| `CL_GD5430PCI_generic_27C256.bin` | `465469bfcc0da7f60fef98b223010a995926c618aefabcc94217c1a676dc78f8` |
| `japan_27C256.bin` | `c62f7aefa62a241943c56e93514d6540fed27fd727db048c249f2d155954446d` |

In the EPROM programmer, select the exact manufacturer/device variant, load one
prepared file at buffer and device offset zero, and use the programming voltage
specified for that device. Blank-check the EPROM, program it, then read it back
and compare all 32,768 bytes with the selected file. Install it in the matching
U8 or U8A1 footprint with the correct pin-1 orientation. U11 is not the BIOS ROM.







# License
The project is free for non-commercial reproduction. Do not sell it on Ebay or other platforms for profit. Do not make a closed source derivative. Share your experiences and ideas with the community.

This work is licensed under a [Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License][cc-by-nc-sa].

[![CC BY-NC-SA 4.0][cc-by-nc-sa-image]][cc-by-nc-sa]

[cc-by-nc-sa]: http://creativecommons.org/licenses/by-nc-sa/4.0/
[cc-by-nc-sa-image]: https://licensebuttons.net/l/by-nc-sa/4.0/88x31.png


# Assembly kits, printable guide and test records

Generate a complete kit for the selected population:

```sh
python release/bundle.py --rom flash --dual-bios --bank-select jumper --u7 dw --output release/generated/my-kit.zip
python release/verify_bundle.py release/generated/my-kit.zip
```

Or export configuration JSON from the map and pass `--config configuration.json`.
The [browser kit generator](https://adsdevdoo.github.io/543xVL/kit.html) creates
the complete ZIP without installing Python. For offline use, save its HTML and
the matching `kit-library.zip`; select that library in the page.
The [release instructions](release/README.md) describe custom ROM banks, archive
contents and the full local/CI validation pipeline. Kits use the rebuilt VLB
BIOS by default; Flash is always programmed off-board.

The [printable guide](docs/print/assembly-guide-007.pdf) includes assembly order,
polarity and strap notes, both mounting sides and the schematic. Use the
[blank worksheet](docs/print/test-passport-007.pdf) and
[JSON passport tool](testing/README.md) for actual board measurements and DOS logs.
The physical prototype remains untested until those records are completed.
