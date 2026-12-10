#!/usr/bin/env python3
"""Local preparation only: verifies pinned release digests before using files."""
from pathlib import Path
import hashlib,json,urllib.request,os,sys
ROOT=Path(__file__).resolve().parents[1]
REL=Path('public/engines/stockfish-19.0.1')
TARGET=ROOT/REL
UPSTREAM='https://github.com/nmrugg/stockfish.js/releases/download/v19.0.1/'
ASSETS={'stockfish-19-lite-single.js': (28230, 'ccb130d7ff29408531c47d859a49f91d59d4f482d05a53eb1a3231a4f624c91a'), 'stockfish-19-lite-single.wasm': (1845971, 'ee4f115bdb2d32cadf96cada104a05b5ec257d7ad6f57582190b49bc71f096de')}
def verified(data,name):
    size,sha=ASSETS[name];return len(data)==size and hashlib.sha256(data).hexdigest()==sha and (not name.endswith('.wasm') or data[:4]==b'\x00asm')
def main():
    manifest={}; TARGET.mkdir(parents=True,exist_ok=True)
    for name,(size,sha) in ASSETS.items():
        dest=TARGET/name; old=Path.home()/'chess_ai_public_test_14271'/REL/name; older=Path.home()/'chess_ai_public_test_1427'/REL/name
        data=None
        for f in (dest,Path.home()/'chess_ai_public_test_14274'/REL/name,Path.home()/'chess_ai_public_test_14273'/REL/name,Path.home()/'chess_ai_public_test_14272'/REL/name,old,older):
            if f.is_file() and verified(f.read_bytes(),name):
                data=f.read_bytes();print('既存ファイル再利用（公式SHA-256一致）:',f,flush=True);break
        if data is None:
            print('公式リリース取得:',name,flush=True)
            req=urllib.request.Request(UPSTREAM+name,headers={'User-Agent':'Chess-AI-Ultimate-prepare/1.1'})
            with urllib.request.urlopen(req,timeout=60) as r:data=r.read(size+1)
        if not verified(data,name):raise ValueError('公式SHA-256またはサイズ不一致: '+name)
        tmp=TARGET/(name+'.part');tmp.write_bytes(data);os.replace(tmp,dest)
        manifest[name]={'size':size,'sha256':sha,'url':UPSTREAM+name}
    (ROOT/'stockfish-download.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print('Stockfish Lite 2ファイルの公式SHA-256照合完了。公開はしていません。')
if __name__=='__main__':
    try:main()
    except Exception as e:print('取得失敗:',e,file=sys.stderr);sys.exit(1)
