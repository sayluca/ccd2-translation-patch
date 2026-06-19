# -*- coding: utf-8 -*-
r"""
Create broad CJK font subsets, required only for non-Latin languages such as Chinese.

The script subsets Source Han Sans (Regular and Bold) to the full GB2312 set
(about 6763 characters), so that any common character can be displayed without a
missing glyph. Vertical metrics are aligned to the game's Exo2 font so that text
remains vertically centered.

Output: build/deng_sub.ttf (regular) and build/dengb_sub.ttf (bold). To use them,
unpack the CJK base .pak, replace each interface *.ufont with the file of the
matching weight, and repack (see MAINTAINER.md). The Chinese pak in this
repository was produced this way.

Requires fonttools (pip install fonttools), repak, the game installed (CCD2_PAKS),
and the Source Han Sans CN OTFs placed in tools/SHS/
(https://github.com/adobe-fonts/source-han-sans/releases).
"""
import os, glob, subprocess
from fontTools.ttLib import TTFont

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
BUILD = os.path.join(TOOLS, 'build')
SHS   = os.path.join(TOOLS, 'SHS')
REPAK = os.environ.get('CCD2_REPAK') or os.path.join(TOOLS, 'repak.exe')
GAME_PAKS = os.environ.get('CCD2_PAKS', '')
os.makedirs(BUILD, exist_ok=True)

# 1. char set = full GB2312 + CJK/Latin punctuation ranges
chars = set()
for hi in range(0xA1, 0xF8):
    for lo in range(0xA1, 0xFF):
        try: chars.add(bytes([hi, lo]).decode('gb2312'))
        except UnicodeDecodeError: pass
for c in '\r\n\t': chars.discard(c)
charsfile = os.path.join(BUILD, 'chars_broad.txt')
open(charsfile, 'w', encoding='utf-8').write(''.join(sorted(chars)))
print('GB2312 chars:', len(chars))
ranges = '0020-007E,00A0-00FF,2000-206F,3000-303F,FF00-FFEF,0400-04FF'

# 2. extract the game's Exo2 (for vertical-metric alignment)
exo_dir = os.path.join(BUILD, '_exo')
if not glob.glob(os.path.join(exo_dir, '**', 'Exo2.ufont'), recursive=True):
    if not GAME_PAKS: raise SystemExit('Set CCD2_PAKS to extract the game Exo2 font.')
    subprocess.run([REPAK, 'unpack', os.path.join(GAME_PAKS, 'pakchunk0-Windows.pak'),
                    '-i', 'CityCarDriving2/Content/Common/UI/Fonts/InterfaceFonts',
                    '-o', exo_dir, '-f'], check=True)
exo_reg  = glob.glob(os.path.join(exo_dir, '**', 'Exo2.ufont'), recursive=True)[0]
exo_bold = glob.glob(os.path.join(exo_dir, '**', 'Exo2-Bold.ufont'), recursive=True)[0]

# 3. subset + align metrics
jobs = [
 (glob.glob(SHS + r'/**/SourceHanSansCN-Regular.otf', recursive=True), os.path.join(BUILD, 'deng_sub.ttf'),  exo_reg),
 (glob.glob(SHS + r'/**/SourceHanSansCN-Bold.otf',    recursive=True), os.path.join(BUILD, 'dengb_sub.ttf'), exo_bold),
]
for srcs, out, exo in jobs:
    if not srcs: raise SystemExit('Put Source Han Sans CN OTFs in tools/SHS/ first.')
    subprocess.run(['python', '-m', 'fontTools.subset', srcs[0],
                    '--text-file=' + charsfile, '--unicodes=' + ranges,
                    '--output-file=' + out, '--recalc-bounds',
                    '--layout-features=*', '--name-IDs=*'], check=True)
    src = TTFont(exo); d = TTFont(out)
    r = d['head'].unitsPerEm / src['head'].unitsPerEm
    sh, dh, so, do = src['hhea'], d['hhea'], src['OS/2'], d['OS/2']
    dh.ascender = round(sh.ascender * r); dh.descender = round(sh.descender * r); dh.lineGap = round(sh.lineGap * r)
    do.sTypoAscender = round(so.sTypoAscender * r); do.sTypoDescender = round(so.sTypoDescender * r); do.sTypoLineGap = round(so.sTypoLineGap * r)
    do.fsSelection = (do.fsSelection & ~0x80) | (so.fsSelection & 0x80)
    d.save(out)
    print('  ->', os.path.basename(out), round(os.path.getsize(out) / 1024, 1), 'KB')
print('done. Use these to replace the UI *.ufont in a CJK base pak (see MAINTAINER.md).')
