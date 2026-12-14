# Tools 1.7 — checks possible without a physical card

PCB revision remains **007**. Four matching **Samsung KM416C256BJ-6** devices
remain the standard population; replacement is not required. These tools do
not turn the pending physical qualification into PASS.

| Tool | Inputs and result | Limit |
| --- | --- | --- |
| [Cirrus readback decoder](registers.html) | DIAG543X 1.4 `REGS`, documented SR/CR fields, MCLK, interface width, refresh and selected Samsung timing bounds | Nominal reference clock, incomplete timing-path model; no frequency writes or overclock approval |
| [Critical routing](routing.html) | 145 KiCad networks, centreline totals per layer, vias, branch junctions, per-GPU DRAM pin loads and cross-probing | Network totals include branches/DNP; not point-to-point delay, skew, extracted capacitance or SI simulation |
| [LS38/VDD simulations](simulations.html) | 14 real ngspice transients, archived `.cir`, plotted samples, analytical RC/DC cross-checks | Ideal LS38 release model and assumed parasitics/load; not vendor transistor or measured supply models |
| [Gerber connectivity](cam-connectivity.html) | Copper polygons + Excellon PTH, checked against 1,103 IPC-D-356 component endpoints and 425 plated holes | 1 µm contact tolerance; explicit NT1 GND/GNDA net tie collapsed; cannot locate extra bridges within that tied group |
| [Boot disk](bootdisk.html) | Hash-checked FreeDOS image builder, boot menu, per-command logs; menu 1/2 tested in 86Box | User downloads upstream OS; no physical drive/Gotek qualification |
| [Mechanical tolerances](tolerances.html) | Manufacturer intervals, nominal mismatches, explicit missing bounds, interactive worst-case radial-clearance calculation | Unknown pin/hole/position tolerances remain unknown; rigid-pin formula excludes spring boardlocks |
| CI and live publication | Change classification, exact input/output hashes for CAD reuse, emulator evidence hashes, live download checks | New releases and unknown changes force full checks; hardware tests remain separate |

## Register sources and interpretation

Archived [Cirrus Alpine Technical Reference, February 1995](../datasheets/cirrus/Alpine-Technical-1995.pdf),
700 PDF pages, complements the existing 1996 databook. Relevant PDF pages:
200 (CR11 refresh), 249–250 (SR0F), 256–257 (SR16), 265–266 (SR1F),
282–283 (GR18), 460–462 (non-EDO timing), 466 (GD5430/5440 effective bandwidth).
The input thresholds/timings remain those in the archived Samsung specification.

`REGS` accepts the CR27 GD5430/GD5434 families, snapshots only SR0F/16/1E/1F,
CR11/27 and, for the GD5430 family only, GR18. It saves/restores the VGA index
selectors and SR6 unlock state with interrupts masked during the short snapshot;
it never writes timing/mode values. GD5440 cannot be reliably distinguished by
this CR27 family code: select it from the actual package marking. GR18 is not
read on GD5434 because the register is not defined there.

MCLK is `SR1F[5:0] × 14.31818 / 8 MHz`. Codes below 4 are reported as undefined;
this formula does not establish the maximum permissible frequency of a GPU
revision. Refresh uses CR11's three/five cycles per scanline and an explicitly
entered horizontal frequency; missing frequency is not guessed. The numeric
table compares a subset of timing bounds. Samsung tRCD maximum describes the
conditions for its tRAC access specification, not an independent prohibition
on a longer RAS-to-CAS interval. Dynamic load, signal levels and complete
read/write timing must still be measured on the assembled card.

## Reproduction

After updating the assembly map, schematic export and electrical audit:

```sh
python engineering/routing.py
python engineering/cam_connectivity.py --cli /path/to/kicad-cli
python engineering/simulate.py
python mechanical/tolerances.py
python engineering/build_observatory.py
node engineering/test_observatory.cjs
```

Install `release/requirements.txt`, KiCad 9 and Node/Playwright as described in
the release instructions. The simulator uses KiCad's Windows `ngspice.dll`,
Linux `libngspice0`, or the `NGSPICE_LIBRARY` path. The shared API is documented
by [ngspice](https://ngspice.sourceforge.io/shared.html). LS38 capacitance and
VDD impedance/capacitance values are labelled assumptions in every exported
case. `simulations.json` records engine/version, netlist hashes and samples.

The independent CAM audit reads both manufacturing ZIPs, verifies identical
copper/drill geometry and builds connectivity without Gerber net labels.
Arc chord error is 0.00025 mm; copper is expanded by 0.0005 mm on each side
to close sub-micron approximation gaps. IPC positions have 0.003 mm search
tolerance. NPTH are absent on revision 007; the audit fails closed if added.
Keep KiCad DRC and the manufacturer's electrical test: this audit alone does
not verify clearance, plating quality or a populated assembly.
