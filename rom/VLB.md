# Alpine 1.10B: VLB build and comparison with PCI

[`rebuilt/alpine-1.10b-vlb.bin`](rebuilt/alpine-1.10b-vlb.bin) is a **32,768-byte
VL/ISA option ROM**, assembled from the original 1.10B sources using Borland
TASM 4.1, Microsoft LINK 3.65, EXE2BIN and Cirrus CHKSUM 1.30. The original
[`BIOS.BAT`](src/alpine-1.10b/AVGA/54XX-046/BIOS.BAT) selects this configuration
without `P`; `P` defines `PCI` and selects the PCI build.

Two clean builds produced identical results. A byte comparison against
`AVGA/54XX-046/VGA.BIN` from the original, hash-verified source archive found
**zero different bytes**. The 88 source/support files are unchanged. This
reproduces Cirrus's VL/ISA release; physical operation on this board has not
been tested in this work.

The [reproducible 86Box bench](../emulator/README.md) now boots this exact image
on GD5430 VLB and GD5434 VLB models. Both pass INFO, AUTO, DEEP, MODES and MODETEST
with DIAG543X 1.3 and 2 MiB VRAM. This validates those emulated configurations;
it does not establish POST, timing or video quality on a physical 005 card.

## Build and program

Use native Python 3.10+ on 64-bit Windows, from the repository root:

```powershell
py -3 rom/build_rom.py --variant vlb
# Repeat with the verified tool cache, without downloads:
py -3 rom/build_rom.py --variant vlb --offline --output-dir rom/build/vlb-repeat
Get-FileHash rom/build/vlb/alpine-1.10b-vlb.bin -Algorithm SHA256
Get-FileHash rom/build/vlb-repeat/alpine-1.10b-vlb.bin -Algorithm SHA256
```

The default output directory is `rom/build/vlb/`. It contains
`alpine-1.10b-vlb.bin`, `vlb-comparison.json`, `build-vlb.log`, and a fresh
`dos-*/` directory containing commands, objects and `OUT/ROM.MAP`.
The build fails if its result does not match the original VL/ISA image's
SHA-256. The comparison report also counts differences against the first
32 KiB of `japan.BIN`. That PCI comparison is expected to differ.

The only assembly-option change from PCI is omission of `/dPCI` from **all
28 modules**. Do not define `PCI=0`: the source uses `IFDEF`, not a numeric
test. For example:

```text
tasm /w0 /Zd /iAVGA /iAVGA\54XX-046 /dADAPTER /dANALOG /dNO_EMUL VGAPOD,C:\OUT\VGAPOD
```

Link order, source layout, other options and tool hashes are the same as in
the [original-tool recipe](BUILD.md). Reference binaries are never mounted
in DOSBox or used to construct the output. No bytes are patched after the
original CHKSUM tool runs.

For a **27C256**, load this 32 KiB file at buffer/device offset zero. It is
already the correct size; do not append the erased upper half of `japan.BIN`
or combine PCI and VLB images. Follow the device-specific programming voltage,
blank check and full read-back comparison in the [main README](../readme.md#preparing-a-27c256-image).
The separate 93C46A U11 EEPROM is not this BIOS ROM.

## Measured binary differences

PCI here means the rebuilt 1.10B `alpine-1.10b-pci.bin`, which is identical to
`japan.BIN[0:32768]`; it does not mean the unrelated 1.22 donor dump.

| Property | PCI / japan first 32 KiB | VL/ISA |
| --- | --- | --- |
| Image length | 32,768 bytes | 32,768 bytes |
| Header | `55 AA 40` | `55 AA 40` |
| BIOS banner at `0x0039` | `CL-GD543x PCI VGA BIOS Version 1.10B` | `CL-GD543x VGA BIOS Version 1.10B` |
| PCI data structure | `PCIR` at `0x01B0`, vendor `1013`, device `00A8` | Absent |
| Header bytes `0x0006..0x0013` | Zero-filled reserved fields | Product word `5256`, message pointer `0039`, zero word, `77 CC`, `VIDEO ` |
| POST entry (`POWER_ON_START`) | `0x2B2B` | `0x2B11` |
| `VIDEO_SET_MODE` | `0x30A3` | `0x3039` |
| `VIDEO_PARAMETERS` | `0x46E8` | `0x45F2` |
| Final checksum byte at `0x7FFF` | `21` | `CA` |
| Sum of all image bytes modulo 256 | 0 | 0 |

There are **29,417 different bytes at equal offsets** (3,351 equal bytes).
This does not mean 29,417 bytes of independently changed logic: removing
the PCI structure, text and routines shifts subsequent instructions, data
and their address operands. The linker maps show a final table displacement
of `0xF6` (246 bytes), with earlier displacements varying by location.
For example, the 2,048-byte 8x8 font block is identical at PCI `0x604F` versus
VLB `0x5F59`, and the 4,096-byte 8x16 font block is identical at PCI `0x697F`
versus VLB `0x6889`.

| Image | SHA-256 |
| --- | --- |
| PCI | `c62f7aefa62a241943c56e93514d6540fed27fd727db048c249f2d155954446d` |
| VL/ISA | `8300ac5eae62695da4db9262a7bb21bf2377ef0cdc426357575ce5e93b1cf9d4` |

Machine-readable evidence: [comparison report](rebuilt/vlb-comparison.json)
and [original DOS build log](rebuilt/build-vlb.log). The report checks the
known archive image hash without downloading a prebuilt ROM; the additional
byte-for-byte archive comparison above was performed during validation.

## Functional differences in the source

The `PCI` conditionals occur in four files:

- [`AVGA/OEMDEF.INC`, lines 133-137](src/alpine-1.10b/AVGA/OEMDEF.INC#L133)
  chooses the banner with or without `PCI`.
- [`AVGA/VCP.ASM`, lines 86-114 and 313-329](src/alpine-1.10b/AVGA/VCP.ASM#L86)
  chooses the legacy header fields or PCI header and `PCIR` data structure.
  The VL/ISA image has no PCI vendor/device identification structure.
- [`VGAPOD.ASM`, lines 223-262](src/alpine-1.10b/VGAPOD.ASM#L223) adds PCI-only
  POST code: query PCI BIOS through INT 1Ah, identify a GD5430, locate device
  `1013:00A0`, then clear bit 0 of PCI configuration byte `0x30` to disable
  its expansion ROM. This sequence is absent from the VL/ISA build.
- [`VGAB.ASM`, lines 332-398](src/alpine-1.10b/VGAB.ASM#L332) adds a PCI-only
  mode-setting workaround for GD5434 part-status values `26`, `2A` and `88`.
  Through PCI BIOS it searches for Intel devices `8086:04A3` and `8086:0486`,
  then clears byte-merge-control bits at configuration offsets `0x7D` (bit 5)
  and `0x40` (bit 0), respectively. VL/ISA omits this PCI chipset workaround.

The common VGA initialization, mode support, memory configuration, EEPROM
handling and fonts are built from the same source configuration. The bus
variant alone does not add chipset support or alter the board's straps,
timings or physical wiring. Reproducing the original image is not evidence
of a speed improvement or successful POST on a particular motherboard.
