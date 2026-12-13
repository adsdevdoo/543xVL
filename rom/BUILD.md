# Building the Alpine BIOS 1.10B

This recipe builds a **32 KiB PCI BIOS from the archived assembly sources** on
Windows using Python, JWasm and JWlink. It does not copy or patch an existing ROM.
The result is reproducible with the pinned tools below, but **does not match
`japan.BIN` byte for byte**. It has not been tested on a physical 543xVL card.

## Sources

[`src/alpine-1.10b/`](src/alpine-1.10b/) contains 88 original source and text files
from the [Cirrus/Quadtel 1.10B archive hosted by DOS Days](https://www.dosdays.co.uk/media/cirrus_logic/CL543X110B_Firmware.ZIP).
The original bytes, CP437 text, DOS EOF markers and line endings are preserved.
This includes the assembly sources, includes, font tables, historical makefiles,
batch files and `ALPBIOS.DOC` release notes. Prebuilt ROMs and executable utilities
from the download are omitted. Their names are listed in
[`src/manifest.json`](src/manifest.json), together with every imported file's
SHA-256 hash. The build verifies these hashes before doing any work.

Original archive SHA-256:

```text
a7981559f6f6d83e44257d45dd02f7170558f70c9cd86dc63ee5cfeb69e37ffd
```

The source files retain their Cirrus/Quadtel copyright notices and are not
relicensed under the hardware project's CC BY-NC-SA license. Public availability
of the historical source archive is not an open-source license grant.

## Reproduce the build on Windows

Requirements: native Windows Python 3.10 or later, and an internet connection
for the first run. This recipe was tested with Python 3.13. No DOS emulator,
system installation, administrator access, TASM or Microsoft LINK is required.

From the repository root in PowerShell:

```powershell
py -3 rom/build_rom.py
```

If Python is installed without the `py` launcher, use:

```powershell
python rom/build_rom.py
```

The script downloads the following **fixed releases from their authors' GitHub
repositories**, checks both archive and executable SHA-256 hashes, and caches
them with their license files under `rom/.tools/`:

| Tool | Release archive | Archive SHA-256 |
| --- | --- | --- |
| JWasm 2.21 | [JWasm_v221_win32.zip](https://github.com/Baron-von-Riedesel/JWasm/releases/download/v2.21/JWasm_v221_win32.zip) | `6aec90bdbbfea705bdcdc64ab3bf8424cb2cecb93b88613ff0f70ff366e2cdca` |
| JWlink 2.0 | [JWlinkb_v20_win32.zip](https://github.com/Baron-von-Riedesel/jwlink/releases/download/v2.0/JWlinkb_v20_win32.zip) | `8527d933548c8c9a5129a840af368c65c78425d8a57258f0cd06ad596428d33c` |

It assembles all 28 linked modules in a fresh directory, links them in the order
specified by the historical makefiles, pads with zero bytes to 32,768 bytes and
sets the last byte so that the sum of the complete ROM is zero modulo 256.
It checks the `55 AA 40` option-ROM header, PCI data signature, end-label addresses
and checksum, then compares the image against bytes `0x0000` through `0x7FFF`
of `japan.BIN` in `rom/rom.zip`. The reference dump is read **only for validation
and comparison**, and is not an input to the assembler, linker or ROM generation.

Outputs:

- `rom/build/alpine-1.10b-pci.bin`: newly assembled 32 KiB image.
- `rom/build/comparison.json`: hashes, byte counts and all differing offset ranges.
- `rom/build/stage-*/`: adapted source copies, all 28 objects and listings,
  `build.log`, `link.lnk`, `rom.map` and the unpadded `rom.raw`.

Each invocation uses a fresh staging directory, retaining it for inspection.
The two result files are replaced after a successful build. A failed invocation
may leave results from an earlier run; always check the command's exit status.
Build products and downloaded tools are ignored by Git. They are not installed
elsewhere on the machine.

For an offline repeat after the first successful run:

```powershell
py -3 rom/build_rom.py --offline --output-dir rom/build/repeat
Get-FileHash rom/build/alpine-1.10b-pci.bin -Algorithm SHA256
Get-FileHash rom/build/repeat/alpine-1.10b-pci.bin -Algorithm SHA256
```

The hashes should match. `--tools-dir PATH` selects an alternative tool cache.
The script deliberately rejects modified source files and unexpected tool hashes.

## Build configuration and compatibility changes

The selected configuration is `AVGA/54XX-046` with `ADAPTER`, `ANALOG`, `NO_EMUL`
and `PCI` defined. This is the PCI configuration corresponding to the archived
`VGAPCI34.BIN` / `VGA_PCI.BIN` that match `japan.BIN`. It is not a newly selected
VLB BIOS variant: the original project's dump also identifies itself as a PCI BIOS.

Assembler options:

```text
-omf -Zm -Zg -Cu -DADAPTER -DANALOG -DNO_EMUL -DPCI
-I. -IAVGA/54XX-046 -IAVGA
```

JWasm is MASM-compatible rather than a TASM clone. `build_rom.py` applies these
compatibility changes **only to the staging copies**:

| Original construct | Build-copy change and reason |
| --- | --- |
| DOS line endings and EOF bytes | Normalize line endings and remove EOF markers for parsing. |
| `WARN`, `NOWARN`, `%LIST`, `%NOLIST` | Remove TASM warning controls; translate listing controls to `.LIST` / `.XLIST`. |
| `IFDEF (symbol)` / `IFNDEF (symbol)` | Remove parentheses so JWasm tests the intended symbol. |
| Short string equates in `OEMDEF.INC` | Use explicit text equates for the three spaces and `54xx`; avoid interpreting them as integers. |
| `PUBLIC` on three structure types | Omit type exports; all structure field definitions remain present. |
| `XMODE_REGS_EXTRA = $ - offset supp_struc` | Use the equivalent `s_sr07` structure-field offset instead of JWasm's current segment location. |
| Forward table-count expressions in `EXT.ASM` | Move the same expressions after the labels they reference so they export numeric values. |
| `..\lib\` includes in `RW_STATE.ASM` | Use the headers actually present in the archive through the include paths. The archive has no `lib` directory. |
| `ar14 db (?)` | Use `ar14 db ?`. |
| `VGAL.ASM` mixed `COMMON` / `PUBLIC` segment | Make its end labels absolute at `0x7FFF`; JWlink otherwise appends the COMMON segment. Python supplies the zero padding and checksum byte. |

The historical link order is retained. JWlink warning 1014 (no stack segment)
is disabled because an option ROM uses the caller's stack. Chip settings and
video-mode tables are not deliberately changed by this recipe.

## Verified comparison, 2026-12-13

The checked-in [rebuilt ROM](rebuilt/alpine-1.10b-pci.bin) and
[machine-readable comparison](rebuilt/comparison.json) were produced by the
script above. Two independent runs with fresh object directories produced the
same ROM and comparison report.

| Check | Result |
| --- | --- |
| Source files verified / modules assembled | 88 / 28 |
| Linked bytes before padding | 31,407 |
| Final length | 32,768 bytes |
| Option-ROM header | `55 AA 40` |
| Sum modulo 256 | `0` |
| PCI data structure | `PCIR` at `0x01B0`, identical to the reference's 24-byte structure |
| Rebuilt SHA-256 | `3bb361428fbf92e55f3774bead0edd530994758b20999a47179313f574b2d8da` |
| `japan.BIN[0:32768]` SHA-256 | `c62f7aefa62a241943c56e93514d6540fed27fd727db048c249f2d155954446d` |
| Byte-for-byte identical | **No** |
| Different bytes at equal offsets | **28,752** |
| First differing offset | `0x0004` |

The large positional difference count does not mean that 28,752 bytes of source
logic were changed. The entry jump targets `0x2B19` in this rebuild versus
`0x2B2B` in the reference, so code placement and address fixups differ. There are
also different no-op encodings used for alignment: at `0x0184` the rebuilt image
contains repeated `2E 8B C0`, while the reference uses `87 DB`.
These observations explain some differences; they do **not** establish complete
functional equivalence or attribute every difference solely to the toolchain.

The original downloaded package's **prebuilt** `AVGA/54XX-046/VGAPCI34.BIN`
and `VGA_PCI.BIN` do match `japan.BIN[0:32768]` exactly. That earlier comparison
is separate from this new compilation. Reproducing those historical bytes with
the original TASM/LINK toolchain remains unverified.

Keep the project's existing ROM dumps for hardware use until the rebuilt image
has been tested on the intended chip and board. The checked-in rebuild is for
inspection and development; checksum validity alone does not establish that it
will initialize a physical card correctly.
