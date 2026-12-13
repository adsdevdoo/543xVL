"""Convert redirected DIAG543X 1.1 output into JSON and optional result CSV."""
import argparse
import csv
import io
import json
from pathlib import Path


def parse(text):
    report = {'format': 'diag543x-report-1', 'results': [], 'modes': [], 'summary': None,
              'hardware_identity': 'Not recorded by the utility; attach the board test passport.'}
    statuses = {'PASS', 'FAIL', 'SKIP', 'ERROR', 'ABORT'}
    for row in csv.reader(io.StringIO(text)):
        if not row:
            continue
        if row[0] == 'RESULT':
            if len(row) != 10 or row[1] not in {'TEST', 'VBE', 'MODETEST'} or row[9] not in statuses:
                raise ValueError('Malformed RESULT record')
            report['results'].append(dict(test=row[1], cycle=int(row[2]), mode=int(row[3], 16),
                bank=int(row[4], 16), offset=int(row[5], 16), expected=int(row[6], 16),
                actual=int(row[7], 16), errors=int(row[8]), status=row[9]))
        elif row[0] == 'MODE':
            if len(row) != 7 or row[6] not in {'AVAILABLE', 'UNSUPPORTED', 'QUERY_FAILED'}:
                raise ValueError('Malformed MODE record')
            report['modes'].append(dict(mode=int(row[1], 16), width=int(row[2]), height=int(row[3]),
                bpp=int(row[4]), attributes=int(row[5], 16), status=row[6]))
        elif row[0] == 'SUMMARY':
            if len(row) != 5 or report['summary'] is not None:
                raise ValueError('Expected one SUMMARY per captured command')
            report['summary'] = dict(completed_burn_cycles=int(row[1]), mismatching_words=int(row[2]),
                bios_ticks=int(row[3]), exit_code=int(row[4]))
    if report['summary'] is None:
        raise ValueError('Missing SUMMARY: output may be truncated or from an older diagnostic')
    if report['summary']['exit_code'] not in range(6):
        raise ValueError('Invalid DOS exit code')
    report['summary']['elapsed_seconds_approx'] = round(report['summary']['bios_ticks'] / 18.2065, 3)
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('input', type=Path)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--csv', type=Path)
    a = p.parse_args()
    try:
        report = parse(a.input.read_text(encoding='cp437'))
    except (ValueError, OSError) as e:
        p.error(str(e))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf8')
    if a.csv:
        a.csv.parent.mkdir(parents=True, exist_ok=True)
        with a.csv.open('w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=['test', 'cycle', 'mode', 'bank', 'offset', 'expected', 'actual', 'errors', 'status'])
            w.writeheader()
            w.writerows(report['results'])
    print(a.output)


if __name__ == '__main__':
    main()
