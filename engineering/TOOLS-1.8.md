# Tools 1.8 — six additions without a physical card

PCB **007** and the VLB/PCI ROM images are unchanged. Four matching Samsung
KM416C256BJ-6 remain the recommended standard; replacement is not required.
Physical qualification remains **UNTESTED / REVIEW_REQUIRED**.

## 1. Hardware BitBLT, DIAG543X 1.5

Run `DIAG543X BLT > BLT.TXT` on an idle DOS test system. This changes the display
to VBE 101h and destroys an 8 KiB VRAM scratch area. Ten cases program the actual
Cirrus BitBLT registers and compare all 8 KiB with a CPU reference, including
bytes outside the destination rectangle:

| Case | Operation |
| --- | --- |
| 1 | Source copy |
| 2–5 | XOR, AND, OR, inverted source |
| 6–7 | Black and white ROP fill |
| 8–9 | Overlapping copy, forward and reverse |
| 10 | Constant 8×8 pattern fill |

The 128-byte scratch pitch keeps GR25/27 zero, respecting the documented early
GD5434 screen-to-screen restriction. The test uses the common 8-bit pixel
operations, not GD5436-only GR33 solid fill. GR2F is accessed only on the A0
family. ROM signature/checksum, CR27 and VBE mode/window properties gate access;
unsupported adapters return SKIP. Busy polling is bounded by 36 BIOS ticks and
1,000,000 polls. Timeout resets the engine, reports ERROR and restores the mode.
Esc is checked between cases. The original visible image is not restored.

`BLTCASE,n` identifies a case; `BLTRESTORE,PASS` means the previous mode was
queried after restoration, not that every register or framebuffer byte retained
its old value. `SUMMARY` field 1 counts completed BLT cases for this command;
the parser retains its legacy `completed_burn_cycles` field and additionally
exposes `blt.completed_cases`. The public COM has no fault-injection code enabled.

Both GD5430 and GD5434 models in pinned 86Box 6.0 run all seven commands:
INFO, REGS, AUTO, DEEP, MODES, MODETEST and BLT. Separate injected-corruption and
injected-timeout builds prove failure detection and mode restoration on GD5434.
S3 rejects BLT in the existing DOSBox-X negative suite. These are emulator tests,
not validation of physical silicon revisions or every BitBLT mode.

Sources: [Cirrus Alpine Technical Reference](../datasheets/cirrus/Alpine-Technical-1995.pdf),
PDF pages 284–297; [assembly implementation](../diagnostics/DIAG543X.ASM);
[fault runner](../diagnostics/test_blt.py). Repeat on Windows:

```text
python diagnostics/build.py --test
python emulator/run.py
python diagnostics/test_blt.py
python diagnostics/test_bootdisk.py
```

## 2. Memory errors to nets and component pins

[Memory fault map](memory-faults.html) reads the captured TXT records, shows
word-bit histograms and first/bounded error samples, and links to actual netlist
endpoints. All four DRAMs' data, address and control pins are included.

A failed bit in a CPU word does **not** prove which of the 64 MD lines failed.
The current tool has no qualified CPU-address/lane permutation for each Cirrus
register configuration. It therefore retains all data-line candidates instead
of guessing one chip. Selecting an independently identified physical MD line
narrows to its exact GPU and DRAM pins. Common controls, solder joints, GPU and
power can also cause errors. A clean log does not select a faulty component.

## 3. Digital ROM and glue-logic model

[Bus logic](bus-logic.html), [source](bus_logic.py), [JSON](bus-logic.json):
eight ROM bus states, eight cascaded LS38 states and 32 five-input F260 states.
Pin contracts are checked against the schematic. U7 DIR follows /MEMR, enable
follows /EROM; ROM /OE follows /MEMR and /CE follows /EROM. Five negative
scenarios cover wrong direction, inverted OE, two ROMs, host contention and a
missing R33 pull-up. An open collector with no pull-up becomes Z/X, not HIGH.

