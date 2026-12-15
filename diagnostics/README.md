# DIAG543X 1.6 — real-mode DOS diagnostic

[DIAG543X.COM](bin/DIAG543X.COM) is a small **386-or-newer, real-mode DOS** utility
with [assembly source](DIAG543X.ASM). Run from real DOS on the test machine;
Windows NT command prompts and virtualized video adapters do not expose the
physical card. It does not program a ROM or change card clock/voltage settings.

| Command | Operation |
| --- | --- |
| `DIAG543X` or `DIAG543X INFO` | C000 ROM header, declared size and checksum; VBE-reported memory/OEM; guarded Cirrus CR27 identification |
| `DIAG543X REGS` | Read-only bounded Cirrus register snapshot for the offline decoder; unsupported GPUs return status 2 |
| `DIAG543X BLT` | Ten guarded hardware BitBLT operations against a CPU reference |
| `DIAG543X BLTEXT` | 64 seeded cases, overlap and 64 KiB crossings; compare all 128 KiB including guards |
| `DIAG543X BIOS` | 14 text/cursor/scroll/font/DAC/pixel service tests, with direct memory/port checks |
| `DIAG543X TEST` | Destructive **64 KiB** mode-13h video-memory test, five passes |
| `DIAG543X VBE` | Destructive test of all VBE-reported banked memory, up to **4 MiB**, via mode 101h or the verified-bank fallback 107h |
| `DIAG543X WALK` | 32 walking-one/walking-zero 16-bit patterns across the VBE-reported banked memory |
| `DIAG543X RANDOM` | Deterministic bank-seeded xorshift32 data; write and regenerate to verify |
| `DIAG543X MARCH` | Word-oriented March C- with ascending and descending logical addresses |
| `DIAG543X DEEP` | WALK, RANDOM and MARCH in sequence; stops on failure, skip or cancellation |
| `DIAG543X PATTERN` | RGB/gray ramps; keys **1–5** select red/green/blue/white/black, **G** restores ramps, **H** selects a grid, **Esc** exits |
| `DIAG543X BURN 100` | Repeat VGA + VBE tests for 100 cycles; default 10, accepted range 1–9999; stop on error/skip or Esc |
| `DIAG543X MODES` | List up to 256 BIOS-listed VBE modes, resolution, depth, attributes and availability |
| `DIAG543X MODETEST` | Set each supported graphics mode with an ordinary VBE ID, query the current mode and restore the previous mode |
| `DIAG543X AUTO` | INFO, TEST and VBE without keyboard interaction; does not run the interactive pattern screen |

All memory tests, BLT, BLTEXT, BIOS, MODETEST and PATTERN change the display mode; memory tests
and PATTERN overwrite video memory. They restore
the previous video mode on normal completion, not its old framebuffer/palette
contents. Run after saving work, from a plain DOS prompt. Redirect textual
results if needed: `DIAG543X AUTO > RESULT.TXT`.

The memory passes use an address/bank-dependent pattern and `0000`, `FFFF`,
`5555`, `AAAA`. For each pass, every bank is written before any bank is verified,
which also exposes aliased banks. VBE testing requires a supported readable/
writable 64 KiB window A at A000, an integral bank step, packed 8-bit pixels and
1–64 reported 64 KiB blocks. An unsupported BIOS/window is **SKIP**, not PASS.
Mode/bank BIOS errors are reported separately. This is a useful screening test,
not a comprehensive DRAM timing, all-video-mode or bus-stress qualification.

INFO checks the declared C000 ROM bytes and can therefore see motherboard BIOS
shadow RAM. It searches for a Cirrus signature before accessing extended VGA
registers, preserves/restores SR6 and index selectors, and reports raw CR27.
Masked IDs A0/A8 identify the GD5430 family/GD5434 using the original Alpine
source conventions. GD5440 still requires checking the package marking.
Other IDs remain unmapped; a signature or ID is not proof of board compatibility.

DOS `ERRORLEVEL`: **0** completed without a detected error; **1** invalid ROM,
checksum failure or memory mismatch; **2** unsupported VBE test skipped;
**3** VBE mode/bank operation failed; **4** invalid command/argument; **5** cancelled with Esc. AUTO retains an earlier failure if a later
VBE test is skipped. Text output identifies the individual failing stage.
The utility cannot diagnose a card that prevents the machine from reaching DOS.

## Long runs and structured reports

`BURN n` runs INFO once and then n pairs of TEST/VBE. It stops at the first
failing, unsupported or cancelled stage. Esc is sampled between 64 KiB read
banks; the current display mode is restored on normal failure/cancellation.
This is a cycle limit, not a guaranteed run time. `SUMMARY` records completed
cycles, cumulative mismatching words, BIOS ticks and DOS exit code. Tick time
is approximately 54.925 ms; the counter handles midnight and saturates at
32 bits. It is not a precision benchmark.

