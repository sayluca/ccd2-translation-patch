# -*- coding: utf-8 -*-
r"""
Compute the per-language pak constants (PHI and FDI) for a culture path.

These constants depend only on the path (Game/<culture>/Game.locres), not on the
translated text. Paste them into the LANGS entry in build_editors.py.

Usage:  python pak_constants.py <culture>      for example python pak_constants.py tr
Requires repak (tools/repak.exe, CCD2_REPAK, or on PATH).
"""
import os, sys, base64, struct, subprocess

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
BUILD = os.path.join(TOOLS, 'build')
REPAK = os.environ.get('CCD2_REPAK') or os.path.join(TOOLS, 'repak.exe')

culture = sys.argv[1] if len(sys.argv) > 1 else 'es'
stage = os.path.join(BUILD, '_const', culture)
dst   = os.path.join(stage, 'CityCarDriving2', 'Content', 'Localization', 'Game', culture)
os.makedirs(dst, exist_ok=True)
open(os.path.join(dst, 'Game.locres'), 'wb').write(b'\x00' * 16)  # content irrelevant; only the path matters

out = os.path.join(BUILD, '_const_%s.pak' % culture)
if os.path.exists(out): os.remove(out)
subprocess.run([REPAK, 'pack', stage, out, '--version', 'V11'], check=True)

pak = open(out, 'rb').read(); ft = pak[-221:]
assert struct.unpack('<I', ft[17:21])[0] == 0x5A6F12E1, 'footer magic mismatch'
idxoff = struct.unpack('<q', ft[25:33])[0]
PHI = pak[idxoff+126 : idxoff+146]
FDI = pak[idxoff+146 : len(pak)-221]
print('culture =', culture)
print('PHI hex =', PHI.hex())
print('FDI len =', len(FDI), '(zh-Hans=248, es=243)')
print('FDI b64 =', base64.b64encode(FDI).decode())
