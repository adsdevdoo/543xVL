# Printable assembly documents

The guide recommends **four Samsung KM416C256BJ-6 chips** for the standard
build: they are suitable for the intended interface and footprint, and
replacement is not required. Mosel is experimental. The passport's pending
measurements concern the actual revision 007 card; they do not establish
incompatibility of the original Samsung memory.

- [Assembly guide with drawings](print/assembly-guide-007.pdf): seven pages,
  including the assembly sequence, component polarity, ROM/strap choices,
  first boot, front/back mounting views and the complete schematic.
- [Front mounting view](print/assembly-front-007.pdf).
- [Mirrored back mounting view](print/assembly-back-007.pdf).
- [Native schematic PDF](print/schematic-007.pdf), retaining its large sheet.
- [Blank test passport](print/test-passport-007.pdf): four printable pages;
  the editable JSON and evidence tool are in [testing](../testing/README.md).

Print the mounting views on A4 landscape and the guide text/worksheet on A4
portrait. The schematic is a vector large-format sheet: zoom, print on an
appropriate sheet, or tile it in a PDF viewer. Do not use a fit-to-page print
to judge physical drill or bracket dimensions.

Mounting drawings show **all footprint alternatives**, including DNP positions.
Use your generated `population.csv` to decide what to fit. Duplicate fabrication
text is removed only in a temporary board copy; actual silkscreen, body outlines
and numbered pads remain. The source CAD is unchanged.

Rebuild with Python 3.10+, ReportLab, pypdf and KiCad 9:

```sh
python -m pip install -r release/requirements.txt
python docs/build_guide.py
```

On nonstandard installs pass `--cli PATH` and `--kicad-python PATH`.
On headless Linux run under `xvfb-run -a` if the KiCad Python environment needs
a display. The script uses native KiCad PDF export for drawings and ReportLab
for the guide/worksheet. [manifest.json](print/manifest.json) records source
hashes, PDF hashes and page counts. Rebuild after changing its recorded inputs.

## Mechanical fit template

The separate [two-page 1:1 template](../mechanical/fit-template-007.pdf) covers
the PCB/connector and bracket datums. Print at Actual size / 100% and verify
the 50 mm scale bar. See the [model assumptions](../mechanical/README.md) before
using it for a physical fit check.
