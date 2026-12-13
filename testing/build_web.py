"""Build the self-contained passport editor; no runtime server or network access."""
import json
from pathlib import Path
from passport import blank
ROOT=Path(__file__).resolve().parents[1]
def compile_editor(configuration=None):
    data={'template':blank('',configuration),'spec':json.loads((ROOT/'assembly/variants.json').read_text())}
    return (ROOT/'testing/web_template.html').read_text(encoding='utf8').replace('__DATA__',json.dumps(data,ensure_ascii=False).replace('<','\\u003c')).replace('/*__ASSEMBLY__*/',(ROOT/'assembly/engine.js').read_text(encoding='utf8')).replace('/*__ENGINE__*/',(ROOT/'testing/web_engine.js').read_text(encoding='utf8')).replace('/*__APP__*/',(ROOT/'testing/web_app.js').read_text(encoding='utf8'))
if __name__=='__main__':
    (ROOT/'testing/passport.html').write_text(compile_editor(),encoding='utf8',newline='\n')
    (ROOT/'testing/passport-template.json').write_text(json.dumps(blank(),indent=2)+'\n',encoding='utf8')
    print('Built offline passport editor')