A failed memory stage records the **first bank, byte offset, expected word
and actual word**, plus the total mismatching-word count. The logical VRAM
byte address is `bank * 65536 + offset`. MODETEST checks BIOS mode selection,
not pixel correctness, monitor acceptance or every refresh rate. PATTERN is
the separate manual image-quality check. A malformed/unterminated mode list
is rejected rather than read without a bound.

Capture each command into a separate file in DOS:

```dos
DIAG543X BURN 100 > BURN.TXT
DIAG543X DEEP > DEEP.TXT
DIAG543X MODES > MODES.TXT
DIAG543X MODETEST > MODTEST.TXT
```

Convert on the modern workstation (Python 3.10+):

```sh
python diagnostics/report.py BURN.TXT --output burn.json --csv burn.csv
```

[report.py](report.py) accepts 1.1–1.6 logs and reads `RESULT`, `MODE`,
`BANK`, `BIT`, `ERROR` and `SUMMARY` CSV records
among the human-readable lines. It rejects missing/duplicate summaries so a
truncated or concatenated capture cannot silently become a valid report.
Hexadecimal mode/bank/offset/word fields become integers in JSON/CSV. Empty
error-detail fields are represented by zeros; they matter only when the
error count is nonzero. Reports do not identify the board or physical BIOS
bank automatically: attach them to the [board passport](../testing/README.md).

Examples from the emulator: [two cycles](bin/burn.json),
[mode checks](bin/modetest.json), [first memory error](bin/failtest.json),
[BIOS failure](bin/biosfail.json), [cancelled run](bin/abort.json).

## Deep memory tests and error distribution

The new tests use the same guarded mode-101h/window-A requirements and **4 MiB
maximum** as VBE. An unsupported window is SKIP. Esc is checked at bank
boundaries; the old video mode is restored on ordinary completion or failure.
DEEP does not replace BURN: BURN continues to repeat the original TEST/VBE pair.

- WALK writes and verifies each of 16 walking-one and 16 walking-zero word patterns.
- RANDOM uses xorshift32 shifts 13/17/5, seeded per bank with
  `(bank << 16) ^ 0x0543A005`. Verification regenerates the identical sequence.
- MARCH runs `up(w0); up(r0,w1); up(r1,w0); down(r0,w1); down(r1,w0); up(r0)`
  over the banked logical address space. It is word-oriented; it does not
  claim exhaustive bit-coupling, timing or retention-fault coverage.

Each mismatching word contributes once to `BANK,test,hex-bank,count` and once
to every differing bit in `BIT,test,decimal-bit,count`. Bit totals can therefore
exceed the mismatching-word total. `ERROR,test,hex-bank,hex-offset,hex-expected,hex-actual`
retains the first **64 mismatch events per stage**; repeated addresses in later
passes are separate events. These records precede that stage's RESULT. The
bank here is a **64 KiB video-memory bank**, not the physical BIOS bank.

Logical address/bit statistics help reproduce failures but do not automatically
map them to U2-U5: memory organization and the tested chip determine that mapping.
Elapsed BIOS ticks describe the run and are not a calibrated benchmark.

Emulator evidence: [DEEP](bin/deep.json), [WALK fault](bin/failwalk.json),
[RANDOM fault](bin/failrand.json), [MARCH fault](bin/failmarc.json). Each new
command is also tested separately without fault injection. Only the normal
binary is published; physical card testing remains pending.

## Rebuilding

On Windows, reuse the project's [hash-pinned original TASM/LINK toolchain](../rom/BUILD.md):

```sh
python diagnostics/build.py --test
# After the ROM toolchain has already been cached:
python diagnostics/build.py --offline --test
```

The builder verifies/downloads the same TASM 4.1, Microsoft LINK 3.65, EXE2BIN
and DOSBox-X tools as the ROM builder. It assembles a tiny-model DOS COM image;
`.model tiny` precedes `.386` to retain 16-bit segments. Proprietary tool
binaries stay in ignored `rom/.tools/`; intermediate files stay in ignored
`diagnostics/build/`. The ROM source archive itself is not modified.

