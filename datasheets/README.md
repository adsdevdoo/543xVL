# Component datasheets

Manufacturer documents for the **revision 007 BOM**, checked 2026-12-14.
The archive contains **49 original PDFs**. The [position index](bom-index.json)
covers **all 135 BOM purchase rows**, including removable jumper shunts.
The BOM specifies full manufacturer codes; Qty describes the GD5434 + DIP-ROM
population, and Qty 0 identifies DNP/optional/alternative rows.
Repeated parts share family documents. A family PDF does not approve every
package or substitute it lists. Mechanical selection and remaining physical
checks are detailed in [MECHANICAL.md](../gerber/MECHANICAL.md).

Printed J0A1/J0B1 edge contacts, NT1, TP1-TP8 and logos are PCB features, not purchase parts.
Old Wurth header examples and old Amphenol socket documents remain as historical
references; they are not the selected revision 004 headers/socket.

## Documents by component

| References | Selected manufacturer code(s) | Local documents |
| --- | --- | --- |
| C1, C3, C7 | EEEHP1C100R | [HB-bipolar](panasonic/HB-bipolar.pdf) |
| C2, C6 | C0805C225K4RACAUTO | [X7R-automotive](kemet/X7R-automotive.pdf); [PCN083022-X7R-automotive](kemet/PCN083022-X7R-automotive.pdf) |
| C4, C90, C91, C92 | EEEFPE330UAR, EEEFPC470UAR | [FP-high-temp-reflow](panasonic/FP-high-temp-reflow.pdf) |
| C5 | C0805C101J1GACAUTO | [C0805C101J1GACAUTO](kemet/C0805C101J1GACAUTO.pdf); [C0G-automotive](kemet/C0G-automotive.pdf) |
| C8, C9, C10, C11, C12, C13, C14, C15 | C0805C221J1GACAUTO, C0805C220J1GACAUTO, C0805C330J1GACAUTO | [C0G-automotive](kemet/C0G-automotive.pdf) |
| C20, C21, C22, C23, C24, C25, C40, C41, C42, C43, C44, C45, C50, C51, C52, C53, C54, C56, C57, C58, C59, C60, C61, C62, C63, C64, C65, C66, C67, C68 | 08055C104KAT2A | [X7R](avx/X7R.pdf) |
| D1 | FDLL457A | [FDLL457A](onsemi/FDLL457A.pdf) |
| D3 | APT2012SGC | [Kingbright LED](kingbright/APT2012SGC.pdf) |
| R102, R103, R104 | CRCW08051K00FKEAC, CRCW08050000Z0EAC, CRCW080510K0FKEAC | [CRCW-C](vishay/CRCW-C.pdf) |
| U8_FLASH | SST27SF512-70-3C-PGE | [SST September 2005](sst/SST27SF256-512-010-2005.pdf) |
| D2 | TMMBAT42FILM | [TMMBAT42-43](st/TMMBAT42-43.pdf) |
| F1 | 0805L020/16YR | [0805L](littelfuse/0805L.pdf) |
| FB1 | MLZ2012N100LTD25 | [MLZ2012](tdk/MLZ2012.pdf) |
| J1 | L77HDE15SD1CH4FVGA | [L77HDE15SD1CH4FVGA](amphenol/L77HDE15SD1CH4FVGA.pdf); [L77HDE15SD1CH4R](amphenol/L77HDE15SD1CH4R.pdf) |
| J2 | TST-113-01-L-D | [TST-drawing](samtec/TST-drawing.pdf); [TST-footprint](samtec/TST-footprint.pdf) |
| JP1, JP2, JP4 | M20-9990245 | [M20-999](harwin/M20-999.pdf); [M7565-M7571](harwin/M7565-M7571.pdf) |
| JP3 | M20-9980345 | [M20-998](harwin/M20-998.pdf); [M7565-M7571](harwin/M7565-M7571.pdf) |
| L1, L2, L3 | AIML-0805-R10KT | [AIML-0805](abracon/AIML-0805.pdf) |
| R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11, R12, R13, R14, R15, R16, R17, R18, R19, R20, R21, R23, R24, R25, R26, R27, R28, R29, R30, R31, R32, R33, R34, R35, R36, R37, R38, R39, R40, R41, R52, R100, R101, RAS0, RAS1 | CRCW08056K80JNEAC, CRCW080522R0FKEAC, CRCW080533R0FKEAC, CRCW080575R0FKEAC, CRCW08051K00FKEAC, CRCW080510K0FKEAC, CRCW0805100RFKEAC, CRCW0805150RFKEAC, CRCW080515R0FKEAC, CRCW08054K70FKEAC, CRCW08050000Z0EAC | [CRCW-C](vishay/CRCW-C.pdf) |
| R50, R51 | CRCW12060000Z0EAHP | [CRCW-HP-e3](vishay/CRCW-HP-e3.pdf) |
| RN1, RN2, RN3, RN4 | CAY16-22R0F4LF, CAY16-3300F4LF | [CAT-CAY16](bourns/CAT-CAY16.pdf) |
| U1 | CL-GD5434-QC-F | [CL-GD543X-4X-v6-1996](cirrus/CL-GD543X-4X-v6-1996.pdf) |
| U2, U3, U4, U5 | KM416C256BJ-6 default; optional V53C16256SHK50 | [Samsung](samsung/KM416C256B.pdf); [Mosel Rev. 0.1, Dec 1998](mosel/V53C16256SH-1998.pdf) |
| U7 | SN74LS245DWR | [SN74LS245](ti/SN74LS245.pdf); [NS-SOP20-drawing](ti/NS-SOP20-drawing.pdf) |
| U8_socket | ICO-628-SGT | [ICO-catalog](samtec/ICO-catalog.pdf); [ICO-drawing-1](samtec/ICO-drawing-1.pdf); [ICO-drawing-2](samtec/ICO-drawing-2.pdf) |
| U8_EPROM, U8A1_EPROM | M27C256B-10F1, M27C256B-10C1 | [M27C256B](st/M27C256B.pdf) |
| U9 | LM334MX/NOPB | [LM134-LM234-LM334](ti/LM134-LM234-LM334.pdf) |
| U10 | SN74LS38DR | [SN74LS38](ti/SN74LS38.pdf) |
| U11 | 93C46AT-I/SN | [93AA46A-93LC46A-93C46A](microchip/93AA46A-93LC46A-93C46A.pdf) |
| U12, U13 | TPD4E1U06DBVR | [TPD4E1U06](ti/TPD4E1U06.pdf) |
| U14 | SN74F260DR | [SN74F260](ti/SN74F260.pdf) |
| X1 | ASL-14.31818MHZ | [ASL](abracon/ASL.pdf) |
| Slot-bracket | 9200-1 | [computer-brackets](keystone/computer-brackets.pdf) |
| Shunts | M7566-05 | [M7565-M7571](harwin/M7565-M7571.pdf) |

