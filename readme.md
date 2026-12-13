

![543xVL revision 001 — KiCad 9 raytraced render](kicad/renders/543xVL-perspective.png)

[KiCad 9 project and verification](kicad/README.md) ·
[Top view](kicad/renders/543xVL-top.png) ·
[Bottom view](kicad/renders/543xVL-bottom.png)


# Project  Cirrus Logic Alpine video card

History: i feel like doing make a underdog-videocard.

![543xVL component side](photo/543xVL_1.jpg)
![543xVL solder side](photo/543xVL_2.jpg)
![grafik](https://github.com/user-attachments/assets/5fa25b01-7b75-47cd-9980-3ad1fd9e3056)


# PCB Revision History  
- 543xVL-000 initial draft
- 543xVL-001 few minor bug fixing (wrong config strap and modified RAS0/1 selector)

# Features
- Cirrus Logic Alpine (CL-GD5430/5434/5440) video chipset 
- one of very modern video card for VESA local bus platform
- 2 MB DRAM
- 135 MHz integrated RAMDAC (5434)
- rock solid  50 MHz bus-clock with zero wait-state (confirmed since 05.12.2025 on Asus VL/I-486SVGO4x )
- Win 3.1, Win9x, Win NT 3.51 & 4 driver available
- cheap GD5430 PCI card as compoment donor.
- cheap 2 layer platine layout 
- very good VLB bus compatibly (Video card works fine on Alaris Leopard (486SLC2 Motherboard))


  
# Issues 
- GD5430 is not fast, much slower than S3 Trio family.   
- GD5434 isn't easy & cheap find
- some Chip has noisy VGA output (stripe on TFT display)


# Assembly notes

- Use CL-GD5430, CL-GD5434 or CL-GD5440; see the chipset compatibility notes below before choosing a donor.
- R1-R5, R100 and R101 are configuration straps. Fit R1-R4, R100 and R101; leave R5 unpopulated.
- Fit only one RAS selector: RAS0 for GD5430/GD5440, or RAS1 for GD5434. Both are listed in the BOM to cover the chipset variants.
- U11 is an optional 93C46A **Microwire (3-wire)** EEPROM, separate from the video BIOS EPROM.
- Fit one BIOS EPROM: U8 (27C256, DIP-28, 15.24 mm row spacing) or U8A1 (27C256, PLCC-32). The footprints overlap and are alternatives. U8A1 is a direct-solder PLCC footprint; the project does not specify a compatible socket. The unsupported PLCC socket purchase row has been removed from the BOM.
- X1 requires a **5 V**, 14.31818 MHz, 7.0 x 5.08 mm SMD oscillator. Pin 1 is enable, pin 2 GND, pin 3 output and pin 4 VCC. The footprint name contains `ASV`, but the 3.3 V Abracon ASV series is not suitable for this board's 5 V supply. The BOM specifies the 5 V ASL series with the matching pinout; confirm the frequency/order configuration and availability with the supplier.

## Chipset compatibility

| Chip | Status for this PCB |
| --- | --- |
| CL-GD5430 / CL-GD5434 / CL-GD5440 | The three chipsets specified by this project. Select the RAS strap for the installed chip as described above. |
| CL-GD5436 | Not a supported substitute. The January 1996 data book explicitly excludes it from VL-Bus support. Earlier preliminary documents list VLB more broadly, so they are not sufficient evidence of compatibility. |
| CL-GD5446 | Experimental candidate only, not a qualified substitute. Its manual describes VLB operation but explicitly states that the device is marketed as PCI-compatible only and VLB functionality is not guaranteed. Pin functions, straps, memory configuration and BIOS would need checking, followed by hardware testing. |

References: Cirrus Logic [CL-GD543X/'4X Preliminary Data Book v6.0, January 1996, Features](https://www.dosdays.co.uk/media/cirrus_logic/CL-GD543X_Preliminary_Data_Book_V6.0_Jan1996.pdf#page=1)
and [CL-GD5446 Technical Reference, November 1996, section 4.1, page 4-5](https://vgamuseum.info/images/doc/cirrus/cl-gd5446technical.pdf#page=80).
No additional chipset has been validated on this board as part of this review.

# Bill of materials and design files

- [Bill of materials (CSV)](gerber/543xVL-001.csv)
- [KiCad 9 project, local libraries, 3D renders and validation](kicad/README.md)
- [Gerber files, KiCad sources and schematic PDFs (ZIP)](gerber/543xVL-001.zip)

The BOM was reconciled on 2026-12-13 against **both** `GD5434.sch` and
`GD5434.kicad_pcb` inside the revision 001 archive. The archive contains older
documentation too; use these CAD files for the values and footprints below.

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
| U7 | 74LS245, SOIC-20 wide | SN74LS245DWR |
| X1 | 14.318 MHz label, 7.0 x 5.1 mm SMD footprint | ASL-14.31818MHZ (5 V; full frequency retained from the original BOM) |

The capacitor replacements preserve the 5 mm can diameter and 5.8 mm height;
observe polarity when assembling them. C1, C3 and C7 retain the original 10 uF
EEEHP1C100R parts. U7 now specifies the LS device shown in the CAD files instead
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
row has seven comma-separated fields. There are 128 purchase rows, including
alternative/optional parts and the bracket, not 128 parts to fit simultaneously.
Apply the assembly notes above when selecting quantities. Unprefixed order codes
in the last column are manufacturer part numbers; existing Mouser codes retain
their supplier prefix.

Component selection is based on the CAD files and manufacturer data; the changed
selections have not been bench-tested on an assembled card. References used:

- [Vishay CRCW-C resistor values, size codes and ordering information](https://www.vishay.com/docs/28773/crcwce3.pdf)
- [Panasonic EEEFPE330UAR: 33 uF, 25 V, 5 x 5.8 mm](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEEFPE330UAR)
- [Panasonic EEEFPC470UAR: 47 uF, 16 V, 5 x 5.8 mm](https://industrial.panasonic.com/ww/products/pt/aluminum-cap-smd/models/EEEFPC470UAR)
- [onsemi FDLL457A, MiniMELF / SOD-80](https://www.onsemi.com/download/data-sheet/pdf/fdll457a-d.pdf)
- [Texas Instruments SN74LS245DWR, SOIC-20](https://www.ti.com/product/SN74LS245/part-details/SN74LS245DWR)
- [Abracon ASL oscillator: supply, package, pinout and ordering](https://abracon.com/Oscillators/ASL.pdf)
- [TDK MLZ2012N100LTD25 inductor specifications](https://product.tdk.com/en/search/inductor/inductor/smd/info?part_no=MLZ2012N100LTD25)
- [Littelfuse 0805L hold/trip current definitions](https://www.littelfuse.com/assetdocs/littelfuse_ptc_0805l_datasheet.pdf?assetguid=3b1fa5dc-24aa-4363-b543-edb057c2fffa)
- [Microchip 93C46A, Microwire EEPROM](https://www.microchip.com/en-us/product/93C46A)

# Drivers and ROM

- [Cirrus Logic BIOS dumps from PCI donor cards (ZIP)](rom/rom.zip)

## ROM source code

The [Cirrus/Quadtel Alpine BIOS 1.10B sources](rom/src/alpine-1.10b/) are now
included in this repository, with the original bytes and copyright notices
preserved. They come from the
[archive hosted by DOS Days](https://www.dosdays.co.uk/media/cirrus_logic/CL543X110B_Firmware.ZIP).
Its `ALPBIOS.DOC` release notes date version 1.10B to 1994-06-28.

See [the build instructions and comparison results](rom/BUILD.md). On Windows
with Python installed, run `py -3 rom/build_rom.py` from the repository root.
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
