# Rebuilding Alpine BIOS 1.10B with original TASM/LINK

The original Borland **TASM 4.1** and Microsoft **LINK 3.65** reproduce the
supplied BIOS **byte for byte**. The build uses all 28 assembly modules with
unchanged source bytes, followed by Microsoft's EXE2BIN and Cirrus's CHKSUM.
No JWasm compatibility edits or binary patches are applied.

The 32 KiB result matches `japan.BIN[0:32768]`. Appending 32 KiB of erased `FF`
bytes also reproduces the complete 64 KiB `japan.BIN` dump exactly.

This is the default **PCI** build. The same script also reproduces the original
**VL/ISA** image using `--variant vlb`. See [VLB instructions and differences
from PCI](VLB.md) for its binary, checks and source-level comparison.

## Run the verified build

Requirements: **64-bit Windows** and native **Python 3.10+**. Tested with Python
3.13. The first run downloads the pinned tools; no system installation or
administrator access is needed. DOSBox-X runs silently without opening a window.

From the repository root in PowerShell:

```powershell
py -3 rom/build_rom.py
```

If the `py` launcher is unavailable, use `python rom/build_rom.py`.
Tools are cached in the Git-ignored `rom/.tools/original/` directory. Every
download and cached executable is checked against its SHA-256 hash before use.

The results are:

| File | Purpose |
| --- | --- |
| `rom/build/alpine-1.10b-pci.bin` | **32 KiB image for a 27C256**. |
| `rom/build/japan-rebuilt.bin` | **64 KiB dump**, identical to the entire `japan.BIN`; not a 27C256 programming buffer. |
| `rom/build/comparison.json` | Both byte comparisons, hashes, source and tool details. |
| `rom/build/build-original.log` | Actual TASM/LINK/EXE2BIN/CHKSUM output. |
| `rom/build/dos-*/` | Fresh DOS build directory with source copies, commands, objects, map and logs. |

Each run creates a new staging directory. The script requires both comparisons
to be identical before publishing the result files. A failure leaves diagnostics
in that staging directory and may leave older successful results in the output
directory, so always check the command's exit status.

Repeat offline, using a different output directory:

```powershell
py -3 rom/build_rom.py --offline --output-dir rom/build/repeat
Get-FileHash rom/build/alpine-1.10b-pci.bin -Algorithm SHA256
Get-FileHash rom/build/repeat/alpine-1.10b-pci.bin -Algorithm SHA256
Get-FileHash rom/build/japan-rebuilt.bin -Algorithm SHA256
```

`--tools-dir PATH` selects another cache containing the exact tool files listed
below. Missing tools in offline mode, altered source files, unexpected executable
hashes, build failures and ROM mismatches are errors.

## Sources and tools

