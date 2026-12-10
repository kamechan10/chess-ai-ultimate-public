#!/usr/bin/env python3
"""Read-only preflight. No credentials, no upload, no deployment."""
import argparse, hashlib, json, urllib.request, sys
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
R=Path(__file__).resolve().parents[1]; P=R/'public'; M=json.loads((R/'release-plan.json').read_text()); RAW='https://raw.githubusercontent.com/'+M['repository']+'/'+M['tag']+'/'
def sha(data):return hashlib.sha256(data).hexdigest()
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  self.links.extend(v for k,v in attrs if k in ('href','src') and v)
def main():
 a=argparse.ArgumentParser();a.add_argument('--online',action='store_true',help='verify public tagged source files without login');args=a.parse_args();errors=[]
 known=M['public_files']|M['stockfish_external']; excluded=set(M['github_only']); cfg=json.loads((R/'firebase.hosting-plan.json').read_text())['hosting']; guard=json.loads((R/'firebase.json').read_text())['hosting']
 if guard!={**cfg,'public':'.release-not-authorized'} or (R/guard['public']).exists():errors.append('default deployment guard mismatch')
 if cfg['public']!='public' or cfg['predeploy']!=['python3 tools/check_release_gate.py']: errors.append('deployment guard/config mismatch')
 if json.loads((R/'.firebaserc').read_text())['projects']['default']!=M['firebase_project']:errors.append('project mismatch')
 if set(cfg['ignore'])!={'firebase.json','**/.*','**/node_modules/**'}|{'**/'+x for x in excluded}:errors.append('ignore mismatch')
 actual={p.relative_to(P).as_posix() for p in P.rglob('*') if p.is_file()}
 for x in sorted(actual-set(known)):errors.append('unexpected public file: '+x)
 for x,h in known.items():
  p=P/x
  if not p.is_file():
   if x in M['stockfish_external'] and not args.online: print('Stockfish not prepared:',x);continue
   errors.append('missing: '+x)
  elif sha(p.read_bytes())!=h:errors.append('hash mismatch: '+x)
 for x in excluded:
  if ('\"'+x+'\"') in (P/'index.html').read_text() or ("'"+x+"'") in (P/'index.html').read_text():errors.append('excluded app link: '+x)
 for p in P.rglob('*.html'):
  parser=Links();parser.feed(p.read_text())
  for link in parser.links:
   if link.startswith(RAW):
    x=unquote(link[len(RAW):]);
    if not x.startswith('public/') or x[7:] not in excluded:errors.append('unplanned source link: '+link)
    continue
   u=urlsplit(link)
   if u.scheme or u.netloc or not u.path:continue
   target=(p.parent/unquote(u.path)).resolve()
   if not target.is_file() or not target.is_relative_to(P):errors.append('broken link: '+str(p.relative_to(P))+' -> '+link)
   elif target.relative_to(P).as_posix() in excluded:errors.append('excluded relative link: '+link)
 if args.online and not errors:
  # Public raw endpoint: exact matching content, no authentication; check all public files.
  for x,h in known.items():
   try:
    req=urllib.request.Request(RAW+'public/'+x,headers={'User-Agent':'Chess-AI-release-check/1.0'})
    with urllib.request.urlopen(req,timeout=40) as res:data=res.read(20*1024*1024+1)
    if sha(data)!=h:errors.append('remote hash mismatch: '+x)
    else:print('remote OK:',x,flush=True)
   except Exception as e:errors.append('remote unavailable: '+x+' '+str(e));break
 print('Firebase payload files (including Stockfish):',len(set(known)-excluded))
 print('GitHub-only source files:',len(excluded))
 for e in errors:print('ERROR:',e,file=sys.stderr)
 print('Release update preflight:', 'FAIL' if errors else 'PASS');print('No deployment. Live preview, API, full archive, history and analytics remain separate checks.')
 return int(bool(errors))
if __name__=='__main__':sys.exit(main())