## Service-component documents (introduced in 005)

- **SST27SF512:** the manufacturer September 2005 PDF includes 28-pin PGE;
  this obsolete/NOS option is not a current-stock claim. It is programmed outside
  the card. See [Flash instructions](../rom/FLASH.md) for exact population rules.
- **JP4:** M20-9990245 and M7566-05 are the existing Harwin header/shunt types;
  no new manufacturer PDF is needed. JP4 is the only bank selector in 007.
- **Historical JS102011SAQN (removed in 007):** the C&K 8 Apr 2022 manufacturer PDF is preserved from a
  distributor mirror. Its filename names another JS device, but PDF page 5
  explicitly covers the former right-angle SMD switch, 2.5 mm signal pitch
  and two 0.9 mm locating holes. The through-hole CQN version is not a substitute.
- **APT2012SGC:** manufacturer green-LED datasheet; the default 1k resistor
  gives about 3 mA at 5 V. R102/R103/R104 use the existing Vishay family document.
  R103 is 0 ohm for EPROM or 10k for Flash; the default index reflects EPROM.

## Selection details and historical documents

- **J1:** both the [FVGA drawing](amphenol/L77HDE15SD1CH4FVGA.pdf) and
  [R drawing](amphenol/L77HDE15SD1CH4R.pdf) are now local. FVGA has a shorter pin 9
  and a blue insulator; the R body is deeper. Revision 004 uses 1.10 mm signal
  holes, matching the recommended layout. Do not select a VGA connector only by
  its contact count: row offsets, mounting posts and bracket depth must match.
- **J2 / JP1-JP3:** Samtec TST-113-01-L-D and Harwin M20-9990245/M20-9980345 are
  selected parts. The old Wurth PDFs are examples, not purchasing alternatives.
  TST suffix `-26` means **pin 26 removed** and must not be added.
- **U8 socket:** select Samtec ICO-628-SGT, standard solder tails, **without -L**.
  The older DILB28P-223TLF is no longer the BOM selection. The current
  [DILB revision F drawing](amphenol/DILB-drawing-rev-F.pdf) corrects the 28-pin
  span to 33.02 mm; revision C's table was wrong. It recommends 1.0 mm PCB holes,
  whereas U8 retains 0.8 mm holes. Its [PCN 25150](amphenol/DILB-PCN25150.pdf)
  gives last-time buy 2026-06-26, EOL 2026-12-26 and last shipment 2027-06-26.
