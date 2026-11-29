#!/usr/bin/env python3
"""Read-only firmware guard for the exact DSDT analyzed in this case."""
import argparse
import hashlib
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('dsdt',type=Path);a=p.parse_args()
    b=a.dsdt.read_bytes()
    expected='e2cb1f6dff6f645c0020ba2ce6e875e7d3abe4e92e71c5514eb08e4256111107'
    patterns=['5F50533008700C00008400574649525B220BDC05700C0000C50057464952','5F50533308700C0000840057464952']
    ok=(len(b)==21619 and b[:4]==b'DSDT' and hashlib.sha256(b).hexdigest()==expected and all(b.count(bytes.fromhex(s))==1 for s in patterns))
    if not ok:raise SystemExit('STOP: firmware differs from the analyzed DSDT; do not reuse these GPIO patches blindly.')
    print('Exact DSDT guard passed; both rename patterns are unique. No files or firmware were changed.')

if __name__=='__main__':main()
