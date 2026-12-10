#!/usr/bin/env bash
# Build from bundled source only; never replace distribution binaries.
set -euo pipefail
root="$(pwd)"
engine="${1:?engine required}"
sdk="${2:?SDK version required}"
case "$engine:$sdk" in stockfish:6.0.9|rodent:4.0.23|texel:4.0.23) ;; *) exit 2;; esac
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
 stockfish)
    cd "$work/source/stockfish.js-0d5dd7944f88c817c07a26bc4fb1905d5f9c46d6"
    sha256sum src/nn-61e7af4bb97d.nnue
    echo '61e7af4bb97d51eeeb25d322916f86513b5cd3a827ce189c98c6e31946f99e5b  src/nn-61e7af4bb97d.nnue' | sha256sum -c -
    npm install --ignore-scripts --no-audit --no-fund
    npm run build-single-lite -- --strict-em-check
    built="$PWD/src"; original="$root/public/engines/stockfish-19.0.1"; js=stockfish-19-lite-single.js; wasm=stockfish-19-lite-single.wasm
    ;;
 rodent)
    cd "$work/source"
    bash build.sh  # includes upstream 13-profile Node smoke test
    built="$PWD/dist/rodent"; original="$root/public/rodent"; js=rodent-core.js; wasm=rodent-core.wasm
    ;;
 texel)
    cd "$work/source"
    # Match published worker-only build, not the alternate --node build.
    bash build-wasm.sh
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
    # Retain hashes, not rebuilt binaries: these are not release assets.
(out/'comparison.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
print('BUILD_OK; binary equality is a separate result. Mismatches require review; no replacement or deployment.')
PY
