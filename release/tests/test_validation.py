import copy
from hashlib import sha256
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'diagnostics'))
from engineering.bus_timing import evaluate,bounds
from engineering.rom_trace import check_instruction
from diagnostics.blt_cases import cases,render
from diagnostics.report import parse
from release.provenance import check_statement,REPO

class ValidationTests(unittest.TestCase):
    def test_unknown_direction_is_not_a_hardware_pass(self):
        r=json.loads((ROOT/'engineering/bus-timing.json').read_text(encoding='utf8'))
        c=r['cases'][0];x=evaluate(r['limits'],'eprom',c['events_ns'])
        self.assertEqual(x['conclusion'],'UNKNOWN_DIR_TIMING');self.assertIsNone(x['isa_data_valid_by_ns'])
        self.assertTrue(x['overlaps']);self.assertEqual(x['physical_qualification'],'REVIEW_REQUIRED')
        with self.assertRaises(ValueError):bounds({'min':20,'max':10})
        with self.assertRaises(ValueError):evaluate(r['limits'],'eprom',{**c['events_ns'],'host_on':float('nan')})
        assumed=next(c for c in r['cases'] if c['id']=='assumed_guard')
        self.assertEqual(assumed['overlaps'],[])
        early=evaluate(r['limits'],'eprom',{**assumed['events_ns'],'host_on':410},assumed['dir_assumption'])
        self.assertTrue(any(c['bus']=='ISA' for c in early['overlaps']))

    def test_seeded_descriptors_retain_boundary_and_overlap_coverage(self):
        rows=cases();self.assertEqual(render(rows).encode(),(ROOT/'diagnostics/BLTEXT.INC').read_bytes())
        self.assertEqual(len(rows),64);self.assertEqual(len({r['rop'] for r in rows}),7)
        crossing={'source':0,'destination':0};overlaps={False:0,True:0}
        for r in rows:
            n=(r['height']-1)*r['pitch']+r['width'];ends={}
            for key in crossing:
                lo=r[key]-(n-1 if r['reverse'] else 0);hi=lo+n-1
                self.assertTrue(0<=lo<=hi<131072);ends[key]=(lo,hi)
                crossing[key]+=lo<65536<=hi
            a,b=ends.values();overlaps[r['reverse']]+=max(a[0],b[0])<=min(a[1],b[1])
        self.assertTrue(all(crossing.values()));self.assertTrue(all(overlaps.values()))

    def test_real_new_logs_and_truncation_rejection(self):
        for gpu in ['5430','5434']:
            for cmd,count,key in [('bltext',64,'blt'),('bios',14,'bios')]:
                raw=(ROOT/f'emulator/evidence/gd{gpu}-vlb/{cmd}.txt').read_text(encoding='cp437')
                r=parse(raw);self.assertEqual(r['summary']['exit_code'],0);self.assertEqual(r[key]['completed_cases'],count)
                self.assertEqual(r[key]['mode_restoration'],'PASS')
                with self.assertRaises(ValueError):parse(raw.replace(cmd.upper()+'RESTORE,PASS',cmd.upper()+'RESTORE,FAIL') if cmd=='bios' else raw.replace('BLTRESTORE,PASS','BLTRESTORE,FAIL'))
                prefix='BLTCASE,' if cmd=='bltext' else 'BIOSCASE,'
                with self.assertRaises(ValueError):parse('\n'.join(l for l in raw.splitlines() if not l.startswith(prefix)))

    def test_trace_rejects_wrong_opcode_direction_width_and_port(self):
        check_instruction(bytes.fromhex('ef'),0,1,'W',2,0x3c4)
        check_instruction(bytes.fromhex('66 ef'),0,2,'W',4,0x3c4)
        for code,d,w,p in [('ef','R',2,0x3c4),('ef','W',1,0x3c4),('e6 e9','W',1,0xe8),('90','W',1,0xe9)]:
            with self.assertRaises(ValueError):check_instruction(bytes.fromhex(code),0,len(bytes.fromhex(code)),d,w,p)

    def test_new_evidence_hashes_and_mutation_baselines(self):
        for name in ['engineering/bus-timing.json','engineering/rom-trace.json','engineering/mutations.json']:
            r=json.loads((ROOT/name).read_text(encoding='utf8'));self.assertFalse(r['physical_hardware_tested'])
            for n,h in r['source_sha256'].items():self.assertEqual(sha256((ROOT/n).read_bytes()).hexdigest(),h,n)
        r=json.loads((ROOT/'engineering/mutations.json').read_text());self.assertEqual(len(r['checks']),9)
        self.assertTrue(r['canonical_inputs_unchanged']);self.assertEqual(r['baseline_cam'],'PASS')
        self.assertTrue(all(x['status']=='PASS' for x in r['checks']))

    def test_signed_subject_policy_rejects_omitted_payload_or_wrong_source(self):
        commit='a'*40;expected={'kit.zip':'b'*64,'build-environment.json':'c'*64}
        s={'_type':'https://in-toto.io/Statement/v1','predicateType':'https://slsa.dev/provenance/v1',
           'subject':[{'name':n,'digest':{'sha256':h}} for n,h in expected.items()],
           'predicate':{'buildDefinition':{'resolvedDependencies':[{'uri':'git+https://github.com/'+REPO+'@refs/heads/main','digest':{'gitCommit':commit}}]}}}
        check_statement(s,expected,commit)
        bad=copy.deepcopy(s);bad['subject'].pop()
        with self.assertRaises(ValueError):check_statement(bad,expected,commit)
        with self.assertRaises(ValueError):check_statement(s,expected,'d'*40)
        bad=copy.deepcopy(s);bad['subject'].append(bad['subject'][0])
        with self.assertRaises(ValueError):check_statement(bad,expected,commit)

if __name__=='__main__':unittest.main()
