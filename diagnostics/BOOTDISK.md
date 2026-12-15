# FreeDOS diagnostic floppy / Gotek builder

From the repository root, with Python 3.10 or later:

```sh
python diagnostics/bootdisk.py
python diagnostics/bootdisk.py --offline
```

The first command downloads the hash-pinned official FreeDOS 1.4 Floppy Edition
into `emulator/.cache`. The second uses the verified cache. A custom location is
accepted with `--cache`. Output is `diagnostics/generated/543xVL-007.img` (1,474,560
bytes) plus a JSON manifest. `--output` changes the path. No physical disk is
written. The release builder ZIP contains the same scripts and DIAG543X sources;
extract it first and run the same command from its root.

The original FreeDOS image hash and archive hash are checked before modification.
The builder replaces only startup files and adds our program/batch instructions.
It retains the underlying FAT12 boot system. FreeDOS is fetched by the user,
not redistributed in our builder ZIP. Upstream downloads, licences and package
sources: [FreeDOS](https://www.freedos.org/download/) and the
[1.4 repository](https://www.ibiblio.org/pub/micro/pc-stuff/freedos/files/repositories/1.4/).

Boot the raw IMG through a writable floppy-image device, for example a suitably
configured Gotek/FlashFloppy, or write it to a 1.44 MB floppy with your usual
image-writing utility. Preserve any existing disk contents before writing.
The menu appears for five seconds:

1. **Default: INFO + REGS.** Reads adapter information/registers and writes logs
   to the floppy. It does not run VRAM write tests or alter timing settings.
2. **VRAM write tests and mode changes.** Adds AUTO, DEEP, MODES, MODETEST, BLT, BLTEXT and BIOS.
   Use on an idle diagnostic system; VRAM contents are overwritten.
3. DOS prompt without tests. Run commands manually or reboot to select a menu.

Each command produces `NAME.TXT` and `NAME.RC` in the image root. `PASS` in `.RC`
means DOS exit status zero. `DONE.TXT` means only that the batch finished: inspect
every result and the `SUMMARY` records. Logs overwrite previous runs. Copy them
off the image before another test. A write-protected or full disk prevents
reliable logging; check that the logs are fresh and complete.

`DIAG543X REGS` returns status 2 for an unsupported GPU. This is a controlled
refusal, not a successful register snapshot. Send supported `REGS.TXT` to the
[offline decoder](../engineering/registers.html).

`python diagnostics/test_bootdisk.py` runs the actual menu images in 86Box on
Windows. Both menu 1 and menu 2 are exercised with the GD5434 VLB model and the
unchanged rebuilt BIOS. `--verify` checks committed source/log hashes without
running an emulator. Evidence is in `boot-evidence/`; it establishes emulator
operation, not real drive, Gotek, motherboard or board compatibility.
