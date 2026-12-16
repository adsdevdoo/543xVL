# Interactive assembly map and population generator

For **MK-543xVL-007**. The map uses the actual KiCad footprint/pad geometry and
the [007 purchase BOM](../gerber/543xVL-007.csv). It runs locally without a server,
account or network connection. Datasheet links open the archived PDFs on GitHub.

**[Download assembly.html](https://github.com/adsdevdoo/543xVL/raw/refs/heads/main/assembly/assembly.html)**
and open the saved file in a modern browser. GitHub's normal file preview shows
HTML source; it does not run the application. The HTML is self-contained: keep
this one file, or obtain it with the repository ZIP.

![Interactive assembly map](preview.png)

## DRAM selection

**Use four matching Samsung KM416C256BJ-6 chips for the standard build. They
fit the intended interface and footprint; replacement is not required.** The
original author's working card supports this choice; physical tests of our
revision 007 remain pending. The worst-case voltage-margin calculation is not
evidence that Samsung is incompatible.

The `dram` option is `samsung` (recommended default) or `mosel`
(V53C16256SHK50, experimental preliminary candidate). It changes all four U2–U5
together. Use `--dram samsung` or omit the option in `generate.py` or
`release/bundle.py`. Select `--dram mosel` only for an intentional experimental
build after reviewing its document conflicts. Old configurations without this
field keep Samsung.
Quantities, pads and stencil geometry are unchanged.

Read the [DRAM comparison and PDF conflicts](../engineering/DRAM-OPTIONS.md)
before purchasing. Mosel uses 55 ns tRAC from its detailed AC table, not the
50 ns headline. Native CAD and silk show the default Samsung type; the selected
CSV and component details specify the fitted MPN. Mixed memory is not offered.

## Using the map

1. Choose the GPU, DRAM quad, ROM, U7 package and optional parts. For GD5430/GD5440, enter
   the **actual full QC-package donor marking**; the generator does not invent
   a silicon-revision suffix or certify donor compatibility.
2. Select front/back, zoom with the mouse wheel, drag to pan, or choose a part
   in the table and use **К детали** to centre it. The back view is mirrored as
   seen from the solder side. Yellow IC dots identify pad 1.
3. Search by reference, value, package or order code. **DNP** shows omitted
   alternatives. Selecting a part displays its assembly note and datasheets.
   TP1-TP8 are copper probe pads: they have no purchasing row.
4. Mark **Куплено** / **Установлено** (bought / fitted). The progress bar counts
   active **BOM positions**, including socket, bracket and shunt accessories;
   it is not a count of solder joints. Five general-strap shunts (six with JP4) form one purchase position.
5. Export the grouped purchase CSV, complete fit/DNP CSV or configuration JSON.
   **Заказать плат** multiplies purchasing quantities. **Экземпляр** identifies
   one physical board whose mounting progress is being tracked.

Marks are stored separately for each population, board instance and source-data
version in browser local storage. Changing the order quantity alone does not
reset mounting progress. **Сохранить отметки** exports a backup JSON;
**Загрузить отметки** restores its configuration, instance name and checkboxes.
Use backups when moving the file, changing browsers or using private browsing.
If storage is blocked, the map still works and reports that automatic saving
is unavailable. A backup from another revision/source-data version is rejected.

The map describes component locations and purchasing choices, not a soldering
sequence or a hardware test. J2 and U11 remain optional. Install jumper shunts
according to the [main assembly notes](../readme.md#assembly-notes), not simply
all purchased spares. The JP4 shunt is separate from the five general-strap spares.

## Pin and net tracing

Click a pad on the board or a pin button in the selected component's details.
The map highlights every pad on its actual KiCad net. Search the exact net
name (for example `GND`, `VCC` or `/ROM_BANK`) using **Показать цепь**. The
endpoint list includes reference, pin, side and DNP state; click an endpoint
to centre that component. Flip the board to inspect connections on the other
side. **Сбросить** clears the selection; **Выбирать выводы** disables pad
picking when you prefer component selection.

The overlay includes the actual routed copper: 3,544 tracks, 343 vias and four
filled-zone polygons with their holes. Choose front/back/both copper, enable
all nets or highlight the selected net, and toggle filled zones. Pads and
unpopulated alternatives remain visible according to the DNP control. This
geometry describes the CAD design; it does not establish continuity on a soldered board.
Pads without an electrical net are not selectable as a net. Power and clock
probing guidance remains in [SERVICE.md](../kicad/SERVICE.md).

## Complete configuration kit

Export **Конфигурация JSON**, then build a ZIP with the
[kit generator](../release/README.md):

```sh
python release/bundle.py --config configuration.json --output release/generated/my-kit.zip
```

The kit contains purchasing and population CSVs, the same universal PCB Gerber for either U7 package,
programming image, population-specific stencil, printable guide, browser test
passport, mechanical study, diagnostic, offline map and archived datasheets. Its map starts with the packaged configuration.
Changing controls afterward does not rewrite the ZIP; generate a new kit.

## Command-line generator

Python 3.10+, standard library only; run from the repository root:

```sh
python assembly/generate.py --output assembly/generated/default
python assembly/generate.py --rom flash --dual-bios --u7 ns --boards 2 --output assembly/generated/dual
python assembly/generate.py --rom flash --dual-bios --bank-select jumper --output assembly/generated/jumper
python assembly/generate.py --rom plcc --no-led --output assembly/generated/plcc
```

Options: `--gpu 5434|5430|5440`, `--gpu-mpn FULL-MARKING`, `--rom dip|plcc|flash`,
`--u7 dw|ns`, `--bank-select jumper`, `--boards 1..1000`, `--socket/--no-socket`, `--dual-bios`,
`--feature` (J2), `--eeprom` (U11), and `--led/--no-led`. Boolean flags also accept
their `--no-...` form. Defaults: GD5434, DIP EPROM/socket, wide U7, LED fitted,
J2/U11/JP4/R104 omitted, one board.

Each output directory receives:

| File | Contents |
| --- | --- |
| `purchase.csv` | Active parts grouped by manufacturer code and package; per-board and total quantities |
| `population.csv` | All 135 purchase positions, including DNP/alternatives and PCB-reference mapping |
| `configuration.json` | Normalized options, full rows, universal PCB Gerber filename and source BOM hash |

CSV uses UTF-8 with a BOM for spreadsheet compatibility. Existing output files
are overwritten when the generator is rerun in the same directory.

Rules select RAS1 for GD5434 and RAS0 for GD5430/GD5440, exactly one ROM,
matching U7 purchase code/stencil, and the appropriate R103 value. Flash forces
a socket for off-board programming; two banks require Flash and R104. `--bank-select jumper` (default) fits JP4
and buys one extra shunt. JP4 is the only bank selector on revision 007;
legacy `bank_select: "switch"` configurations are rejected.

## Rebuilding and checking

`variants.json` is the common rule source for `generate.py` and `engine.js`.
Regenerate the self-contained HTML whenever PCB geometry, BOM, rules, scripts,
template or datasheet mappings change:

```powershell
& 'C:/Program Files/KiCad/9.0/bin/python.exe' assembly/build_map.py
python assembly/test_variants.py
```

The rule tests require Node.js and compare Python and JavaScript for all **1152**
combinations of GPU/DRAM/ROM/U7, selector type and five Boolean options: **576 valid, 576 rejected**.
Browser checks cover offline loading, selection, CSV export, saved progress,
configuration constraints and mobile layout; see `test_browser.cjs` for setup.
`board-data.json` records source hashes, component coordinates and BOM mappings.
Native SVG fabrication outlines/pads and silkscreen form the drawing; duplicate
fabrication text is hidden only in a temporary display copy.

## Placement exports

[Placement viewer](../engineering/placement.html) imports this generator's
configuration JSON and exports SMD CPL, all fitted assembly coordinates and
JSON. The full Python/browser kits include these files automatically. DNP are
excluded; a socketed ROM is a manual insert rather than a duplicate placement.
Angles are native KiCad POS and need review in the factory assembly preview.
See [coordinate conventions](../engineering/TOOLS-1.8.md#5-population-specific-placementcpl).
