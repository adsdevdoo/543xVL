# Electrically erasable BIOS and optional two-bank ROM

Revision **005** supports **SST27SF512-70-3C-PGE**, a 5 V, 70 ns, 64 KiB Flash
device in **28-pin, 600 mil PDIP**. This is an obsolete donor/NOS option, not a
claim of current production or stock. The archived [SST September 2005 datasheet](../datasheets/sst/SST27SF256-512-010-2005.pdf)
includes the PGE ordering code and pinout; later revisions can omit that package.
Other 28/29-series Flash devices are **not** implied substitutes.

The chip is electrically erased/programmed **outside the card in a programmer**.
It does not need a UV eraser. The card has no programming-voltage or write-control
circuit; neither the DOS diagnostic nor this packer performs in-system flashing.
Use the exact SST27SF512 programmer algorithm. Programming voltages must never
be applied through the installed card.

## Population

| BIOS choice | U8 / U8A1 | R103 on the back | Bank selector and R104 |
| --- | --- | --- | --- |
| Default DIP EPROM | U8 M27C256B-10F1; socket recommended | **0 ohm**, CRCW08050000Z0EAC; VPP = +5 V | Omit SW1, JP4 and R104 |
| PLCC OTP EPROM | U8A1 M27C256B-10C1 only; omit U8/socket | **0 ohm** in the default BOM; unused DIP VPP remains high | Omit SW1, JP4 and R104 |
| One Flash BIOS, duplicated in both banks | U8 SST27SF512-70-3C-PGE in ICO-628-SGT socket | **10 kohm**, CRCW080510K0FKEAC | Omit SW1, JP4 and R104; upper bank 1 is selected |
| Two Flash banks with a slide switch | Same Flash and socket | **10 kohm** | Fit **SW1 JS102011SAQN** and **R104 1 kohm CRCW08051K00FKEAC**; omit JP4 |
| Two Flash banks with a jumper | Same Flash and socket | **10 kohm** | Fit **JP4 M20-9990245**, **M7566-05** shunt and **R104 1 kohm**; omit SW1 |

**SW1 and JP4 are assembly alternatives on the same PCB.** JP4 is a normal
1 x 2, 2.54 mm header: **shunt fitted = bank 0; open = bank 1**. Do not fit both
selectors. The generator defaults to JP4 when two banks are enabled; select
`--bank-select switch` for SW1. It adds one extra shunt to the purchase quantity
for JP4.

Fit only one ROM: U8 DIP or U8A1 PLCC. Their positions overlap physically.
The canonical CAD value `R103 = 0R/10k` indicates a population choice; it is
not an arbitrary resistor value. The [generator](../assembly/README.md) writes
one concrete value and manufacturer code into the selected BOM.

On a 27C256, pin 1 is VPP and must be at VCC during reading. On SST27SF512,
pin 1 is A15, selecting one of two 32 KiB banks. The card's address bus accesses
A0-A14; the bank selector supplies A15 independently.

| SW1 contacts (common is pin 2) | A15 | Flash bytes visible to the card |
| --- | --- | --- |
| 1-2 closed | Low, through R104 | Bank 0: `0000h–7FFFh` |
| 2-3 closed, or both selectors omitted | High, through R103 | Bank 1: `8000h–FFFFh` |

With the Flash population, the 10k/1k divider gives nominal A15 = 0.45 V in
bank 0 (below the datasheet's 0.8 V low-input limit). R104 also limits current
if the switch is mistakenly fitted with the EPROM's 0-ohm R103; that mistake
still does not provide a working second EPROM bank. Check contact continuity
against the [switch drawing, PDF page 5](../datasheets/ck/JS-series-2022.pdf#page=5)
instead of assuming a slider direction from a rotated photo.

**Switch banks only with power off, then cold-boot.** Do not remove/insert the
ROM or operate the switch/change the jumper while powered. A motherboard may shadow the VGA BIOS;
an in-DOS checksum can describe the shadow copy rather than a freshly selected
physical bank. The two banks are not automatic failover, and selecting a bank
does not itself choose PCI/VLB operation or change the card's hardware straps.

## Preparing and programming the 64 KiB image

The [included image](rebuilt/alpine-1.10b-vlb-dual.bin) contains **the same rebuilt
VLB BIOS in both banks**. Its [manifest](rebuilt/alpine-1.10b-vlb-dual.json) records
bank offsets and hashes. This avoids leaving the default upper bank blank.
The rebuilt VLB BIOS has not been tested on physical revision 005 hardware.

```sh
# Duplicate one valid VLB image into both banks:
python rom/pack_flash.py --bank0 rom/rebuilt/alpine-1.10b-vlb.bin --output rom/prepared/vlb-dual.bin
# Or pack two separately prepared, compatible 32 KiB images:
python rom/pack_flash.py --bank0 path/to/bank0.bin --bank1 path/to/bank1.bin --output rom/prepared/dual.bin
python rom/test_pack_flash.py
```

Each input must be exactly **32768 bytes**, start with `55 AA 40`, and have a
zero 8-bit byte sum. The packer validates these structural checks, concatenates
bank 0 then bank 1, and writes a 65536-byte image plus JSON hashes. These checks
do not prove that the BIOS supports your GPU, memory timings or motherboard.
Do not put an arbitrary PCI donor BIOS in the second bank and assume VLB support.

1. Select the exact **SST27SF512** profile and correct DIP-28 adapter in a
   programmer that explicitly supports erase/program/verify for this device.
2. Electrically erase and blank-check the chip, then program the **entire
   65536-byte image at offset 0**. Do not load only the lower 32 KiB.
3. Read back all 65536 bytes and compare them byte-for-byte with the packed file.
4. With the card unpowered, check R103/R104 and SW1/JP4 population and ROM orientation,
   insert the chip, select the desired bank, and cold-boot.

The original [TASM/LINK build](BUILD.md) and [VLB build comparison](VLB.md) remain
the source of the 32 KiB bank images. Their existing binaries and archived
Cirrus source bytes are unchanged by the 005 hardware work.
