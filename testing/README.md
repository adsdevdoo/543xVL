# Board test passport

Use one passport per physical MK-543xVL-005 card. Start from the
[blank JSON](passport-template.json) or the
[three-page printable worksheet](../docs/print/test-passport-005.pdf).
Neither contains test results. The [assembly guide](../docs/print/assembly-guide-005.pdf)
describes the sequence and probe locations.

```sh
python testing/passport.py new --id 005-001 --config configuration.json --output testing/boards/005-001/passport.json
python testing/passport.py attach testing/boards/005-001/passport.json BURN.TXT --bank 0 --environment hardware
python testing/passport.py validate testing/boards/005-001/passport.json
```

`--config` is optional; it accepts the assembly generator's exported JSON or
a plain option object. `new` refuses to overwrite an existing passport.
`attach` parses one DIAG543X 1.1 capture, copies it into an adjacent `evidence/`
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
- Configuration: ROM/bank hashes, JP1/JP2/JP3, RAS and JP4/SW1 settings.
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
