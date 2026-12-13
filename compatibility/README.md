# Physical compatibility records

Open [the searchable matrix](index.html) offline or on the project site. It is
deliberately empty until a physical card is tested. No donor, motherboard,
clock or BIOS combination is marked working based on an emulator.

Complete and review a [board passport](../testing/README.md), retaining raw
hardware logs and actual ROM hashes. Then build an explicit publication set:

```sh
python compatibility/build_matrix.py --passport testing/boards/005-001/passport.json --output compatibility
```

Repeat `--passport` for other tested configurations; use a distinct board/session
ID. The tool validates raw evidence, rejects unreviewed/emulator-only records,
and requires GPU, DRAM, system, clock/wait states and tested-bank ROM hashes.
`REPORTED_PASS`, `REPORTED_FAILURE` and `REVIEWED_WITH_LIMITATIONS` describe the
reviewed record, not all cards of that model. SKIP or incomplete DOS execution
cannot produce an unrestricted pass. Review the conclusion and individual checks.

Publication omits operator names, photos and raw log contents; it retains board
identity, settings, conclusions and evidence hashes. Check those fields for
personal information before committing. Hashes detect changes, not authorship.
The viewer can import a generated matrix locally without uploading it.
