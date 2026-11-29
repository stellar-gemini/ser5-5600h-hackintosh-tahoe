#!/usr/bin/env python3
"""Offline structural checks for this SER5 archive. Does not prove boot compatibility."""
import argparse
from pathlib import Path, PurePosixPath
import plistlib
import subprocess

def check(efi,ocvalidate=None):
    efi=Path(efi).resolve();c=plistlib.loads((efi/'OC/config.plist').read_bytes())
    def need(ok,msg):
        if not ok:raise ValueError(msg)
    def inside(base,rel):
        parts=PurePosixPath(rel).parts
        need(not PurePosixPath(rel).is_absolute() and '..' not in parts,'Unsafe configured path')
        p=(base/rel).resolve();need(p.is_relative_to(base.resolve()),'Path leaves EFI subtree');need(p.is_file(),'Missing '+rel)
    for f in ('BOOT/BOOTx64.efi','OC/OpenCore.efi'):inside(efi,f)
    active=[k for k in c['Kernel']['Add'] if k['Enabled']]
    names=[k['BundlePath'] for k in active]
    need(len(names)==len(set(names)),'Duplicate kext entries')
    need(('itlwm.kext' in names)!=('AirportItlwm.kext' in names),'Exactly one Wi-Fi driver must be enabled')
    need('DebugEnhancer.kext' not in names,'Daily profile contains DebugEnhancer')
    for k in active:
        inside(efi/'OC/Kexts',k['BundlePath']+'/'+k['PlistPath'])
        if k['ExecutablePath']:inside(efi/'OC/Kexts',k['BundlePath']+'/'+k['ExecutablePath'])
    for parent,child in [('Lilu.kext','NootedRed.kext'),('USBToolBox.kext','UTBMap.kext'),('Lilu.kext','AppleALC.kext')]:
        need(parent in names and child in names and names.index(parent)<names.index(child),'Missing dependency or wrong load order: '+child)
    for k in c['ACPI']['Add']:
        if k['Enabled']:inside(efi/'OC/ACPI',k['Path'])
    for d in c['UEFI']['Drivers']:
        if d['Enabled']:inside(efi/'OC/Drivers',d['Path'])
    need(any(k['Enabled'] and k['Path']=='SSDT-WLAN-PWR.aml' for k in c['ACPI']['Add']),'Missing WLAN companion SSDT')
    patches=[p for p in c['ACPI']['Patch'] if 'SER5 GPP4 only' in p.get('Comment','') and p['Enabled']]
    need(len(patches)==2,'Expected two exact GPP4 patches')
    expected=[bytes.fromhex(x) for x in ['5F50533008700C00008400574649525B220BDC05700C0000C50057464952','5F50533308700C0000840057464952']]
    for p,find,repl in zip(patches,expected,[b'XPW0',b'XPW3']):
        need(p['TableSignature']==b'DSDT' and p['TableLength']==21619 and p['Count']==1,'GPP4 table scope changed')
        need(p['OemTableId']==bytes.fromhex('41204D2049200000'),'GPP4 OEM Table ID changed')
        need(p['Find']==find and p['Replace']==repl+find[4:],'GPP4 byte pattern changed')
    cores=[p for p in c['Kernel']['Patch'] if 'cpuid_cores_per_package' in p['Comment'] and p['Enabled']]
    need([p['Replace'].hex().upper() for p in cores]==['B80600000000','BA0600000000','BA0600000090','BA06000000'],'CPU patches are not this machine\'s four 6-core values')
    need(c['Misc']['Debug']['Target']==0 and not c['Misc']['Debug']['SysReport'],'Daily profile still writes diagnostic logs')
    print('Structural checks passed. Firmware match and physical hardware still require separate verification.')
    g=c['PlatformInfo']['Generic']
    identity_ready=bool(g.get('SystemSerialNumber') and g.get('MLB') and g.get('SystemUUID') and any(g.get('ROM',b'')))
    print('Identity: '+('present; values not displayed' if identity_ready else 'SANITIZED / incomplete: personalize before boot'))
    if ocvalidate:
        r=subprocess.run([str(Path(ocvalidate).resolve()),str(efi/'OC/config.plist')],check=False)
        need(r.returncode==0,'ocvalidate reported errors')
    return identity_ready

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('efi',type=Path);p.add_argument('--ocvalidate',type=Path)
    a=p.parse_args();check(a.efi,a.ocvalidate)
