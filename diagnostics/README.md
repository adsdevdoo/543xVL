# DIAG543X — real-mode DOS diagnostic

[DIAG543X.COM](bin/DIAG543X.COM) is a small **386-or-newer, real-mode DOS** utility
with [assembly source](DIAG543X.ASM). Run from real DOS on the test machine;
Windows NT command prompts and virtualized video adapters do not expose the
physical card. It does not program a ROM or change card clock/voltage settings.

| Command | Operation |
| --- | --- |
| `DIAG543X` or `DIAG543X INFO` | C000 ROM header, declared size and checksum; VBE-reported memory/OEM; guarded Cirrus CR27 identification |
| `DIAG543X TEST` | Destructive **64 KiB** mode-13h video-memory test, five passes |
| `DIAG543X VBE` | Destructive test of all VBE-reported banked memory, up to **4 MiB**, via mode 101h |
| `DIAG543X PATTERN` | RGB/gray ramps; keys **1–5** select red/green/blue/white/black, **G** restores ramps, **H** selects a grid, **Esc** exits |
| `DIAG543X AUTO` | INFO, TEST and VBE without keyboard interaction; does not run the interactive pattern screen |

TEST/VBE/PATTERN change the display mode and clear its contents. They restore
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
**3** VBE mode/bank operation failed. AUTO retains an earlier failure if a later
VBE test is skipped. Text output identifies the individual failing stage.
The utility cannot diagnose a card that prevents the machine from reaching DOS.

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
return codes 0, 1 and 2. A mode/bank BIOS failure (code 3) was not fault-injected.

Validation used DOSBox-X **svga_s3** and **vgaonly**. These tests exercise software
control flow, memory patterns and error reporting; they do **not** qualify
real Cirrus hardware, the Cirrus-register branch, signal integrity, temperature,
50 MHz operation, or the rebuilt VLB BIOS. Physical testing remains pending.
