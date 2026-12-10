/* Rodent IV browser UCI adapter; corresponding source in build package. GPL-3.0-or-later. */
'use strict';
let failed=false;
const error=e=>{if(!failed){failed=true;postMessage('rodenterror '+(e?.message||String(e)));}};
let ready;
try {
  importScripts('rodent-core.js');
  ready=createRodent({locateFile: name=>new URL(name,self.location.href).href,print: text=>postMessage(String(text)),printErr: text=>console.warn(text),onAbort: error});
  ready.catch(error);
} catch(e){error(e);}
let chain=Promise.resolve();
self.onmessage=e=>{
  chain=chain.then(async()=>{
    if(failed)return;
    const cmd=String(e.data).trim();
    if(cmd.length>=4096 || /[\r\n\0]/.test(cmd))throw Error('invalid UCI command');
    if(cmd==='quit'){self.close();return;}
    if(cmd==='stop')return; // caller must terminate worker for immediate cancellation
    if(/^go\b/.test(cmd)&&(!/\bmovetime\s+[1-9]\d*\b/.test(cmd)||/\b(infinite|ponder)\b/.test(cmd)))throw Error('finite movetime required');
    const module=await ready;
    module.ccall('rodent_command',null,['string'],[cmd]);
  }).catch(error);
};
