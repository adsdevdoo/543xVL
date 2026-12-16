# Public project tools

The [GitHub Pages site](https://adsdevdoo.github.io/543xVL/) brings together the
assembly map, browser passport, nominal mechanical viewer, compatibility matrix,
printable guide and versioned kit downloads. Version 1.3 adds seven cards for
the Cirrus bench, electrical audit, linked schematic, full kit generator, ROM
inspector, troubleshooting wizard and revision comparison. The tools also work from saved files.
The passport does not upload records; publication of test results is explicit.

The home page, map, kit generator and electrical audit recommend the standard
**Samsung KM416C256BJ-6** population: suitable for the intended interface and
footprint, with **no mandatory replacement**. Mosel remains experimental. The
original author's operating reports and the pending physical tests of revision
007 are distinguished from the worst-case datasheet margin calculation.

Build from the checked assets in the repository root:

```sh
python web/build_site.py
node web/test_site.cjs release/generated/site
```

Open `release/generated/site/index.html` locally. The builder copies only an
explicit public-file list and never copies `testing/boards/`. Tests check local
links, offline tool loading and desktop/mobile layout. The complete
[release runner](../release/README.md) rebuilds and checks its prerequisites first.

On GitHub, Settings → Pages → Build and deployment → Source must be **GitHub
Actions**. The workflow deploys the checked site only after both original-DOS
and CAD/kit jobs pass on `adsdevdoo/543xVL` main. It uses the `github-pages`
environment, `pages: write` and `id-token: write`. No custom domain is configured.
See [GitHub's workflow documentation](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages).

Download links are generated from `release/version.json`. Update the tooling
version and release notes for changed published assets; the publish job preserves
an existing release. Hardware remains revision 007 for this tools-only update.
The [initial compatibility matrix](../compatibility/README.md) intentionally has
no physical test records. CAD, emulator tests and nominal dimensions do not
substitute for measurements on the assembled card.

The kit page loads the version-matched `kit-library.zip` on request and verifies
its SHA-256 before use. Saved-file use requires choosing that ZIP locally.
The build allowlist includes six standalone engineering pages and three browser
kit assets; it never publishes emulator downloads, system BIOS or private board
passports. Electrical REVIEW_REQUIRED items appear on the landing page and in
the audit; a successful deployment does not change hardware qualification.

Tooling 1.8 publishes five additional offline pages: `memory-paths.html`,
`memory-faults.html`, `bus-logic.html`, `placement.html`, `compare.html`. The home
page now links 24 tools/documents. CPL is generated with each population kit.

## Tools 1.9

The homepage now links **28** tools/documents. Four new offline viewers cover
ROM/U7 timing, expanded DOS coverage, original-ROM I/O traces and mutation
checks. They are included in release assets and complete kits. Downloads are
pinned to the verified immutable release; signed provenance is verified before
publication and in the public-release check. Physical status remains UNTESTED.

## PCB downloads and history (tools 1.9.1)

The homepage offers one direct `543xVL-007-PCB.zip` download for both supported
U7 packages, then an explicit table of hardware revisions 001–007 with original
Gerber files and source tags. Revision 000 has no recoverable CAD/Gerber files.
The PCB ZIP is copied from the verified release; assembly-specific stencils stay
in generated kits. Local/live browser checks verify the download and history links.
