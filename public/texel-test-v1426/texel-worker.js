'use strict';
let command=null, queue=[], failed=false;
function fail(e){failed=true;queue=[];self.postMessage({error:String(e?.message||e)});}
self.onmessage=e=>{if(failed)return;if(typeof e.data!=='string')return;try{if(command)command(e.data);else queue.push(e.data);}catch(err){fail(err);}};
try{
 importScripts('./texel.js');
 Texel({locateFile:p=>new URL(p,self.location.href).href, print:line=>self.postMessage(String(line)), printErr:line=>self.postMessage({stderr:String(line)}),onAbort:fail}).then(mod=>{
   if(failed)return;command=mod.cwrap('uciCommand',null,['string']);
   for(const line of queue)command(line);queue=[];
 }).catch(fail);
}catch(e){fail(e);}
