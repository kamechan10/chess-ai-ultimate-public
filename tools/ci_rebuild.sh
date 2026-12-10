#!/usr/bin/env bash
# Build from bundled source only; save candidates separately, never replace distribution binaries.
set -euo pipefail
root="$(pwd)"
engine="${1:?engine required}"
sdk="${2:?SDK version required}"
case "$engine:$sdk" in rodent:4.0.23|texel:4.0.23) ;; *) exit 2;; esac
out="$root/ci-results/$engine"
mkdir -p "$out"
exec > >(tee "$out/build.log") 2>&1
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
printf 'Engine: %s\nSDK: %s\nCommit: %s\n' "$engine" "$sdk" "$(git rev-parse HEAD)" | tee "$out/environment.txt"
if [[ "$engine" == rodent ]]; then echo 'Rodent: candidate SDK only; original version unknown.' | tee -a "$out/environment.txt"; fi
# Validate original manifest and official Stockfish distribution files before build.
sha256sum -c SHA256SUMS.txt
python3 tools/check_preparation.py
mkdir "$work/source"
# Do not execute anything from the tar archives before checking all entries.
python3 - "$engine" "$work/source" <<'PY'
import sys, zipfile, tarfile, pathlib, stat, shutil
kind, target = sys.argv[1], pathlib.Path(sys.argv[2])
paths = {'stockfish':'public/third-party/stockfish/stockfish-lite-corresponding-source-v19.0.1.zip','rodent':'public/rodent/rodent-corresponding-source.tar.gz','texel':'public/texel-test-v1426/texel-corresponding-source.tar.gz'}
def dest(name):
    p=pathlib.PurePosixPath(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name: raise ValueError(name)
    return target.joinpath(*p.parts)
if kind=='stockfish':
    with zipfile.ZipFile(paths[kind]) as z:
        for m in z.infolist():
            p=dest(m.filename)
            if stat.S_ISLNK(m.external_attr>>16): raise ValueError(m.filename)
            if m.is_dir(): p.mkdir(parents=True,exist_ok=True); continue
            p.parent.mkdir(parents=True,exist_ok=True)
            with z.open(m) as src,p.open('wb') as dst: shutil.copyfileobj(src,dst)
else:
    with tarfile.open(paths[kind]) as t:
        for m in t.getmembers():
            p=dest(m.name)
            if m.isdir(): p.mkdir(parents=True,exist_ok=True); continue
            if not m.isfile(): raise ValueError(m.name)
            p.parent.mkdir(parents=True,exist_ok=True)
            with t.extractfile(m) as src,p.open('wb') as dst: shutil.copyfileobj(src,dst)
PY
export EMSDK="$work/emsdk"
git clone --depth 1 --branch "$sdk" https://github.com/emscripten-core/emsdk.git "$EMSDK"
"$EMSDK/emsdk" install "$sdk"
"$EMSDK/emsdk" activate "$sdk"
# emsdk_env.sh is not guaranteed to be compatible with nounset.
set +u
source "$EMSDK/emsdk_env.sh"
set -u
emcc --version | tee -a "$out/environment.txt"
node --version | tee -a "$out/environment.txt"
cmake --version | head -1 | tee -a "$out/environment.txt"
case "$engine" in
 rodent)
    cd "$work/source"
    bash build.sh  # includes upstream 13-profile Node smoke test
    built="$PWD/dist/rodent"; original="$root/public/rodent"; js=rodent-core.js; wasm=rodent-core.wasm
    ;;
 texel)
    cd "$work/source"
    # Match bundled build-info.txt: worker,node.
    bash build-wasm.sh --node
    built="$PWD/build-wasm"; original="$root/public/texel-test-v1426"; js=texel.js; wasm=texel.wasm
    ;;
esac
python3 - "$built" "$original" "$out" "$js" "$wasm" <<'PY'
import pathlib, hashlib, json, sys
built, original, out = map(pathlib.Path, sys.argv[1:4]); result=[]
for name in sys.argv[4:]:
    a=(built/name).read_bytes(); b=(original/name).read_bytes()
    if not a or (name.endswith('.wasm') and a[:4]!=b'\x00asm'): raise ValueError('invalid build: '+name)
    result.append({'file':name,'rebuilt_sha256':hashlib.sha256(a).hexdigest(),'distributed_sha256':hashlib.sha256(b).hexdigest(),'identical':a==b,'rebuilt_bytes':len(a),'distributed_bytes':len(b)})
    # Candidates only: never write into public/ or deploy.
    candidate=out/'candidate'; candidate.mkdir(exist_ok=True)
    (candidate/name).write_bytes(a)
(out/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
print('COMPILE_OK; binary equality is a separate result. Mismatches require review; no replacement or deployment.')
PY

# Record source and original wrapper hashes, and include the unchanged wrapper for local testing.
case "$engine" in
 rodent) archive="$original/rodent-corresponding-source.tar.gz"; wrapper=rodent-worker.js ;;
 texel) archive="$original/texel-corresponding-source.tar.gz"; wrapper=texel-worker.js ;;
esac
sha256sum "$archive" "$original/$wrapper" | tee -a "$out/environment.txt"
cp "$original/$wrapper" "$out/candidate/$wrapper"
if [[ "$engine" == texel ]]; then
    cat > "$out/candidate/texel-smoke.cjs" <<'JS'
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const dir = __dirname;
const create = require(path.join(dir,'texel.js'));
(async () => {
  let lines=[];
  const mod=await create({wasmBinary:fs.readFileSync(path.join(dir,'texel.wasm')),print:s=>{lines.push(String(s));console.log(s);},printErr:s=>console.error(s)});
  const cmd=mod.cwrap('uciCommand',null,['string']);
  const send=s=>{lines=[];cmd(s);return lines.slice();};
  const uci=send('uci');
  assert(uci.includes('uciok'),'uciok missing');
  assert(uci.some(x=>x.startsWith('option name Strength ')),'Strength option missing');
  assert(send('isready').includes('readyok'),'readyok missing');
  const legal=new Set('a2a3 a2a4 b2b3 b2b4 c2c3 c2c4 d2d3 d2d4 e2e3 e2e4 f2f3 f2f4 g2g3 g2g4 h2h3 h2h4 b1a3 b1c3 g1f3 g1h3'.split(' '));
  for (const strength of [0,500,1000]) {
    send('ucinewgame');send('setoption name UCI_LimitStrength value false');send('setoption name Strength value '+strength);send('position startpos');
    const result=send('go movetime 200').find(x=>x.startsWith('bestmove '));
    assert(result && legal.has(result.split(/\s+/)[1]),'illegal or missing move: '+result);
    console.log('PASS Strength '+strength+': '+result);
  }
  console.log('TEXEL_SMOKE_OK: 3 legal start-position moves; not Elo calibration');
})().catch(e=>{console.error(e);process.exitCode=1;});
JS
    timeout 60 node "$out/candidate/texel-smoke.cjs" | tee "$out/smoke-test.txt"
else
    echo 'Rodent: bundled build.sh completed its 13-profile UCI smoke test; see build.log.' > "$out/smoke-test.txt"
fi
(cd "$out/candidate" && sha256sum -- *) > "$out/candidate-SHA256SUMS.txt"
echo 'VERIFICATION_OK; candidates only, not published or installed.' | tee "$out/status.txt"
