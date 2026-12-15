# Cirrus VLB BIOS test bench

The unmodified rebuilt Alpine 1.10B **VLB** ROM boots in **86Box 6.0 build 9001**
with both GD5430 VLB and GD5434 VLB, each configured for **2 MiB** VRAM.
The machine is AMI SiS471 / i486DX2-66 / 16 MiB RAM, booting FreeDOS 1.4.
`INFO`, `REGS`, `AUTO`, `DEEP`, `MODES` and `MODETEST`, `BLT` complete with DOS exit code 0
on both models. [Exact logs and hashes](evidence/results.json) are emulator
evidence; the [physical compatibility matrix](../compatibility/README.md) remains empty.

## Repeat on Windows

Python 3.10+ is required. From the repository root:

```powershell
python diagnostics/build.py --test
python emulator/run.py
python emulator/run.py --offline
python emulator/run.py --verify
```

The first run downloads the three hash-pinned dependencies in
[dependencies.json](dependencies.json) into ignored `emulator/.cache/`.
Use `--cache PATH`, `--output PATH` or `--timeout SECONDS` when needed; the timeout
is per VM (default 900 seconds). `--verify` is portable and checks evidence against
the current ROM, diagnostic, bench scripts and exact raw DOS log bytes.

Each run creates a separate VM directory and a disposable FAT12 floppy. A batch
file runs the diagnostic, checks its DOS return codes and writes the results to
that floppy. No host disk, network, user VM or global 86Box preferences are mounted
or edited. Only the process started for this run is stopped after the completion
marker has been written and closed. Failed/partial results are retained and make
the runner exit nonzero. The Windows CI job repeats both boots.

The AMI CMOS seed configures a 1.44 MB A: drive, VGA and 16 MiB memory. It includes
the conventional checksum over 10h–2Dh and the AMI extended checksum over 34h–7Bh
excluding 3Eh/3Fh. AMI rejects an all-zero extended checksum; the final byte 7Bh
is seeded to 1. This is an isolated emulator configuration, not a recommended
CMOS image for a physical motherboard. Machine/video ROM files themselves are
not patched. The system BIOS is fetched into the cache and is not redistributed
in this repository or release kits. FreeDOS and 86Box archives are likewise
downloaded from the linked upstream releases rather than bundled here.

## Diagnostic correction found by this bench

[The 1.2 regression log](evidence/diag-1.2-cirrus-bank-alias.txt) exposed an assumption
in the diagnostic, not a measured DRAM failure. Alpine's `VbeWinCtrlFunc` writes
only DL into GR09. Mode 101h uses 4 KiB granularity, so its 8-bit bank index wraps
at 1 MiB even when the controller reports 2 MiB total VRAM.

DIAG543X **1.3** reads the selected bank back with VBE 4F05h, probes the last bank
before writing memory, and falls back from 101h to **107h** when the bank cannot
be represented. Alpine mode 107h uses 16 KiB granularity. Every later bank change
is also verified. A failed set/get or another truncated mode returns ERROR,
rather than reporting a successful incomplete test. The DOSBox-X regression
suite separately injects a bank-readback mismatch and tests the mode fallback.

Reference implementation: original archived
[CLVESA.ASM](../rom/src/alpine-1.10b/AVGA/CLVESA.ASM), `VbeModeInfo` and
`VbeWinCtrlFunc`; [AVGA.ASM](../rom/src/alpine-1.10b/AVGA/AVGA.ASM),
`Is_16K_Granularity`. Original BIOS source files and PCI/VLB image bytes are unchanged.

## Limits

The two 86Box card models are Orchid emulations with our ROM substituted, not a
cycle-accurate model of this PCB. GD5440 is not covered by these runs. Emulator
BIOS tick durations are not hardware benchmarks. No claims follow about VGA
signal quality, real DRAM timing, 50 MHz operation, electrical noise, supply
margin, thermal behaviour or connector fit. See the separate
[electrical audit](../engineering/README.md#electrical-audit).

BitBLT now compares ten hardware operations against the CPU reference.
`python diagnostics/test_blt.py` additionally checks separate corrupted/timeout
binaries on GD5434; the public COM never enables these injections.

## Tooling 1.9: BIOS trace and expanded regression

The regular Windows suite now also runs BLTEXT (64 cases) and BIOS (14 cases)
on both Cirrus models. The separate Linux/WSL trace interpreter is built from
a hash-pinned 86Box source archive using `build_trace.py`; `run_trace.py` records
original-ROM I/O until a DOS marker. It does not replace the Windows regression
binary or modify ROM bytes. `engineering/rom_trace.py` verifies every write's
opcode and exact original LINK line-map binding.

[Trace viewer](../engineering/rom-trace.html) · [raw evidence](trace-evidence/results.json) ·
[build dependencies, reproduction and scope](../engineering/TOOLS-1.9.md#4-original-bios-startup-trace).
Polling counts can vary; event order is not nanosecond timing. The physical
revision remains untested, and the standard Samsung remains recommended.