Outputs: [binary and source/tool hashes](bin/build.json), [assembler/linker log](bin/build.log),
and emulator logs for [INFO](bin/info.txt), [TEST](bin/test.txt), [VBE](bin/vbe.txt),
[AUTO](bin/auto.txt), [unsupported VBE](bin/skip.txt),
[injected VGA corruption](bin/failtest.txt) and [injected banked corruption](bin/failvbe.txt).
The injected-error build exists only in the temporary test directory; the
published COM is the normal build. Automated checks assert output and DOS
return codes **0–5**, including invalid/overflowing arguments, injected BIOS failure and cancellation. BURN runs two complete cycles in the regression test; MODETEST exercises the BIOS set/query path. Fault-injected executables remain in the ignored build directory.

DOSBox-X **svga_s3** and **vgaonly** exercise control flow, memory patterns and
error reporting. The separate [86Box bench](../emulator/README.md) boots the
rebuilt VLB BIOS on **GD5430 VLB and GD5434 VLB**, verifies CR27 identification
and passes INFO/REGS/AUTO/DEEP/MODES/MODETEST with 2 MiB on each model. Neither bench
qualifies physical hardware, signal integrity, temperature or 50 MHz operation.

## Version 1.3: bank aliasing found on the Cirrus bench

Alpine 1.10B mode 101h uses 4 KiB granularity with an 8-bit bank register: it
wraps after 1 MiB even when VBE reports 2 MiB. Version 1.2 therefore reported
aliased memory as mismatches. Version 1.3 reads back each bank with VBE 4F05h,
probes the final required bank before writing, and falls back to **107h** with
16 KiB granularity if 101h cannot address it. A mismatched bank in the fallback
is a BIOS error (exit 3), never a silently truncated memory test.

Mode 107h is 1280×1024×8; a physical display must accept the selected mode.
The previous mode is restored after completion/error/cancellation. Unsupported
mode/window capabilities remain SKIP. Regression evidence:
[forced bank failure](bin/bankwrap.json), [forced 101h fallback](bin/fallback.json),
[actual two-chip Cirrus runs](../emulator/evidence/results.json). ROM source and
binary bytes are unchanged; only the diagnostic's bank handling changed.

## Version 1.4: register snapshot and boot disk

`DIAG543X REGS > REGS.TXT` emits bounded `REGDUMP/REG/REGEND` records followed
by `SUMMARY`. The [decoder](../engineering/registers.html) accepts only complete
supported captures and explains MCLK, memory, refresh and selected documented
timing bounds. It does not program frequencies. See the
[register allowlist and limitations](../engineering/TOOLS-1.7.md).

The [FreeDOS floppy/Gotek builder](BOOTDISK.md) provides a default INFO/REGS
menu and an explicitly selected VRAM-write test menu, with per-command logs.
Both boot paths have emulator evidence. A successful emulator run does not
qualify a real adapter or establish analogue signal/timing margins.

## Version 1.5: hardware BitBLT

`DIAG543X BLT > BLT.TXT` runs ten hardware/CPU-reference operations in VBE 101h,
destroying 8 KiB scratch VRAM. It restores and queries the old mode, has a
bounded busy timeout and rejects unsupported adapters. Common GD5430/5434
registers and the early-GD5434 pitch constraint are respected.

See [cases, source pages and limitations](../engineering/TOOLS-1.8.md#1-hardware-bitblt-diag543x-15),
[positive emulator logs](../emulator/evidence/results.json) and
[injected-error/timeout evidence](blt-evidence/results.json).
The write-test boot menu now includes BLT. The new offline tools
[map errors to candidate pins](../engineering/memory-faults.html) and
[compare captured sessions](../engineering/compare.html).

## Version 1.6: BLTEXT and BIOS

`BLTEXT` adds 64 reproducible 8-bit BitBLTs (seed 0x54319007), overlap in both
directions, source/destination crossing 64 KiB, and seven ROPs. All 128 KiB of
scratch VRAM, including guards, is compared against a separate 128 KiB DOS
allocation. Regenerate descriptors with `python diagnostics/blt_cases.py`; the
TASM build rejects a stale `BLTEXT.INC`. Extra source modules are
[BLTEXT.ASM](BLTEXT.ASM) and [BIOSCHK.ASM](BIOSCHK.ASM).

`BIOS` checks 14 text/cursor/scroll/string/DAC/font/pixel cases. Both commands
require the guarded Cirrus path, check restoration of the saved mode and clear
the display; old screen/palette contents are not restored. BIOS mismatches use
exit 1, allocation/bank/mode/timeout errors use 3. INFO errors are retained.

Both commands passed on the GD5430/GD5434 emulator models. Five separate negative
builds cover BLT/BLTEXT corruption and timeout, plus a BIOS mismatch. The published
COM has no injected faults. The boot menu's write-test choice includes all three
BLT, BLTEXT and BIOS commands. [Cases, limits and source pages](../engineering/TOOLS-1.9.md)
and [interactive coverage](../engineering/diagnostic-coverage.html).
