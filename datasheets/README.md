# Component datasheets

Local manufacturer documents for the revision 002/003 BOM, collected 2026-12-13.
Repeated components share one family document. This archive includes **31 PDFs**;
the [complete position index](bom-index.json) accounts for **all 128 BOM rows**.
Family coverage is not a claim that every package or suffix in a PDF fits this PCB.

The BOM leaves J2 and JP1-JP3 without manufacturer part numbers. Their PDFs are
clearly identified **examples**, not newly approved purchase parts. U8/U8A1 and
the DRAM selection are also generic; match the actual donor/manufacturer suffix.
Printed edge fingers J0A1/J0B1, net tie NT1 and graphic logos are PCB features,
not separately purchased components, and have no manufacturer datasheet.

## Documents by component

| References | Component / local PDF | Scope |
| --- | --- | --- |
| U1 | Cirrus Alpine GPU: [CL-GD543X-4X-v6-1996](cirrus/CL-GD543X-4X-v6-1996.pdf) | Covers the specified GD5430/GD5434/GD5440 family. The separate GD5446 manual is reference material, not an approved substitute. |
| U2, U3, U4, U5 | 256K x 16 FPM DRAM: [KM416C256B](samsung/KM416C256B.pdf) | Samsung B/BL/BLL family reference; choose the 40-pin SOJ package. The BOM does not fix a speed/temperature suffix. |
| U7 | 74LS245 bus transceiver: [SN74LS245](ti/SN74LS245.pdf); [NS-SOP20-drawing](ti/NS-SOP20-drawing.pdf) | Both DW and NS packages are supported by PCB 002/003; use the matching paste export. |
| U8_EPROM, U8A1_EPROM | 27C256 EPROM alternatives: [M27C256B](st/M27C256B.pdf) | ST M27C256B is a documented example for the generic 27C256 selection; DIP-28 or PLCC-32, fit one. Follow the exact installed device programming specification. |
| U8_socket | DIP-28 socket: [DILB-sockets](amphenol/DILB-sockets.pdf) | Archived FCI drawing 10052485, revision C. Its 28-pin B-dimension table entry is inconsistent with 13 x 2.54 mm = 33.02 mm; use the pin grid and obtain the current drawing for procurement. |
| U9 | Adjustable current source: [LM134-LM234-LM334](ti/LM134-LM234-LM334.pdf) | Specified device or manufacturer family. |
| U10 | Open-collector NAND gates: [SN74LS38](ti/SN74LS38.pdf) | Specified device or manufacturer family. |
| U11 | Optional Microwire EEPROM: [93AA46A-93LC46A-93C46A](microchip/93AA46A-93LC46A-93C46A.pdf) | Standard SOIC pinout: 93C46AT-I/SN. Do not use 93C46AXT-I/SN (rotated pinout), or substitute a B/C organization without checking the interface. |
| U12, U13 | ESD protection arrays: [TPD4E1U06](ti/TPD4E1U06.pdf) | DBV = SOT-23-6; do not select a different package from the family data sheet. |
| U14 | Dual 5-input NOR: [SN74F260](ti/SN74F260.pdf) | Specified device or manufacturer family. |
| X1 | 5 V oscillator: [ASL](abracon/ASL.pdf) | ASL, 14.31818 MHz, 7.0 x 5.08 mm, 5 V. The ASV name in the legacy footprint is not the required voltage series. |
| C1, C3, C7 | 10 uF / 16 V bipolar capacitors: [HB-bipolar](panasonic/HB-bipolar.pdf) | EEEHP1C100R appears in the HB bipolar table; these particular parts are non-polar, although the CAD symbol includes polarity. |
| C4, C90, C91, C92 | 33 uF / 25 V and 47 uF / 16 V polarized capacitors: [FP-high-temp-reflow](panasonic/FP-high-temp-reflow.pdf) | EEEFPE330UAR and EEEFPC470UAR, 5 x 5.8 mm. Observe polarity. |
| C2, C6 | 2.2 uF X7R MLCC: [X7R-automotive](kemet/X7R-automotive.pdf) | Family data sheet; legacy Mouser 80-C0805C225K4R3123 refers to C0805C225K4RAC3123. The 3123 customer/packaging specification is not separately qualified here. |
| C5, C8, C9, C10, C11, C12, C13, C14, C15 | 100 / 220 / 22 / 33 pF C0G MLCC: [C0G-automotive](kemet/C0G-automotive.pdf) | 0805, 100 V, 5%; the BOM retains shortened Mouser ordering codes. |
| C20, C21, C22, C23, C24, C25, C40, C41, C42, C43, C44, C45, C50, C51, C52, C53, C54, C56, C57, C58, C59, C60, C61, C62, C63, C64, C65, C66, C67, C68 | 100 nF X7R bypass MLCC: [X7R](avx/X7R.pdf) | 0805, 50 V, 10%; 581-08055C104K is the retained short supplier code, not a complete packaging suffix. |
| D1 | Switching diode: [FDLL457A](onsemi/FDLL457A.pdf) | Specified device or manufacturer family. |
| D2 | Schottky diode: [TMMBAT42-43](st/TMMBAT42-43.pdf) | Use TMMBAT42FILM / MiniMELF, not a through-hole BAT42. |
| F1 | Resettable fuse: [0805L](littelfuse/0805L.pdf) | 0805L020/16YR: 0.20 A hold, 0.50 A trip at the specified reference temperature; 16 V maximum. |
| FB1 | 10 uH supply inductor: [MLZ2012](tdk/MLZ2012.pdf) | MLZ2012N100LTD25 is an inductor. The generic Ferrite_Bead schematic label does not specify an alternative bead impedance. |
| L1, L2, L3 | 100 nH inductors: [AIML-0805](abracon/AIML-0805.pdf) | Specified device or manufacturer family. |
| R1, R2, R3, R4, R5, R6, R7, R8, R9, R10, R11, R12, R13, R14, R15, R16, R17, R18, R19, R20, R21, R23, R24, R25, R26, R27, R28, R29, R30, R31, R32, R33, R34, R35, R36, R37, R38, R39, R40, R41, R52, R100, R101, RAS0, RAS1 | 0805 resistors and zero-ohm link: [CRCW-C](vishay/CRCW-C.pdf) | Exact values and retained supplier codes are in the BOM and bom-index.json. |
| R50, R51 | 1206 / 1 ohm high-power resistors: [CRCW-HP-e3](vishay/CRCW-HP-e3.pdf) | Mouser 71-CRCW12061R00FKEAH corresponds to manufacturer CRCW12061R00FKEAHP; use the HP data sheet, not the commodity C-series sheet. |
| RN1, RN2, RN3, RN4 | Four-element resistor arrays: [CAT-CAY16](bourns/CAT-CAY16.pdf) | CAY16 has convex terminals; the inherited footprint name says Concave. Both use the documented 3.2 x 1.6 mm, 0.8 mm-pitch four-element layout; the retained BOM parts are CAY16, not CAT16. |
| J1 | VGA connector: [L77HDE15SD1CH4R](amphenol/L77HDE15SD1CH4R.pdf) | Local drawing covers the R option. The separate FVGA alternative drawing could not be downloaded (HTTP 403); its official link is retained below. Verify connector/bracket mating dimensions before purchase. |
| J2 | Optional 26-pin feature header: [61202621621-box-header-example](wurth/61202621621-box-header-example.pdf) | Illustrative 2 x 13 / 2.54 mm header only. No manufacturer part is selected in the BOM. The example recommends 1.1 mm holes; the existing PCB uses 1.016 mm holes, so this is not a qualified purchasing substitute. |
| JP1, JP2 | Two-pin jumper headers: [61300211121-header-example](wurth/61300211121-header-example.pdf) | Illustrative 1 x 2 / 2.54 mm header only; no exact BOM part. Check lead/hole tolerances and height; example recommends 1.1 mm holes, PCB uses 1.0 mm. |
| JP3 | Six-pin jumper header: [61300621121-header-example](wurth/61300621121-header-example.pdf) | Illustrative 2 x 3 / 2.54 mm header only; no exact BOM part. Check lead/hole tolerances and height; example recommends 1.1 mm holes, PCB uses 1.0 mm. |
| Slot-bracket | ISA/EISA slot bracket: [computer-brackets](keystone/computer-brackets.pdf) | Keystone 9200-1 (9-contact D-sub-size cutout; the VGA connector uses the same shell size). Confirm the connector position and chassis fit mechanically. |

