#!/usr/bin/env python3
"""Local heuristic review. No network, no Git writes, no secret values printed."""
import getpass, hashlib, io, re, tarfile, zipfile, sys, warnings
from pathlib import Path
LIMIT=64*1024*1024
def sha(data): return hashlib.sha256(data).hexdigest()
RULES={
 'GitHub token': rb'\b(?:gh[pousr]_[A-Za-z0-9]{30,255}|github_pat_[A-Za-z0-9_]{40,255})\b',
 'Private key': rb'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----',
 'AWS access key': rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
 'Google API key': rb'\bAIza[0-9A-Za-z_-]{35}\b',
 'Google OAuth token': rb'\bya29\.[A-Za-z0-9_-]{30,}\b',
 'Slack token': rb'\bxox[baprs]-[0-9A-Za-z-]{20,}\b',
 'OpenAI-style key': rb'\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}\b',
 'URL credentials': rb'https?://[^\s/:@<>"\']{1,80}:[^\s/@<>"\']{4,160}@',
 'Credential assignment (review)': rb'(?im)\b(?:password|passwd|api[_-]?key|access[_-]?token|client[_-]?secret|secret[_-]?key|auth[_-]?token)\s*[=:]\s*["\'][^\s"\'<>]{8,200}["\']',
}
RULES={k:re.compile(v) for k,v in RULES.items()}

class Audit:
    def __init__(self, private_email): self.private_email=private_email.lower();self.hits=[];self.gaps=[];self.count=0;self.total=0;self.archives=0;self.seen=set();self.other_emails=set();self.noreply=set();self.runs=[]
    def label(self,s):
        # Do not expose a token even if it was placed in a filename.
        s=str(s); raw=s.encode('utf-8','replace')
        return '[要確認の名前]' if self.private_email in raw.lower() or any(r.search(raw) for r in RULES.values()) else re.sub(r'[\x00-\x1f\x7f]','?',s)[:240]
    def gap(self,s): self.gaps.append(self.label(s))
    def scan(self,name,data,depth=0):
        original_name=str(name); name=self.label(original_name); self.count+=1; self.total+=len(data)
        if name=='[要確認の名前]':self.hits.append(('認証情報形式の名前',name))
        leaf=original_name.rsplit('/',1)[-1].rsplit('!',1)[-1].lower()
        if leaf in ('.env','.netrc','.git-credentials','id_rsa','id_ed25519','credentials.json','service-account.json') or leaf.endswith(('.p12','.pfx','.key')):self.hits.append(('秘密ファイル名候補',name))
        if len(data)>LIMIT or self.total>1024*1024*1024 or depth>5:
            self.gap('検査上限: '+name);return
        if self.private_email in data.lower():self.hits.append(('非公開メール一致',name))
        for kind,rule in RULES.items():
            if rule.search(data): self.hits.append((kind,name))
        h=sha(data)
        if h in self.seen:return
        self.seen.add(h)
        try:
            if data.startswith(b'PK\x03\x04') or name.lower().endswith('.zip'):
                self.archives+=1
                with zipfile.ZipFile(io.BytesIO(data)) as z:
                    for m in z.infolist():
                        if m.is_dir():continue
                        if m.file_size>LIMIT or m.flag_bits&1: self.gap('ZIP項目未検査: '+name+'!'+m.filename);continue
                        self.scan(name+'!'+m.filename,z.read(m),depth+1)
            elif data.startswith(b'\x1f\x8b') or name.lower().endswith(('.tar','.tgz','.tar.gz','.tar.bz2','.tar.xz')):
                self.archives+=1
                with tarfile.open(fileobj=io.BytesIO(data),mode='r:*') as t:
                    for m in t:
                        if m.isdir():continue
                        if not m.isfile() or m.size>LIMIT:self.gap('tar項目未検査: '+name+'!'+m.name);continue
                        with t.extractfile(m) as f:self.scan(name+'!'+m.name,f.read(),depth+1)
            elif name.lower().endswith(('.7z','.rar','.bz2','.xz','.gz')):
                self.gap('未対応圧縮形式: '+name)
        except (OSError,ValueError,RuntimeError,zipfile.BadZipFile,tarfile.TarError,EOFError): self.gap('圧縮内部未検査: '+name)


def main():
    root=Path(__file__).resolve().parents[1]
    with warnings.catch_warnings():
        warnings.simplefilter('error',getpass.GetPassWarning)
        address=getpass.getpass('非公開にするメールアドレス（入力非表示・保存なし）: ').strip().encode()
    if not re.fullmatch(rb'[^\s@]+@[^\s@]+\.[^\s@]+',address):
        print('メール形式を確認してください。');return 2
    a=Audit(address)
    for p in sorted(root.rglob('*')):
        n=p.relative_to(root).as_posix()
        if any(x in ('.git','__pycache__','node_modules') for x in p.relative_to(root).parts):continue
        if p.is_symlink():a.gap('シンボリックリンク: '+n);continue
        if p.is_file():
            if p.stat().st_size>LIMIT:a.gap('容量上限: '+n);continue
            try:a.scan(n,p.read_bytes())
            except OSError:a.gap('読取不可: '+n)
    # Report counts only; no values or filenames are printed.
    print('検査対象数:',a.count,'圧縮ファイル数:',a.archives,'検出候補:',len(set(a.hits)),'未検査・制約:',len(set(a.gaps)))
    print('非公開メール一致候補:',sum(k=='非公開メール一致' for k,n in set(a.hits)))
    print('Git履歴・GitHub側のログ・成果物は別途確認。公開許可は出していません。')
    return int(bool(a.hits or a.gaps))
if __name__=='__main__':sys.exit(main())
