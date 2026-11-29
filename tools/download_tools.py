#!/usr/bin/env python3
"""Download pinned tool assets with TLS verification and mandatory SHA-256 checks."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.parse
import urllib.request

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('directory',type=Path);a=p.parse_args()
    a.directory.mkdir(parents=True,exist_ok=True)
    for x in json.loads(a.manifest.read_text(encoding='utf-8')):
        name=x['filename'];u=urllib.parse.urlparse(x['url'])
        if Path(name).name!=name or '\\' in name or u.scheme!='https':raise ValueError('Unsafe manifest item')
        target=a.directory/name
        if target.exists():
            if hashlib.sha256(target.read_bytes()).hexdigest()==x['sha256']:print('Verified cache:',name);continue
            raise ValueError('Existing file differs; inspect or move it before retrying: '+name)
        tmp=target.with_suffix(target.suffix+'.partial')
        if tmp.exists():raise ValueError('Partial download exists; inspect before retrying: '+name)
        req=urllib.request.Request(x['url'],headers={'User-Agent':'SER5-archive/1.0'})
        with urllib.request.urlopen(req,timeout=120) as r,tmp.open('xb') as f:
            while True:
                block=r.read(1024*1024)
                if not block:break
                f.write(block)
        if hashlib.sha256(tmp.read_bytes()).hexdigest()!=x['sha256'] or tmp.stat().st_size!=x['bytes']:
            raise ValueError('Hash/size mismatch; partial retained for inspection: '+name)
        tmp.rename(target);print('Downloaded and verified:',name)
    print('Nothing was executed or installed.')

if __name__=='__main__':main()