This is a stable, zero-delay digital model. GPU EROM decoding is an external
input, not a reimplementation of Cirrus/ISA/VLB protocols. Propagation skew
between ROM /OE and U7 DIR can create transient overlap that a truth table
cannot exclude. The existing LS38 SPICE rise-time calculation remains separate.
ISA→XD direction does not provide in-system Flash programming. Fit one ROM only.

## 4. Actual GPU-to-DRAM routing paths

[Path viewer](memory-paths.html), [source](memory_paths.py), [JSON](memory-paths.json):
**116 source-to-receiver paths per GPU population**. A graph is built from
track centrelines, pad contacts, via lands and the selected series resistors.
Intersections and T junctions are split; copper-width overlaps use explicit short
centreline connectors. Layer crossings require a via or plated pad. Disconnected
paths fail the build. Synthetic tests exercise branches, an open and a missing via.

Reported length is the shortest graph route, not an electromagnetic solution.
Pad/via contacts and resistor interiors contribute zero; centreline portions
inside pads remain included. Branches outside the selected route, vertical via
barrels and component delay are excluded. Copper zones are not used for these
signal paths. Multiple equivalent routes may exist. Via count means layer
transitions; touched via lands are recorded separately. Receiver spread compares
paths of the **same signal**, not unrelated data/control signals.

Delay is calculated only after entering a ps/mm coefficient and describing the
assumed stackup/source. It excludes reflections, RC loading, component delay and
edge-rate effects. It is not a timing pass or measured skew.

## 5. Population-specific placement/CPL

[Placement viewer](placement.html) accepts `configuration.json`. It exports SMD
CPL, all fitted assembly coordinates and JSON, with side, KiCad angle, MPN and
BOM ID. DNP and non-placement items are excluded. A socketed ROM is listed as
manual insertion; only its socket occupies the placement coordinate. U7 DW/NS
share the anchor; their MPN, package and existing stencil selection differ.

The [exporter](../assembly/export_placement.py) compares 131 native footprint
anchors/angles with KiCad 9 CLI POS. Coordinates use millimetres, X right and Y
up, with the same absolute KiCad origin as Gerber; Y is negative on this board.
U2–U5 use the symmetric SOJ pad-row/body centre, offset +0.635/−0.127 mm
from the legacy native anchor in board coordinates. Both points are retained. Both sides use the same
top view; the pin-1 diagram does not mirror bottom components. The KiCad
angle, normalized to 0–360 degrees, is **not** a JLCPCB library rotation correction: inspect its assembly
preview, especially polarized parts, SOJ/QFP and bottom-side R103. Coordinates
do not establish assembly-service availability for donor/NOS parts.
Column names, metric coordinates and top/bottom layers follow the
[JLCPCB CPL format](https://jlcpcb.com/help/article/pick-place-file-for-pcb-assembly).

Every Python and browser kit contains:

- `manufacturing/placement/cpl-smd.csv`
- `manufacturing/placement/assembly-coordinates.csv`
- `manufacturing/placement/placement.json`

## 6. Compare diagnostic sessions

[Session comparison](compare.html) accepts up to 20 TXT logs per side, maximum
1 MiB each. Select matching commands, e.g. REGS/DEEP/BLT, and record board,
BIOS/bank and conditions. Duplicate record types in one side must be compared
separately. Missing tests are explicitly unmatched.

The report includes register XORs, decoded nominal clock/timing changes, mode
lists, errors, statuses, samples and BIOS ticks, plus original log hashes and
user-supplied conditions. Frequencies are calculated from settings, not measured;
BIOS ticks are not a controlled benchmark. Exported JSON is an observation,
not an automatic physical PASS or diagnosis. Files stay in the local browser.

## Rebuild and verify

`python release/run.py --prebuilt-dos` runs the complete CAD/software/kit pipeline
using hash-bound DOS evidence produced by the Windows job. KiCad Python exports
placement; the release Python environment builds paths and reports. CI additionally
runs the real original DOS toolchain and pinned emulators, then checks published
release hashes and live Pages downloads. All five pages are self-contained and
included in offline kits, Pages and the versioned release.
