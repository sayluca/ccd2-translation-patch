# -*- coding: utf-8 -*-
r"""
Generate the editable CSV and template for a new language from the game's English text.

Usage:  python make_lang_csv.py <culture> [keyset]
  culture : for example tr. Output is written to ../<culture>/traduccion.csv.
  keyset  : en (default; 1475 keys, matching English coverage) or ru (1549 keys, full set).

The target column is pre-filled with the English source. Translate that column,
then build the base pak and editor as described in MAINTAINER.md.
Requires the game installed (CCD2_PAKS) and repak.
"""
import os, sys, csv, json, subprocess

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
BUILD = os.path.join(TOOLS, 'build')
REPAK = os.environ.get('CCD2_REPAK') or os.path.join(TOOLS, 'repak.exe')
GAME_PAKS = os.environ.get('CCD2_PAKS', '')
sys.path.insert(0, TOOLS)
from refresh import parse_locres, full_key   # reuse the verified parser

culture = sys.argv[1] if len(sys.argv) > 1 else 'tr'
keyset  = sys.argv[2] if len(sys.argv) > 2 else 'en'

loc = os.path.join(BUILD, '_loc', 'CityCarDriving2', 'Content', 'Localization', 'Game')
if not os.path.exists(os.path.join(loc, 'en', 'Game.locres')):
    if not GAME_PAKS:
        sys.exit('Set CCD2_PAKS to the game Paks folder first.')
    out = os.path.join(BUILD, '_loc'); os.makedirs(out, exist_ok=True)
    subprocess.run([REPAK, 'unpack', os.path.join(GAME_PAKS, 'pakchunk0-Windows.pak'),
                    '-i', 'CityCarDriving2/Content/Localization/Game', '-o', out, '-f'], check=True)

en_ent, en_str = parse_locres(os.path.join(loc, 'en', 'Game.locres'))
ks_ent, ks_str = parse_locres(os.path.join(loc, keyset, 'Game.locres'))
en_map = {full_key(ns, k): en_str[i] for nh, ns, kh, k, sh, i in en_ent}

template = []; nsidx = {}
for nh, ns, kh, k, sh, i in ks_ent:
    if ns not in nsidx: nsidx[ns] = len(template); template.append([nh, ns, []])
    template[nsidx[ns]][2].append([kh, k, sh])

outdir = os.path.join(ROOT, culture); os.makedirs(outdir, exist_ok=True)
os.makedirs(BUILD, exist_ok=True)
json.dump(template, open(os.path.join(BUILD, culture + '_template.json'), 'w', encoding='utf-8'),
          ensure_ascii=False, separators=(',', ':'))
csvp = os.path.join(outdir, 'traduccion.csv')
with open(csvp, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['key', 'source', 'target'])
    for nh, ns, kh, k, sh, i in ks_ent:
        full = full_key(ns, k); en = en_map.get(full, '')
        w.writerow([full, en, en])   # pre-fill target with English; translate this column
print('wrote %s and %s_template.json (%d keys)' %
      (csvp, culture, sum(len(t[2]) for t in template)))
