# -*- coding: utf-8 -*-
r"""
Generate the per-language browser editors from a single source (editor_src.html).

Each editor shares one source and one set of binary writers; only the data differs:
the embedded TEMPLATE, the pak constants (PHI and FDI), the CSV and output .pak
names, and the default interface language. The interface itself is translatable in
the editor (English / 中文 / Español), defined in the I18N block of editor_src.html.

The template for a language is taken from build/<name>_template.json if present
(produced by make_lang_csv.py), otherwise it is extracted from the existing editor.

Usage:  python build_editors.py
To add a language: add its I18N block to editor_src.html, add an entry to LANGS
below (PHI and FDI come from pak_constants.py), and run this.
"""
import os

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, 'tools')
BUILD = os.path.join(TOOLS, 'build')
SRC   = os.path.join(TOOLS, 'editor_src.html')

ZH_FDI = ('BgAAAAIAAAAvAAAAAAARAAAAQ2l0eUNhckRyaXZpbmcyLwAAAAAAGQAAAENpdHlDYXJEcml2aW5n'
          'Mi9Db250ZW50LwAAAAAAJgAAAENpdHlDYXJEcml2aW5nMi9Db250ZW50L0xvY2FsaXphdGlvbi8A'
          'AAAAACsAAABDaXR5Q2FyRHJpdmluZzIvQ29udGVudC9Mb2NhbGl6YXRpb24vR2FtZS8AAAAAADMA'
          'AABDaXR5Q2FyRHJpdmluZzIvQ29udGVudC9Mb2NhbGl6YXRpb24vR2FtZS96aC1IYW5zLwABAAAA'
          'DAAAAEdhbWUubG9jcmVzAAAAAAA=')
ES_FDI = ('BgAAAAIAAAAvAAAAAAARAAAAQ2l0eUNhckRyaXZpbmcyLwAAAAAAGQAAAENpdHlDYXJEcml2aW5n'
          'Mi9Db250ZW50LwAAAAAAJgAAAENpdHlDYXJEcml2aW5nMi9Db250ZW50L0xvY2FsaXphdGlvbi8A'
          'AAAAACsAAABDaXR5Q2FyRHJpdmluZzIvQ29udGVudC9Mb2NhbGl6YXRpb24vR2FtZS8AAAAAAC4A'
          'AABDaXR5Q2FyRHJpdmluZzIvQ29udGVudC9Mb2NhbGl6YXRpb24vR2FtZS9lcy8AAQAAAAwAAABH'
          'YW1lLmxvY3JlcwAAAAAA')

LANGS = [
 dict(name='zh-Hans', default='zh', folder='zh-Hans', editor='翻译编辑器.html',
      phi='01000000a5e799d226c5d40b0000000000000000', fdi=ZH_FDI,
      csv='翻译表.csv', pak='pakchunk999zz-Windows_P.pak'),
 dict(name='es', default='es', folder='es', editor='editor_traduccion.html',
      phi='01000000d058b2069db694b80000000000000000', fdi=ES_FDI,
      csv='traduccion.csv', pak='pakchunk999eszz-Windows_P.pak'),
]

def get_template(L, out):
    j = os.path.join(BUILD, L['name'] + '_template.json')
    if os.path.exists(j):
        return open(j, encoding='utf-8').read().strip()
    if os.path.exists(out):
        for line in open(out, encoding='utf-8').read().split('\n'):
            if line.startswith('const TEMPLATE ='):
                return line[len('const TEMPLATE ='):].rstrip().rstrip(';').strip()
    raise SystemExit('no template for %s; run make_lang_csv.py %s first' % (L['name'], L['name']))

src = open(SRC, encoding='utf-8').read()
for L in LANGS:
    out = os.path.join(ROOT, L['folder'], L['editor'])
    tpl = get_template(L, out)
    html = (src.replace('__TEMPLATE__', tpl).replace('__PHI__', L['phi']).replace('__FDI__', L['fdi'])
               .replace('__CSVNAME__', L['csv']).replace('__PAKNAME__', L['pak'])
               .replace('__DEFAULTLANG__', L['default']))
    left = [p for p in ('__TEMPLATE__', '__PHI__', '__FDI__', '__CSVNAME__', '__PAKNAME__', '__DEFAULTLANG__') if p in html]
    if left:
        raise SystemExit('placeholders left: %s (%s)' % (left, out))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, 'w', encoding='utf-8', newline='').write(html)
    print('wrote %s (default=%s)' % (out, L['default']))
print('done')
