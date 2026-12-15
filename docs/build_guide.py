"""Build the printable revision 007 assembly guide, CAD PDFs and blank test passport.

Python with reportlab and pypdf; KiCad 9 CLI. No CAD files are modified.
"""
import argparse
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from pypdf import PdfReader, PdfWriter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'docs/print'
sys.path.insert(0, str(ROOT / 'testing'))
from passport import CHECKS
rl_config.invariant = 1
GREEN = colors.HexColor('#174d3d')
GRAY = colors.HexColor('#52645c')
STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle(name='Title007', fontName='Helvetica-Bold', fontSize=29, leading=34, textColor=GREEN, spaceAfter=14))
STYLES.add(ParagraphStyle(name='Head007', fontName='Helvetica-Bold', fontSize=17, leading=21, textColor=GREEN, spaceAfter=12))
STYLES.add(ParagraphStyle(name='Body007', fontName='Helvetica', fontSize=10, leading=14, textColor=colors.HexColor('#25382e'), spaceAfter=9))
STYLES.add(ParagraphStyle(name='Small007', fontName='Helvetica', fontSize=8, leading=11, textColor=GRAY, spaceAfter=5))


def para(text, style='Body007'):
    return Paragraph(text, STYLES[style])


def table(rows, widths, header=True):
    data = [[para(escape(str(cell)).replace('\n', '<br/>'), 'Small007') for cell in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign='LEFT')
    commands = [('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8), ('TOPPADDING', (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7), ('LINEBELOW', (0, 0), (-1, -1), .4, colors.HexColor('#d8e3db'))]
    if header:
        commands += [('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dce9df'))]
    t.setStyle(TableStyle(commands))
    return t


def footer(canvas, document):
    canvas.setStrokeColor(colors.HexColor('#c4d4c8'))
    canvas.line(18*mm, 17*mm, 192*mm, 17*mm)
    canvas.setFont('Helvetica', 8); canvas.setFillColor(GRAY)
    canvas.drawString(18*mm, 12*mm, 'MK-543xVL-007 | Assembly and test documents | Prototype')
    canvas.drawRightString(192*mm, 12*mm, str(document.page))


def document(path, story, title):
    doc = SimpleDocTemplate(str(path), pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
        topMargin=20*mm, bottomMargin=23*mm, title=title, author='543xVL project')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)


def guide(path):
    story = [para('MK-543xVL', 'Title007'), para('Assembly guide / revision 007', 'Head007'),
        para('A printable companion to the selected population manifest, interactive map and test passport.'),
        Image(str(ROOT/'kicad/renders/543xVL-perspective.png'), width=174*mm, height=92*mm),
        Spacer(1, 5*mm), para('<b>Before soldering</b>'),
        para('Generate the configuration for the actual GPU donor, ROM and U7 package. Use its purchase.csv and population.csv throughout assembly. The pictures show an illustrative JP4 Flash population; optional J2/U11 may be omitted.'),
        para('This guide contains both mounting sides and the complete native schematic as vector PDF appendices. The back mounting view is mirrored as seen from the solder side. All footprints are shown, including alternatives; the population manifest decides what to fit.'),
        para('<b>Hardware status:</b> Prototype; electrical audit REVIEW_REQUIRED. R33 DC margin and VDD feed are corrected; MID external loading, GPU/DRAM levels and measured local VDD remain open (engineering/electrical.html). CAD and emulated BIOS tests do not close these items. Keep factory hole-tolerance confirmation and physical measurements with the passport.'),
        para('<b>Standard memory:</b> Samsung KM416C256BJ-6 is suitable and recommended; replacement is not required. The original author reports a working card; revision 007 still needs physical tests.'),
        para('Project: github.com/adsdevdoo/543xVL', 'Small007'), PageBreak(),
        para('01 / Assembly sequence', 'Head007')]
    rows = [['Stage', 'Work and inspection']]
    rows += [
        ['1. Identify', 'Check the PCB revision, purchased packages and donor markings against the generated BOM. Inspect bare copper, bevels and plated holes.'],
        ['2. Small parts', 'Fit backside SMD parts first, including R103 for the chosen ROM. Fit front passive parts and protection devices. Inspect joints before they become obstructed.'],
        ['3. Logic and GPU', 'Fit the selected U7 package, then other logic, memory and GPU. Match pad 1 to the package drawing and PCB marker; inspect fine-pitch pins for bridges.'],
        ['4. Straps', 'Fit R1-R4, R100/R101; leave R5 empty. Fit only RAS1 for GD5434 or RAS0 for GD5430/GD5440.'],
        ['5. Tall parts', 'Fit the oscillator, selected ROM socket/package, electrolytics, headers and VGA connector. Confirm connector and bracket seating before final soldering.'],
        ['6. Optional parts', 'Fit J2/U11/LED only if selected. For two-bank Flash fit R104 and JP4.'],
        ['7. ROM', 'Program and verify the exact selected image in an external programmer. Disconnect power before inserting/removing the ROM or changing the bank.'],
        ['007 resistors', 'R33/R31/R35 = 4.7k; R30/R34 = 100 ohm. Fit both R50/R51 as CRCW12060000Z0EAHP (<=5 milliohm each). See engineering/ELECTRICAL-006.md; do not mix old/new MID pairs.'],
        ['8. Inspect', 'Compare fitted parts to population.csv, inspect soldering and test for supply shorts. Complete the unpowered passport checks before first boot.']]
    story += [table(rows, [32*mm, 142*mm]), Spacer(1, 5*mm), para('<b>Polarity and package details</b>'),
        para('D1 FDLL457A and D2 TMMBAT42: match the cathode band to the actual pad pinout. D3: pad 1 is cathode/GND. C4 and C90-C92 are polarized. The specified C1/C3/C7 EEEHP1C100R parts are bipolar even though legacy PCB markings retain a polarity sign. Do not infer polarity from a generic 3D model.'), PageBreak(),
        para('02 / Population and straps', 'Head007'),
        table([['Selection', 'Required configuration'],
            ['U2-U5', 'Recommended: four matched Samsung KM416C256BJ-6, 5 V FPM, 60 ns, SOJ-40. Suitable for this interface/footprint; replacement is not required. Mosel V53C16256SHK50 is experimental; see engineering/DRAM-OPTIONS.md.'],
            ['U7', 'DW = SN74LS245DW/DWR; NS = SN74LS245NSR. Use the kit population-specific stencil. DB/PW do not fit.'],
            ['EPROM', '27C256 in U8 DIP or U8A1 PLCC, never both. R103 = 0 ohm. JP4/R104 omitted.'],
            ['Flash', 'SST27SF512-70-3C-PGE in the DIP socket; R103 = 10 kohm. Program all 65536 bytes off-board. No in-system flashing.'],
            ['Two banks', 'R104 = 1 kohm; fit JP4. JP4 closed = bank 0, open = bank 1. Switch only with power off.'],
            ['JP1 / IRQ', 'Normally open unless the intended software requires the card interrupt.'],
            ['JP2 / >33 MHz', 'Motherboard-dependent timing strap. The label is not a guarantee of high-frequency operation. Record the chosen setting.'],
            ['JP3 / LFB', 'Independent pairs 1-2, 3-4, 5-6. Follow the PCB 64 MB / 32 MB / 2 GB address diagram; these are base addresses, not DRAM capacity.'],
            ['X1', '5 V ASL-14.31818MHZ, 7.0 x 5.08 mm. Do not substitute a 3.3 V ASV oscillator.'],
            ['U11', 'Optional 93C46AT-I/SN Microwire EEPROM. Rotated-pinout 93C46AX does not fit.']], [32*mm, 142*mm]),
        Spacer(1, 5*mm), para('General strap shunts are supplied as spares. Neither the generator nor this guide chooses motherboard-specific IRQ, timing or LFB settings. Record them in the passport.'),
        para('For a Flash image with one BIOS, both 32 KiB banks are duplicated. For two different images, verify their hashes and boot each bank separately. ROM shadowing can affect what INFO reads at C000.'), PageBreak(),
        para('03 / First boot and diagnosis', 'Head007'),
        para('Use a suitable test motherboard and known display. Record the board identity, ROM hashes, VLB frequency and wait-state settings before testing. Start with a conservative motherboard configuration.'),
        table([['Point', 'Measurement'], ['TP1 / TP2', '+5 V supply / local ground. Record idle/load; also measure VDD across C40 pads 1/2: 4.75..5.25 V including ripple.'],
            ['TP3', 'RESET activity at power-up and reset.'], ['TP4 / TP7', 'EROM activity during boot / nearby ground.'],
            ['TP5 / TP7', 'OSC nominal 14.31818 MHz / nearby ground.'], ['TP6 / TP8', 'LCLK from motherboard / nearby ground.']], [35*mm, 139*mm]),
        Spacer(1, 4*mm), para('Use a high-impedance, low-capacitance probe and short ground spring for clocks. These pads are measurement access, not power inputs. Record waveforms rather than assigning PASS from frequency alone.'),
        table([['DOS command', 'Purpose'], ['DIAG543X AUTO > AUTO.TXT', 'ROM information and VGA/VBE memory screening.'],
            ['DIAG543X BURN 100 > BURN.TXT', '100 VGA + VBE cycles; stops on error/skip or Esc. Record actual duration.'],
            ['DIAG543X DEEP > DEEP.TXT', 'Walking bits, pseudorandom data and word-oriented March C-.'],
            ['DIAG543X MODES > MODES.TXT', 'List BIOS-reported mode capabilities.'],
            ['DIAG543X MODETEST > MODTEST.TXT', 'Set/query supported graphics modes; previous mode restored. This does not inspect image quality.'],
            ['DIAG543X REGS > REGS.TXT', 'Read-only Cirrus snapshot for the offline register/timing decoder.'],
            ['DIAG543X PATTERN', 'Manually inspect ramps, colours and grid.']], [70*mm, 104*mm]),
        Spacer(1, 3*mm), para('DIAG543X 1.6 adds BLTEXT (64 BitBLTs, 128 KiB guards) and BIOS (14 functional checks); BLT retains 10 cases. Tests restore the mode, not screen/palette. Banked memory tests may select 107h (1280x1024x8); use a compatible display. Exit: 0 complete, 1 mismatch, 2 skip, 3 operation error, 4 argument, 5 Esc. Convert logs with diagnostics/report.py; record bank/environment.'),
        para('007 electrical checks: measure MID, DRAM timing/levels and local VDD. The worst-case HIGH calculation (2.4 - 2.4 = 0 V) does not mean that Samsung is incompatible or that actual margin is zero. Replacement is not required. DOS/86Box PASS does not measure these signals. See engineering/ELECTRICAL-006.md.'),
          para('Cold-boot each BIOS bank after changing the selector with power off. A passing emulator log or CAD report is not a physical-board result. Use testing/passport.html or passport.py for the board record; unresolved tests remain NOT_RUN.'),
        para('Appendices: front assembly view, mirrored back assembly view, full schematic. Drawings are vector exports; zoom or print the large schematic on an appropriate sheet.', 'Small007')]
    document(path, story, 'MK-543xVL-007 assembly guide')


def passport(path):
    story = [para('Board test passport', 'Title007'), para('MK-543xVL-007 / blank worksheet', 'Head007'),
        para('<b>NOT TESTED.</b> This template contains no measured results. A reviewer must identify the actual hardware, attach evidence and explain every skipped check.'),
        table([['Identity', 'Record'], ['Board ID / factory lot', '\n_______________________________'], ['Date / operator / reviewer', '\n_______________________________'],
            ['GPU / DRAM markings', '\n_______________________________'], ['Motherboard / BIOS / CPU', '\n_______________________________'],
            ['VLB MHz / wait states', '\n_______________________________'], ['Display / VGA cable', '\n_______________________________'],
            ['ROM / bank 0 SHA-256', '\n_______________________________'], ['Bank 1 SHA-256', '\n_______________________________'],
            ['JP1 / JP2 / JP3 pairs', '\n_______________________________'], ['RAS strap / selector / R103', '\n_______________________________'],
            ['Instruments / probe / bracket', '\n_______________________________']], [62*mm, 112*mm]),
        Spacer(1, 5*mm), para('Attach configuration.json, ROM readback, photographs, scope captures and complete DOS output. Label each diagnostic log as hardware or emulator and record the physically selected bank.', 'Small007')]
    for title, checks in [('Unpowered inspection', CHECKS[:6]), ('Powered measurements', CHECKS[6:13]), ('Functional tests', CHECKS[13:])]:
        story += [PageBreak(), para(title, 'Head007'), para('For every row: record PASS / FAIL / SKIP, the measured value or observation, and an evidence filename. Empty rows mean NOT_RUN.', 'Small007')]
        rows = [['Check / method', 'Result / measurement / evidence']]
        for identifier, phase, procedure, acceptance in checks:
            rows.append([identifier + '\n' + procedure + '\nCriterion: ' + acceptance, '\n_____________________\n\n_____________________'])
        story += [table(rows, [112*mm, 62*mm])]
    document(path, story, 'MK-543xVL-007 blank test passport')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cli', type=Path)
    p.add_argument('--kicad-python', type=Path)
    a = p.parse_args()
    cli = a.cli or shutil.which('kicad-cli') or (Path('C:/Program Files/KiCad/9.0/bin/kicad-cli.exe') if os.name == 'nt' else None)
    if not cli or not subprocess.check_output([str(cli), 'version'], text=True).startswith('9.'):
        p.error('KiCad 9 CLI is required')
    OUT.mkdir(parents=True, exist_ok=True)
    def run(*args):
        subprocess.run([str(cli), *map(str, args)], check=True, capture_output=True)
    run('sch', 'export', 'pdf', '--output', OUT/'schematic-007.pdf', '--black-and-white', ROOT/'kicad/GD5434.kicad_sch')
    kp = a.kicad_python or (Path(cli).with_name('python.exe') if os.name=='nt' else Path('/usr/bin/python3'))
    subprocess.run([str(kp),str(ROOT/'docs/export_drawings.py'),'--cli',str(cli)],check=True)
    with tempfile.TemporaryDirectory() as temp:
        core = Path(temp)/'guide.pdf'; guide(core)
        writer = PdfWriter()
        for file in [core, OUT/'assembly-front-007.pdf', OUT/'assembly-back-007.pdf', OUT/'schematic-007.pdf']:
            writer.append(str(file))
        writer.add_metadata({'/Title': 'MK-543xVL-007 assembly guide and drawings', '/Author': '543xVL project'})
        with (OUT/'assembly-guide-007.pdf').open('wb') as f:
            writer.write(f)
    passport(OUT/'test-passport-007.pdf')
    inputs = ['docs/build_guide.py', 'docs/export_drawings.py', 'testing/passport.py', 'kicad/GD5434.kicad_pcb', 'kicad/GD5434.kicad_sch',
              'kicad/GD5434.kicad_pro', 'kicad/renders/543xVL-perspective.png']
    report = {'revision': '007', 'sources': {n: sha256((ROOT/n).read_bytes()).hexdigest() for n in inputs},
        'files': {f.name: {'sha256': sha256(f.read_bytes()).hexdigest(), 'pages': len(PdfReader(f).pages)} for f in sorted(OUT.glob('*-007.pdf'))}}
    (OUT/'manifest.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf8')
    print({n: value['pages'] for n, value in report['files'].items()})


if __name__ == '__main__':
    main()