- **U8/U8A1:** M27C256B-10F1 is 100 ns windowed FDIP-28; M27C256B-10C1 is
  100 ns PLCC-32 **OTP**, not UV-erasable. Fit only one ROM. Device programming
  voltages and algorithms come from the ST datasheet and the programmer profile.
- **U1/U2-U5:** CL-GD5434-QC-F and KM416C256BJ-6 are donor/NOS targets, not a claim
  of current stock. Check the full QC-package donor marking rather than guessing a silicon-revision
  suffix; the archived Cirrus volume is not a complete ordering catalog. Samsung documents 5 V FPM timing and the SOJ package. These selections have not
  been qualified by running an assembled revision 007 card.
- **C2/C6:** selected **C0805C225K4RACAUTO**, standard automotive grade,
  2.2 uF, 16 V, X7R, 10%, 0805. It replaces the legacy custom `3123` purchase
  suffix while retaining the required electrical values and package.
  The [X7R automotive PDF](kemet/X7R-automotive.pdf) documents the standard
  ordering scheme; [PCN 083022](kemet/PCN083022-X7R-automotive.pdf) explicitly
  covers 0805 / 2.2 uF / voltage code 4 and the AUTO/3123 C-specs. The old
  3123-specific one-page PDF URL returned 404; it is not part of this archive.
  The replacement is a datasheet-based selection, not an assembled-card test.
- **C1/C3/C7:** EEEHP1C100R is bipolar despite the old polarized CAD symbol.
  C4/C90-C92 are polarized. **U11:** 93C46AT-I/SN is the standard pinout;
  93C46AXT-I/SN is not compatible. **X1:** ASL is 5 V; legacy ASV footprint naming
  does not make a 3.3 V ASV oscillator suitable.
- [CL-GD5446 manual](cirrus/CL-GD5446-1996.pdf) is supplementary comparison
  material, not approval of GD5446 as a substitute.

## Provenance and integrity

[manifest.json](manifest.json) records source/download URLs, retrieval date,
byte count, page count and SHA-256. [SHA256SUMS](SHA256SUMS) checks the original
bytes. Manufacturer documents may be hosted by a distributor or preservation
archive. New documents were parsed and rendered; no publisher content was edited.

Publisher copyrights and notices remain in force. These third-party documents
are not relicensed under the PCB project's CC BY-NC-SA license.

## Standard Samsung and experimental Mosel memory

**Four Samsung KM416C256BJ-6 chips remain the recommended standard population.
They are suitable for the intended interface and footprint; replacement is not
required.** The original author's working card supports this choice. Physical
tests of revision 007 remain pending. The zero difference between worst-case
HIGH limits does not establish incompatibility or zero measured margin; see
the [interpretation of the DC calculation](../engineering/DRAM-OPTIONS.md#bounded-dc-calculation).

The V53C16256SHK50 selection uses the archived **PRELIMINARY** December 1998
V53C16256SH PDF. Its 5 V DC table gives VIH=2.0 V, but supply entries conflict;
the AC table gives **55 ns tRAC** despite the 50 ns headline. The audit uses
4.75–5.25 V and the detailed 55 ns limit, subject to exact-part confirmation.
Do not generalise this selection to older HK50 documents or 3.3 V/EDO devices.
See [DRAM options and all exceptions](../engineering/DRAM-OPTIONS.md).
The BOM position index lists both PDFs; the population generator selects the
active one. Source URL, retrieval date, length, page count and hash are recorded
in the manifest. Existing 47 PDF entries and bytes remain unchanged.

## Revision 007 document audit

No new manufacturer specification was found for V53C16256SHK50. The exact-part
archive contains the same preliminary Rev. 0.1 as the saved PDF. See the
[search record, supply/timing conflicts and calculations](../engineering/DRAM-OPTIONS.md#search-for-the-final-specification-2026-12-14).
The removed SW1 PDF is retained for historical builds; it is no longer indexed
as an active BOM item. All 48 archived PDF bytes and checksums are preserved.


Tools 1.7 adds [Cirrus Alpine Technical Reference, 1995](cirrus/Alpine-Technical-1995.pdf),
700 pages, to the U1 document index. Register/timing references are listed in
[the engineering notes](../engineering/TOOLS-1.7.md). The previous 48 PDFs are preserved.
