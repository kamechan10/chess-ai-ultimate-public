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
