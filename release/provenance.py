"""Verify GitHub/Sigstore signature, workflow identity and every signed release digest."""
import argparse
import base64
from hashlib import sha256
import json
from pathlib import Path
import subprocess

REPO='adsdevdoo/543xVL'
WORKFLOW=REPO+'/.github/workflows/release-checks.yml'

def check_statement(statement,expected,commit):
    if statement.get('_type')!='https://in-toto.io/Statement/v1' or statement.get('predicateType')!='https://slsa.dev/provenance/v1':raise ValueError('Unexpected attestation type')
    rows=statement['subject'];subjects={r['name']:r['digest'].get('sha256') for r in rows}
    if len(rows)!=len(subjects) or subjects!=expected:raise ValueError('Signed subjects differ from release payloads')
    dependencies=statement['predicate']['buildDefinition']['resolvedDependencies']
    if not any(d.get('digest',{}).get('gitCommit')==commit and d.get('uri','').startswith('git+https://github.com/'+REPO+'@') for d in dependencies):raise ValueError('Attested source commit/repository differs')

def verify(directory,commit=None):
    expected={}
    for line in (directory/'SHA256SUMS').read_text(encoding='ascii').splitlines():
        h,n=line.split(maxsplit=1)
        if Path(n).name!=n or n in expected or len(h)!=64:raise ValueError('Invalid manifest')
        if sha256((directory/n).read_bytes()).hexdigest()!=h:raise ValueError('Payload hash mismatch: '+n)
        expected[n]=h
    if 'provenance.json' not in expected:raise ValueError('Missing signed provenance')
    del expected['provenance.json']
    bundle=json.loads((directory/'provenance.json').read_text())
    statement=json.loads(base64.b64decode(bundle['dsseEnvelope']['payload'],validate=True))
    source=json.loads((directory/'build-environment.json').read_text())['source_commit']
    if commit and source!=commit:raise ValueError('Unexpected build commit')
    check_statement(statement,expected,source)
    # The structural checks above are not authentication. Fail unless gh verifies
    # the certificate, transparency evidence, signed bytes and workflow identity.
    result=subprocess.run(['gh','attestation','verify',str(directory/'build-environment.json'),
        '--bundle',str(directory/'provenance.json'),'--repo',REPO,'--signer-workflow',WORKFLOW,
        '--source-digest',source,'--source-ref','refs/heads/main','--deny-self-hosted-runners','--format','json'],capture_output=True,text=True)
    if result.returncode:raise RuntimeError('Cryptographic provenance verification failed: '+result.stderr[-2000:])
    report={'status':'PASS_SIGNATURE_AND_ALL_SUBJECTS','source_commit':source,'signed_assets':len(expected),'workflow':WORKFLOW}
    print(json.dumps(report));return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('directory',type=Path);p.add_argument('--commit');a=p.parse_args();verify(a.directory,a.commit)