## Supplementary and online documents

- [Cirrus CL-GD5446 technical reference](cirrus/CL-GD5446-1996.pdf) is archived
  for the chipset comparison. GD5446 is **not** a qualified replacement here.
- [Amphenol L77HDE15SD1CH4FVGA official drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/l77hde15sd1ch4fvga.pdf):
  online-only exception; the host returned HTTP 403 when downloading the PDF.
  The R-option drawing for J1 is stored locally above.
- [Current Amphenol DILB drawing](https://cdn.amphenol-cs.com/media/wysiwyg/files/drawing/10052485.pdf):
  current-host download was also unavailable. The local file is the older FCI
  revision C distributed by Farnell; its 28-pin table inconsistency is noted above.

## Provenance and integrity

[manifest.json](manifest.json) records the URL used, final download URL, retrieval
date, byte length, page count and SHA-256 for every PDF. Historical manufacturer
documents are sometimes hosted by distributors or preservation archives. The files
are kept byte-for-byte as downloaded; they have not been re-typeset or edited.
[SHA256SUMS](SHA256SUMS) provides a compact checksum list. Each saved file was
checked for a PDF header, successful parsing, page count and a rendered first page.

The original publishers retain their copyrights and notices. These third-party
documents are not relicensed under the PCB project's CC BY-NC-SA license.