[`src/alpine-1.10b/`](src/alpine-1.10b/) contains the 88 original source/support
files imported from the [Cirrus/Quadtel archive hosted by DOS Days](https://www.dosdays.co.uk/media/cirrus_logic/CL543X110B_Firmware.ZIP).
The source bytes, CP437 text, DOS EOF markers and line endings are preserved.
[`src/manifest.json`](src/manifest.json) records their hashes and the names of
omitted prebuilt binaries. Archive SHA-256:

```text
a7981559f6f6d83e44257d45dd02f7170558f70c9cd86dc63ee5cfeb69e37ffd
```

The following are original DOS executables, not reimplementations. This identifies
a toolchain verified to reproduce the ROM; it does not establish which exact
tool versions Cirrus originally used in 1994.

| Tool | Source | Executable SHA-256 |
| --- | --- | --- |
| Borland TASM 4.1 | [Technical University of Cluj-Napoca archive](https://ftp.utcluj.ro/pub/users/cemil/asm/ALP4STUDents/Kit_Tasm/Kit_Tasm/TASM.EXE) | `cafc42bbd1df39ab36e775be74ccb82c0a80da7d2a6dff4dcc2f16ba0e220f95` |
| Microsoft LINK 3.65 | [Microsoft MS-DOS repository, pinned revision](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/TOOLS/LINK.EXE) | `124a3c800edc16b60f696d35a9dfec798b68b78fe2ca90c5988ea76bdeab1a8a` |
| Microsoft EXE2BIN | [Same MS-DOS distribution](https://github.com/microsoft/MS-DOS/blob/2d04cacc5322951f187bb17e017c12920ac8ebe2/v4.0/src/TOOLS/EXE2BIN.EXE) | `a66a3875d7f310d95312651f38d0b43246d3bacfa720f28c49445fcc10bbfa8f` |
| Cirrus CHKSUM 1.30 | `CLTOOLS/CHKSUM.COM` in the source archive above | `9bfddf831db777948992474abc5a8b1773eeabb8574d371a7f04823f36abfaec` |
| DOSBox-X 2026.12.01, x64 Release | [Official portable release](https://github.com/joncampbell123/dosbox-x/releases/tag/dosbox-x-v2026.12.01) | `54348b10dad4286619b8e778ed670a46e3f77160fc3a27fb146ef485d09cbe4d` |

The DOSBox-X release archive SHA-256 is
`631ec7d088e60695bedf567b02d586fc0d8217b6b144588a3992064200141ab6`.
The script extracts only the selected executables and DOSBox's license, not any
prebuilt ROM from the downloaded archives. Tool executables are cached locally
and are not committed to this repository. Original copyright notices remain in
the sources; they are not relicensed under the hardware project's CC BY-NC-SA.

## What the DOS build does

Only the fresh build directory is mounted as DOS drive C. It contains:

- `SRC`: all 88 unchanged source/support files.
- `LIB`: copies of `CONFIG.INC`, `BIOSDATA.INC`, `ARGFRAME.INC` and
  `AVGA/OPTIONS.INC`, restoring the `..\lib\` paths used by `RW_STATE.ASM`.
- `TOOLS`: the four verified DOS executables.
- `OUT`: initially empty apart from the generated linker response file.

`rom.zip`, the reference dump and previously built ROMs are never mounted in
DOSBox. Python reads `japan.BIN` only after compilation, linking and checksumming
have completed, for the final comparison.

The PCI configuration is `AVGA/54XX-046`, with `ADAPTER`, `ANALOG`, `NO_EMUL` and
`PCI` defined. The VLB configuration omits `/dPCI` entirely; `PCI=0` would still
activate `IFDEF (PCI)` and is incorrect. Each of the 28 modules is assembled
from `C:\SRC`, for example for PCI:

```text
tasm /w0 /Zd /iAVGA /iAVGA\54XX-046 /dADAPTER /dANALOG /dNO_EMUL /dPCI VGAPOD,C:\OUT\VGAPOD
```

The subsequent commands, run in `C:\OUT`, are:

```text
link /m /l /noe @LINK.RSP
exe2bin ROM.EXE ROM.BIN
copy ROM.BIN PRECHK.BIN
chksum ROM.BIN
```

The generated `BUILD.BAT` checks error levels after each step. `LINK.RSP` preserves
the original object order from the makefile, `AVGA.LNK` and `NEWVGA.LNK`:

```text
PROMVGA VCP AVGA OPTIONS REGTBL XALTSEL BIOSDATA CLUTIL FONT OEM EXT ANA_EXT
RW_STATE CLVESA VGAPOD VGAA VGAB VGAC VGAD VGAE VGAF VGAG VGAH VGAI VGAUTIL
VGAJ VGAK VGAL
```

The archive's makefile names `link4` and passes `/w`. This verified recipe uses
Microsoft LINK 3.65; its unsupported `/w` option is omitted. The original
`COMMON` end segment works without modification. The generated MZ executable
has zero relocations, and EXE2BIN produces 32,767 bytes. Cirrus CHKSUM appends
the final byte `21` for PCI or `CA` for VL/ISA, yielding a 32,768-byte ROM
with a zero checksum.

TASM reports some "Instruction can be compacted with override" warnings, and
LINK reports L4021 (no stack segment). These occur in the successful matching
build and are retained in the log; no code is rewritten to suppress them.

## Verified results, 2026-12-13

Two clean runs, including an offline repeat, produced identical ROMs and
comparison reports. The 88 source files remain unchanged, both in the repository
and in the actual DOS assembly directory.

| Output | Comparison | Different bytes | SHA-256 |
| --- | --- | --- | --- |
| [32 KiB ROM](rebuilt/alpine-1.10b-pci.bin) | First 32 KiB of `japan.BIN` | **0** | `c62f7aefa62a241943c56e93514d6540fed27fd727db048c249f2d155954446d` |
| [64 KiB dump](rebuilt/japan-rebuilt.bin) | Entire `japan.BIN` | **0** | `eb94c0429e842287503bb2af8ab92d3756b6a195e4a94e536418dbf379e76447` |

Evidence: [comparison report](rebuilt/comparison.json) and
[original build log](rebuilt/build-original.log). The option-ROM header is
`55 AA 40`, and the checksum over the 32 KiB image is zero modulo 256.
The upper 32 KiB of the full dump are generated as `FF` bytes, without copying
bytes from the reference. For a 27C256, use the **32 KiB** file.

This verifies reproduction of the supplied BIOS, not new chipset compatibility
or a hardware test of an assembled board.
