"""Offline GitHub tree verification and exact line references, without importing target code."""
import argparse, hashlib, json, re, stat
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import quote

def check_age(published, now):
    t=datetime.fromisoformat(published.replace('Z','+00:00'))
    if t.tzinfo is None or now-t<timedelta(days=7):
        raise ValueError('publication time unknown or less than 168 hours ago')

def inventory(root, tree, prefix):
    if tree.get('truncated') is not False: raise ValueError('incomplete GitHub tree')
    if root.is_symlink() or not root.is_dir(): raise ValueError('unsafe root')
    expected={}
    for item in tree['tree']:
        path=item['path']
        if not path.startswith(prefix) or item['type']=='tree': continue
        if item['type']!='blob' or item['mode'] not in ('100644','100755'):
            raise ValueError('link or submodule: '+path)
        key=path[len(prefix):]
        if key in expected: raise ValueError('duplicate path')
        expected[key]=item['sha']
    if not expected: raise ValueError('empty selection')
    rows={}
    for p in sorted(root.rglob('*')):
        mode=p.lstat().st_mode
        if stat.S_ISDIR(mode):continue
        if not stat.S_ISREG(mode):raise ValueError('not a regular file: '+str(p))
        key=p.relative_to(root).as_posix()
        if key not in expected:raise ValueError('unexpected: '+key)
        data=p.read_bytes()
        digest=hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()
        if digest!=expected[key]:raise ValueError('mismatch: '+key)
        rows[key]=digest
    if rows!=expected:raise ValueError('missing: '+str(sorted(expected.keys()-rows.keys())[:5]))
    return rows

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('source',type=Path,help='trusted project JSON descriptor')
    cli.add_argument('--quote',nargs=3,metavar=('PATH','START','END'))
    a=cli.parse_args()
    base=a.source.resolve().parent
    cfg=json.loads(a.source.read_text())
    root=base/cfg['root']
    tree=json.loads((base/cfg['tree']).read_text())
    rev=cfg['revision']
    if not re.fullmatch('[a-f0-9]{40}',rev) or tree['sha']!=rev:raise ValueError('revision mismatch')
    prefix=cfg['prefix']
    rows=inventory(root,tree,prefix)
    url='https://github.com/'+cfg['repo']+'/blob/'+rev+'/'+quote(prefix)
    if a.quote:
        name,start,end=a.quote
        start,end=int(start),int(end)
        if name not in rows:cli.error('not an indexed path')
        lines=(root/name).read_text().splitlines()
        if not 1<=start<=end<=len(lines) or end-start>=20:cli.error('choose 1-20 lines in file')
        print(f'{url}{quote(name)}#L{start}-L{end}')
        for i in range(start,end+1):print(f'{i:4} | {lines[i-1]}')
        return
    counts=Counter(k.split('/')[0] for k in rows if '/' in k)
    short=[f'{prefix or cfg["repo"]}  ({len(rows)} files)']
    keys=sorted({k.partition('/')[0] for k in rows})
    for i,k in enumerate(keys):
        short.append(('└── ' if i==len(keys)-1 else '├── ')+k+(f'/  ({counts[k]})' if k in counts else ''))
    (base/'tree.txt').write_text('\n'.join(short)+'\n')
    (base/'files.json').write_text(json.dumps(dict(base=url,files=rows),ensure_ascii=False,indent=2)+'\n')
    print('\n'.join(short))

if __name__=='__main__':main()
