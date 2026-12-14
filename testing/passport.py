"""Create, validate and attach diagnostic evidence to an unqualified board test passport."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'assembly'))
sys.path.insert(0, str(ROOT / 'diagnostics'))
from generate import normalize
from report import parse

CHECKS = [
    ('inspection', 'Unpowered', 'Inspect IC pin 1, solder bridges, missing joints and connector seating.', 'No visible assembly defects; match the selected population.'),
    ('population', 'Unpowered', 'Check U7 package, ROM choice, RAS strap, R103, R104, selector and all four exact DRAM markings.', 'Exactly one ROM and at most one selector; values and matched DRAM quad match configuration.json. Mosel preliminary specification/lot must be confirmed.'),
    ('polarity', 'Unpowered', 'Inspect D1/D2/D3 and polarized C4/C90/C91/C92.', 'Orientation matches pad numbering and manufacturer drawing. C1/C3/C7 selected parts are bipolar.'),
    ('power_short', 'Unpowered', 'Measure VCC to GND with the card disconnected.', 'No persistent short; record resistance and meter conditions. No universal resistance threshold is implied.'),
    ('rom_readback', 'Unpowered', 'Read programmed ROM back and compare the whole device image.', 'Byte-for-byte match to the selected image; record SHA-256 for every bank.'),
    ('mechanics', 'Unpowered', 'Check connector fit, bracket/chassis fit and access to JP4.', 'No interference or forced insertion; factory finished-hole acceptance recorded.'),
    ('power', 'Powered', 'Measure TP1 relative to TP2 at idle and during diagnostics.', 'Nominal +5 V; record measured limits and compare with the fitted parts datasheets and system specification.'),
    ('vdd', 'Powered', 'Measure C40 pad 1 to pad 2 at startup, idle and memory/video load; compare with TP1/TP2. Check AVDD branches too.', 'VDD 4.75..5.25 V including ripple. Record min/max, drop, current scenario, probe and captures; jumper rating is not PCB ampacity.'),
    ('mid', 'Powered', 'Measure J1 pins 12/15 and GPU-side P1/P3 with the actual display/cable; keep J2 undriven.', 'Check HIGH/LOW and edges against both receivers and ELECTRICAL-006.md external-load profile. Record pull-ups, display/cable and captures.'),
    ('memory_levels', 'Powered', 'Probe MD, MA, RAS/CAS and WE at DRAM during stress across selected modes and supply conditions.', 'Compare levels, setup/hold, overshoot and MCLK with Cirrus and selected Samsung/Mosel limits in DRAM-OPTIONS.md. Samsung is recommended; replacement is not required. Worst-case limits do not establish positive HIGH margin or incompatibility. Measure the actual card; Mosel is experimental.'),
    ('reset', 'Powered', 'Capture TP3 during cold boot and reset, using a nearby return.', 'Compare reset timing and levels to the motherboard/chip requirements; attach scope capture.'),
    ('clocks', 'Powered', 'Measure TP5 OSC and TP6 LCLK with a low-capacitance probe.', 'OSC nominal 14.31818 MHz; LCLK matches motherboard setting. Record probe, levels, frequency and waveform.'),
    ('rom_enable', 'Powered', 'Capture TP4 EROM during cold boot.', 'ROM-enable activity agrees with the boot/decode sequence; attach capture.'),
    ('bank0', 'Functional', 'Power off, select bank 0, cold boot, run INFO and AUTO.', 'Correct expected BIOS boots; diagnostic return code 0. Record physical selection and ROM hash.'),
    ('bank1', 'Functional', 'Power off, select bank 1, cold boot, run INFO and AUTO.', 'Correct expected BIOS boots; diagnostic return code 0. Mark SKIP with reason if not fitted.'),
    ('burn', 'Functional', 'Run BURN with recorded cycle count and duration at the chosen VLB setting.', 'No errors or skipped tests; record elapsed ticks, temperature observations and full log.'),
    ('video', 'Functional', 'Run MODES, MODETEST and PATTERN with a suitable display.', 'Supported modes set/query successfully; manually inspect ramps, grid, colour and noise. Log display/cable.'),
]


def blank(board_id='', configuration=None):
    return {'format': '543xvl-passport-1', 'revision': '007', 'board_id': board_id,
        'qualification': 'UNTESTED', 'date': '', 'operator': '',
        'configuration': normalize(configuration or {}),
        'hardware': {k: '' for k in ['gpu_marking', 'dram_markings', 'motherboard', 'motherboard_bios', 'cpu',
            'vlb_clock_mhz', 'wait_states', 'display', 'vga_cable', 'factory_lot', 'bracket', 'instruments']},
        'jumpers': {k: '' for k in ['JP1', 'JP2', 'JP3_pairs_1_2_3_4_5_6', 'RAS0_RAS1', 'JP4']},
        'rom_banks_sha256': {'0': '', '1': ''},
        'checks': [{'id': i, 'phase': phase, 'procedure': procedure, 'acceptance': acceptance,
                    'status': 'NOT_RUN', 'measured': '', 'notes': '', 'evidence': []}
                   for i, phase, procedure, acceptance in CHECKS],
        'diagnostics': [], 'attachments': [], 'review_notes': ''}


def validate(data, directory=None):
    if len(json.dumps(data,indent=2,ensure_ascii=False).encode('utf8'))>60*1024*1024:
        raise ValueError('Passport exceeds 60 MiB; reduce embedded attachments')
    if data.get('format') != '543xvl-passport-1' or data.get('revision') != '007':
        raise ValueError('Wrong passport format/revision')
    normalize(data['configuration'])
    if data['qualification'] not in ['UNTESTED', 'IN_PROGRESS', 'REVIEWED']:
        raise ValueError('Invalid qualification state')
    if {c['id'] for c in data['checks']} != {c[0] for c in CHECKS} or len(data['checks']) != len(CHECKS):
        raise ValueError('Missing or duplicate checks')
    for check in data['checks']:
        if check['status'] not in ['NOT_RUN', 'PASS', 'FAIL', 'SKIP']:
            raise ValueError('Invalid check status')
        if check['status'] != 'NOT_RUN' and not any(check[k] for k in ['measured', 'notes', 'evidence']):
            raise ValueError(check['id'] + ': a result needs measurements, notes or evidence')
    for entry in data['diagnostics']:
        recorded={'bank_errors':[], 'bit_errors':[], 'error_samples':[], **entry['report']}
        if entry['environment'] not in ['hardware', 'emulator'] or entry['bank'] not in [0, 1]:
            raise ValueError('Invalid diagnostic environment/bank')
        if 'data_base64' in entry:
            content=base64.b64decode(entry['data_base64'],validate=True)
            if sha256(content).hexdigest()!=entry['sha256'] or parse(content.decode('cp437'))!=recorded:
                raise ValueError('Embedded diagnostic evidence/report mismatch')
        elif directory is not None:
            path = (directory / entry['file']).resolve()
            if not path.is_relative_to(directory.resolve()) or not path.is_file():
                raise ValueError('Diagnostic attachment missing or outside passport directory')
            if sha256(path.read_bytes()).hexdigest() != entry['sha256']:
                raise ValueError('Diagnostic evidence hash mismatch')
            if parse(path.read_text(encoding='cp437')) != recorded:
                raise ValueError('Diagnostic evidence/report mismatch')
    ids=set()
    for entry in data.get('attachments',[]):
        if entry['id'] in ids:raise ValueError('Duplicate attachment id')
        ids.add(entry['id'])
        if entry['mime'] not in ['image/png','image/jpeg','image/webp','application/pdf']:
            raise ValueError('Unsupported attachment type')
        content=base64.b64decode(entry['data_base64'],validate=True)
        if len(content)>10*1024*1024 or sha256(content).hexdigest()!=entry['sha256']:
            raise ValueError('Attachment size/hash mismatch')
        if entry['check_id'] not in {c[0] for c in CHECKS}:
            raise ValueError('Unknown attachment check')
    if data['qualification'] == 'REVIEWED':
        if not all(data[k] for k in ['board_id', 'date', 'operator', 'review_notes']):
            raise ValueError('Reviewed passport needs identity, date, reviewer and conclusion')
        if any(c['status'] == 'NOT_RUN' for c in data['checks']):
            raise ValueError('Unperformed checks must be completed or explicitly skipped with a reason')
    return data


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    new = sub.add_parser('new'); new.add_argument('--id', required=True); new.add_argument('--config', type=Path)
    new.add_argument('--output', type=Path, required=True)
    check = sub.add_parser('validate'); check.add_argument('passport', type=Path)
    attach = sub.add_parser('attach'); attach.add_argument('passport', type=Path); attach.add_argument('log', type=Path)
    attach.add_argument('--bank', type=int, choices=[0, 1], required=True)
    attach.add_argument('--environment', choices=['hardware', 'emulator'], required=True)
    a = p.parse_args()
    try:
        if a.command == 'new':
            config = json.loads(a.config.read_text(encoding='utf8')) if a.config else {}
            data = blank(a.id, config.get('configuration', config))
            destination = a.output
            if destination.exists():
                raise ValueError('Refusing to overwrite an existing board passport')
        else:
            destination = a.passport
            data = validate(json.loads(destination.read_text(encoding='utf8')), destination.parent)
        if a.command == 'attach':
            content = a.log.read_bytes(); digest = sha256(content).hexdigest()
            parsed = parse(content.decode('cp437'))
            relative = 'evidence/' + digest[:16] + '-' + a.log.name
            attachment = destination.parent / relative
            attachment.parent.mkdir(parents=True, exist_ok=True)
            attachment.write_bytes(content)
            entry = dict(file=relative, sha256=digest, bank=a.bank, environment=a.environment, report=parsed)
            if entry not in data['diagnostics']:
                data['diagnostics'].append(entry)
            # An attachment never silently certifies a check or a physical board.
        validate(data, destination.parent)
        if a.command != 'validate':
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(data, indent=2) + '\n', encoding='utf8')
        print('VALID passport; qualification:', data['qualification'])
    except (KeyError, TypeError, ValueError, OSError) as e:
        p.error(str(e))


if __name__ == '__main__':
    main()
