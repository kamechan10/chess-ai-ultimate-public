#!/usr/bin/env python3
"""Static staging checks; no deploy. Does not certify licensing."""
from pathlib import Path
from prepare_stockfish import ASSETS, verified
import re, json, hashlib, sys
R=Path(__file__).resolve().parents[1]; P=R/'public'; errors=[]
for f in ['index.html','licenses.html','sources.html','privacy.html','LICENSE.txt','rodent/rodent-core.js','rodent/rodent-core.wasm','rodent/rodent-worker.js','rodent/rodent-corresponding-source.tar.gz','texel-test-v1426/texel.js','texel-test-v1426/texel.wasm','texel-test-v1426/texel-worker.js','texel-test-v1426/texel-corresponding-source.tar.gz']:
    if not (P/f).is_file():errors.append('不足: '+f)
for f,size in [('stockfish-19-lite-single.js',28230),('stockfish-19-lite-single.wasm',1845971)]:
    path=P/'engines/stockfish-19.0.1'/f
    if not path.is_file() or path.stat().st_size!=size:errors.append('Stockfish未準備: '+f)
    elif not verified(path.read_bytes(),f):errors.append('公式SHA-256不一致: '+f)
    else: print(f,hashlib.sha256(path.read_bytes()).hexdigest())
for f in ['third-party/stockfish/stockfish-lite-corresponding-source-v19.0.1.zip','third-party/stockfish/Copying.txt','third-party/lichess/COPYING.txt','third-party/lichess/opening-provenance.tsv','third-party/lichess/lesson-provenance.tsv']:
    if not (P/f).is_file():errors.append('資料不足: '+f)
s=(P/'index.html').read_text();assert '1.4.27.4' in s
for pattern in ['value="stockfish-full"','stockfish-19-single','Stockfish 19 Full']:
    if pattern in s:errors.append('除外漏れ: '+pattern)
for f in P.rglob('*'):
    if f.name in ('texel-test.html','texel-cases.js'):errors.append('公開テストファイル: '+str(f))
for f,h in json.loads((P/'third-party/build-verification/manifest.json').read_text())['records'].items():
    if f=='stockfish':continue
    folder=P/('rodent' if f=='rodent' else 'texel-test-v1426')
    for item in h['comparison']:
        path=folder/item['file']
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=item['rebuilt_sha256']:errors.append('再生成版SHA-256不一致: '+str(path))
    if hashlib.sha256((folder/(f+'-worker.js')).read_bytes()).hexdigest()!=h['worker_sha256']:errors.append('Worker不一致: '+f)
    if hashlib.sha256((R/h['source']).read_bytes()).hexdigest()!=h['source_sha256']:errors.append('対応ソース不一致: '+f)
for e in errors:print(e)
print('静的構成チェック:', '未完了' if errors else '合格')
print('公開候補版：公開用タグ・取得リンク・Firebase実環境の確認が必要です。デプロイは実行しません。')
sys.exit(bool(errors))
