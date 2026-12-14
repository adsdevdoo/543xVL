MK-543xVL-006 / tools 1.5.0 adds an optional Mosel DRAM population.

- Select four matched **V53C16256SHK50** for U2–U5 in the map, CLI or full-kit
  generator. Samsung KM416C256BJ-6 remains the default, including old configurations.
- Archived the 19-page preliminary Mosel Rev. 0.1 December 1998 PDF with provenance
  and SHA-256: **48 PDFs** total. Conflicting supply/speed entries remain explicit.
  Use the detailed 4.75–5.25 V DC range and **55 ns tRAC**, pending confirmation.
- Updated BOM notes, position index, matched-quad purchase grouping, passport,
  printable guide and README. Native CAD/silk remain labelled for default Samsung.
- **22 calculations** cover both memory choices. All 40 pin functions match;
  85 signals per GPU are traced. Mosel forward margins are conditionally
  **0.399 V HIGH / 0.299 V LOW**; reverse worst DC load **0.831 mA** is below
  the 2 mA VOH test load. No physical timing or lot qualification is claimed.
- Python/JavaScript parity covers **2304 combinations: 1152 valid / 1152 rejected**.
  Browser tests check Mosel selection, datasheet links, CSV and full ZIP parity.
  Both memory options share the existing **192 stencil geometries**.
- A fourth ready-made ZIP contains Mosel + Flash + JP4 + U7 DW.
  All kits keep both memory PDFs available offline.

PCB revision remains **006**: layout, ROM and six native renders are unchanged.
DRC/ERC/CAM, original-tool ROM rebuilds, DOS/emulator and release checks are
repeated by CI. Previous versioned releases remain available.

Electrical qualification remains **REVIEW_REQUIRED**. The Mosel assessment is
conditional on a preliminary, internally inconsistent manufacturer PDF; exact
parts, supply, signal levels, timing, MID and mechanical checks still require
confirmation on real hardware. Read engineering/DRAM-OPTIONS.md before buying.
This is a prerelease prototype, not a production-qualified board.
