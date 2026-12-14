# Board test passport

Use one passport per physical MK-543xVL-007 card. Start from the
[blank JSON](passport-template.json) or the
[printable worksheet](../docs/print/test-passport-007.pdf).
Neither contains test results. The [assembly guide](../docs/print/assembly-guide-007.pdf)
describes the sequence and probe locations.

**Samsung KM416C256BJ-6 is the recommended standard memory; replacement is not
required.** It is suitable for the intended interface and footprint and was
used on the original author's working card. Pending memory measurements here
qualify an actual revision 007 assembly. A zero difference between worst-case
datasheet HIGH limits does not mean that Samsung is incompatible or that the
measured margin is zero. See [DRAM options](../engineering/DRAM-OPTIONS.md).

```sh
python testing/passport.py new --id 007-001 --config configuration.json --output testing/boards/007-001/passport.json
python testing/passport.py attach testing/boards/007-001/passport.json BURN.TXT --bank 0 --environment hardware
python testing/passport.py validate testing/boards/007-001/passport.json
```

`--config` is optional; it accepts the assembly generator's exported JSON or
a plain option object. `new` refuses to overwrite an existing passport.
`attach` parses one DIAG543X 1.1–1.3 capture, copies it into an adjacent `evidence/`
directory, records SHA-256 and embeds its structured report. Identical
attachments are not duplicated. `validate` verifies attachment bytes and
parsed content when the files are present beside the passport.

Use `--environment emulator` for emulator runs. An attachment never marks a
manual check PASS, identifies the physically selected bank, or certifies a
card automatically. Enter the actual bank selected with power off. INFO may
read motherboard ROM shadow RAM, so also retain the programmer readback hash.

Fill these groups before review:

- Identity: serial/board ID, date, operator, factory lot, actual chip markings.
- System: motherboard/BIOS/CPU, VLB frequency, wait states, display and cable.
- Configuration: ROM/bank hashes, JP1/JP2/JP3, RAS and JP4 settings.
- Measurements: supply, RESET, EROM, OSC/LCLK waveforms, probe/instruments.
- Functional evidence: cold boot of each fitted bank, AUTO/BURN logs, mode
  checks and manual image-quality observations.

Each check starts `NOT_RUN`. Replace it with `PASS`, `FAIL` or `SKIP` and
record measurements, evidence or an explanation. `REVIEWED` requires board
identity, date, reviewer, review notes and no unexplained NOT_RUN items; it
means reviewed, **not automatically passed**. State the overall conclusion in
`review_notes`, including failures and limitations. Retest when changing
GPU, ROM, memory, motherboard settings or assembly.

The template provides nominal signals and methods, not fabricated measured
limits. Select electrical acceptance limits from the fitted parts' datasheets
and motherboard requirements. A resistance reading alone has no universal
pass threshold. Factory CAM confirmation and actual bracket/chassis fit
remain separate checks.

Working records under `testing/boards/` are ignored by Git. Add only reviewed
records deliberately if you want them published; remove personal information
from photographs or operator fields as appropriate.

## Browser editor

Open [the online editor](https://adsdevdoo.github.io/543xVL/passport.html), or
download [passport.html](https://github.com/adsdevdoo/543xVL/raw/refs/heads/main/testing/passport.html)
and open it locally. The kit includes an editor preset to its configuration.

1. Enter the board/system identity and import the generator's configuration JSON.
2. Enter measurements and explain PASS/FAIL/SKIP decisions. Add one complete
   TXT capture per DOS command, explicitly selecting the physical BIOS bank
   and **hardware** or **emulator** environment (default: emulator).
3. Attach PNG/JPEG/WebP photographs or PDF scope reports to the relevant check.
   Each file may be at most 10 MiB; each DOS log at most 2 MiB. The complete
   exported JSON is limited to 60 MiB. Resize large images before attaching them.
4. Save the JSON before closing. It contains original attachment bytes, hashes,
   parsed reports and measurements. There is no automatic save or server upload.
   Reload it to continue; browser Print can create a human-readable PDF.

The editor validates hashes and DOS report contents before saving. Python
`passport.py validate` also accepts these embedded records. Older CLI passports
with external TXT files are validated together with their evidence directory;
to use the browser editor, add the raw TXT logs there as embedded evidence.
Printed PDF is a readable view, not a replacement for the JSON and raw captures.

WALK/RANDOM/MARCH logs display error distributions by logical VRAM bank and bit.
They do not infer which DRAM package is faulty. REVIEWED means that a person
has completed the review, including any documented failures or skipped checks.

For deliberate publication, use the [compatibility matrix builder](../compatibility/README.md).
It refuses emulator-only results. Rebuild the editor after source changes with
`python testing/build_web.py`; browser regression tests are part of the release runner.
