"""Convert redirected DIAG543X 1.1/1.2/1.3 output, including bounded error samples."""
import argparse
import csv
import io
import json
from pathlib import Path


def parse(text):
    report = {'format': 'diag543x-report-1', 'results': [], 'modes': [], 'summary': None,
              'bank_errors': [], 'bit_errors': [], 'error_samples': [],
              'hardware_identity': 'Not recorded by the utility; attach the board test passport.'}
    statuses = {'PASS', 'FAIL', 'SKIP', 'ERROR', 'ABORT'}
    memory_tests = {'TEST', 'VBE', 'WALK', 'RANDOM', 'MARCH'}
    register_started = register_ended = False
    blt_cases=[]; blt_restore=None; blt_expected=10; blt_suite='BASIC'; blt_seed=None
    bios_cases=[];bios_restore=None
    bios_names=['TEXT_MODE','CURSOR_SHAPE','CURSOR_PAGES','CHARACTER_ATTRIBUTE','SCROLL_UP_GUARDS','SCROLL_DOWN_GUARDS','SCROLL_CLEAR_GUARDS','TELETYPE','WRITE_STRING','DAC_SINGLE','DAC_BLOCK','FONT_8X16_PLANE2','PACKED_PIXEL','PLANAR_PIXEL_XOR']
    for row in csv.reader(io.StringIO(text)):
        if not row:
            continue
        if row[0] == 'REGDUMP':
            if row != ['REGDUMP', '1'] or register_started: raise ValueError('Malformed REGDUMP')
            register_started = True
            report['registers'] = {}
        elif row[0] == 'REG':
            import re
            if not register_started or register_ended or len(row)!=4 or row[1] not in {'SR','CR','GR'} or not all(re.fullmatch('[0-9A-F]{2}', x) for x in row[2:]):
                raise ValueError('Malformed REG')
            key=row[1]+row[2]
            if key not in {'SR0F','SR16','SR1E','SR1F','CR11','CR27','GR18'} or key in report['registers']: raise ValueError('Unexpected register')
            report['registers'][key]=int(row[3],16)
        elif row[0] == 'REGEND':
            if row != ['REGEND','RESTORED'] or not register_started or register_ended: raise ValueError('Malformed REGEND')
            register_ended=True
        elif row[0] == 'BIOSCASE':
            if len(row)!=3 or len(bios_cases)>=14 or int(row[1])!=len(bios_cases)+1 or row[2]!=bios_names[len(bios_cases)]:raise ValueError('Malformed BIOSCASE')
            bios_cases.append(row[2])
        elif row[0] == 'BIOSRESTORE':
            if len(row)!=2 or row[1] not in {'PASS','FAIL'} or bios_restore is not None:raise ValueError('Malformed BIOSRESTORE')
            bios_restore=row[1]
        elif row[0] == 'BLTSUITE':
            if row!=['BLTSUITE','EXTENDED','64',str(0x54319007)] or blt_cases or blt_suite!='BASIC':raise ValueError('Malformed BLTSUITE')
            blt_expected=64;blt_suite='EXTENDED';blt_seed=0x54319007
        elif row[0] == 'BLTCASE':
            if len(row)!=2 or int(row[1])!=len(blt_cases)+1 or not 1<=int(row[1])<=blt_expected: raise ValueError('Malformed BLTCASE')
            blt_cases.append(int(row[1]))
        elif row[0] == 'BLTRESTORE':
            if len(row)!=2 or row[1] not in {'PASS','FAIL'} or blt_restore is not None: raise ValueError('Malformed BLTRESTORE')
            blt_restore=row[1]
        elif row[0] == 'RESULT':
            if len(row) != 10 or row[1] not in memory_tests | {'MODETEST','BLT','BLTEXT','BIOS'} or row[9] not in statuses:
                raise ValueError('Malformed RESULT record')
            report['results'].append(dict(test=row[1], cycle=int(row[2]), mode=int(row[3], 16),
                bank=int(row[4], 16), offset=int(row[5], 16), expected=int(row[6], 16),
                actual=int(row[7], 16), errors=int(row[8]), status=row[9]))
        elif row[0] in {'BANK','BIT','ERROR'}:
            if len(row) != (6 if row[0]=='ERROR' else 4) or row[1] not in memory_tests:
                raise ValueError('Malformed error distribution record')
            entry={'test':row[1]}
            if row[0]=='ERROR':
                entry.update(zip(['bank','offset','expected','actual'],[int(v,16) for v in row[2:]]))
                if not (0<=entry['bank']<64 and 0<=entry['offset']<65536 and entry['offset']%2==0 and
                        0<=entry['expected']<65536 and 0<=entry['actual']<65536):
                    raise ValueError('Error sample outside banked memory')
                report['error_samples'].append(entry)
            else:
                index=int(row[2],16 if row[0]=='BANK' else 10);count=int(row[3])
                if not 0<=index<(64 if row[0]=='BANK' else 16) or count<=0:
                    raise ValueError('Invalid error histogram')
                entry.update({('bank' if row[0]=='BANK' else 'bit'):index,'errors':count})
                report['bank_errors' if row[0]=='BANK' else 'bit_errors'].append(entry)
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
    if register_started:
        regs=report['registers'];chip=regs.get('CR27',0)&252
        wanted={'SR0F','SR16','SR1E','SR1F','CR11','CR27'} | ({'GR18'} if chip==160 else set())
        if not register_ended or set(regs)!=wanted or chip not in {160,168} or report['summary']['exit_code']!=0:
            raise ValueError('Incomplete or unsuccessful register snapshot')
    if report['summary']['exit_code'] not in range(6):
        raise ValueError('Invalid DOS exit code')
    if blt_cases or blt_restore or any(r['test'] in {'BLT','BLTEXT'} for r in report['results']):
        report['blt']={'suite':blt_suite,'seed':blt_seed,'cases_started':blt_cases,'completed_cases':report['summary']['completed_burn_cycles'],'mode_restoration':blt_restore}
        if report['summary']['exit_code']==0 and (blt_cases!=list(range(1,blt_expected+1)) or blt_restore!='PASS' or len(report['results'])!=blt_expected or report['summary']['completed_burn_cycles']!=blt_expected or any(r['status']!='PASS' or r['test']!=('BLTEXT' if blt_suite=='EXTENDED' else 'BLT') for r in report['results'])):raise ValueError('Incomplete successful BLT test')
    if bios_cases or bios_restore or any(r['test']=='BIOS' for r in report['results']):
        report['bios']={'cases_started':bios_cases,'completed_cases':report['summary']['completed_burn_cycles'],'mode_restoration':bios_restore}
        if report['summary']['exit_code']==0 and (bios_cases!=bios_names or bios_restore!='PASS' or len(report['results'])!=14 or report['summary']['completed_burn_cycles']!=14 or any(r['test']!='BIOS' or r['status']!='PASS' for r in report['results'])):raise ValueError('Incomplete successful BIOS test')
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
