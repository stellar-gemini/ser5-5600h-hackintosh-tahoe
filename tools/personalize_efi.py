#!/usr/bin/env python3
"""Copy the owner's existing SMBIOS identity into an extracted EFI template."""
import argparse
import copy
from pathlib import Path
import plistlib
import uuid

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True,help='Your own working config.plist; not someone else\'s identity')
    p.add_argument('--target',type=Path,required=True,help='Extracted template config.plist, not a mounted live ESP')
    a=p.parse_args()
    if a.source.resolve()==a.target.resolve():p.error('Source and target must differ')
    src=plistlib.loads(a.source.read_bytes());dst=plistlib.loads(a.target.read_bytes())
    g=src['PlatformInfo']['Generic'];t=dst['PlatformInfo']['Generic']
    if g['SystemProductName']!=t['SystemProductName']:p.error('Model mismatch; review manually instead of copying blindly')
    if not g.get('MLB') or not g.get('SystemSerialNumber'):p.error('Source has an empty MLB or serial')
    try:
        if uuid.UUID(g['SystemUUID']).int==0:raise ValueError('zero UUID')
    except (KeyError,ValueError):p.error('Source UUID is missing or invalid')
    if not isinstance(g.get('ROM'),bytes) or len(g['ROM'])!=6 or not any(g['ROM']):p.error('Source ROM must be six nonzero-identity bytes')
    backup=a.target.with_name(a.target.name+'.before-personalize')
    if backup.exists():p.error('Backup already exists; inspect it before repeating')
    for k in ('MLB','SystemSerialNumber','SystemUUID','ROM'):t[k]=copy.deepcopy(g[k])
    # Do not copy the rest of the source configuration, saved networks or old drivers.
    backup.write_bytes(a.target.read_bytes())
    a.target.write_bytes(plistlib.dumps(dst,sort_keys=False))
    print('Own identity copied; source unchanged. Backup retained. No identity values printed.')
    print('Validate the full EFI, then test from a rescue USB before internal deployment.')

if __name__=='__main__':main()
