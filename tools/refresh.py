# -*- coding: utf-8 -*-
r"""
Refresh the translation patches after a game update.

For each language (zh-Hans, es) the script:
  1. Reads the current localization from the game's main pak.
  2. Updates the editable CSV, keeping existing translations and adding any new
     strings, pre-filled with the English source for translation.
  3. Re-injects the template into the browser editor.
  4. Rebuilds the language's base .pak in place. It unpacks the current .pak to
     obtain the fonts and locmeta, replaces the text, and repacks.

Requirements:
  - Python 3.8 or later, and repak (https://github.com/trumank/repak).
    Place repak.exe in this tools/ folder, set CCD2_REPAK to its path, or make
    repak available on PATH.
  - An installed copy of the game. Set CCD2_PAKS to its Paks folder, for example:
      set CCD2_PAKS=C:\Program Files (x86)\Steam\steamapps\common\City Car Driving 2.0\CityCarDriving2\Content\Paks

Usage:
  python refresh.py --dry   # report what would change, without writing
  python refresh.py         # apply the changes
"""
import os, sys, csv, json, struct, subprocess, shutil, glob

try: sys.stdout.reconfigure(encoding='utf-8')
except Exception: pass

ROOT  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # repo root
TOOLS = os.path.join(ROOT, 'tools')
BUILD = os.path.join(TOOLS, 'build')                                  # scratch (gitignored)

def find_repak():
    env = os.environ.get('CCD2_REPAK')
    if env and os.path.exists(env): return env
    local = os.path.join(TOOLS, 'repak.exe')
    if os.path.exists(local): return local
    return 'repak'  # rely on PATH
REPAK = find_repak()

GAME_PAKS = os.environ.get('CCD2_PAKS', '')
PAK0 = os.path.join(GAME_PAKS, 'pakchunk0-Windows.pak') if GAME_PAKS else ''
LOC_INCLUDE = 'CityCarDriving2/Content/Localization/Game'

# language config
LANGS = [
 dict(name='zh-Hans', keyset='ru',
      folder=os.path.join(ROOT, 'zh-Hans'),
      pak='pakchunk999-Windows_P.pak',
      csv='翻译表.csv', editor='翻译编辑器.html'),
 dict(name='es', keyset='en',
      folder=os.path.join(ROOT, 'es'),
      pak='pakchunk999es-Windows_P.pak',
      csv='traduccion.csv', editor='editor_traduccion.html'),
]

# ---------- locres binary read ----------
def rd_i32(b,p): return struct.unpack('<i',b[p:p+4])[0],p+4
def rd_u32(b,p): return struct.unpack('<I',b[p:p+4])[0],p+4
def rd_i64(b,p): return struct.unpack('<q',b[p:p+8])[0],p+8
def rd_fstr(b,p):
    n,p=rd_i32(b,p)
    if   n<0: c=-n; s=b[p:p+2*c].decode('utf-16-le').rstrip('\x00'); p+=2*c
    elif n>0: s=b[p:p+n].decode('utf-8','replace').rstrip('\x00');  p+=n
    else:     s=''
    return s,p
def parse_locres(path):
    d=open(path,'rb').read(); p=17
    stroff,p=rd_i64(d,p); _,p=rd_u32(d,p); nsc,p=rd_u32(d,p)
    ent=[]
    for _ in range(nsc):
        nh,p=rd_u32(d,p); ns,p=rd_fstr(d,p); kc,p=rd_u32(d,p)
        for _ in range(kc):
            kh,p=rd_u32(d,p); k,p=rd_fstr(d,p); sh,p=rd_u32(d,p); idx,p=rd_i32(d,p)
            ent.append((nh,ns,kh,k,sh,idx))
    sp=stroff; sc,sp=rd_i32(d,sp); strs=[]
    for _ in range(sc):
        st,sp=rd_fstr(d,sp); _,sp=rd_i32(d,sp); strs.append(st)
    return ent,strs
def full_key(ns,k): return (ns+'/'+k) if ns else ('/'+k)

# ---------- locres binary write (matches the editor's JS buildLocres) ----------
MAGIC=bytes([0x0e,0x14,0x74,0x75,0x67,0x4a,0x03,0xfc,0x4a,0x15,0x90,0x9d,0xc3,0x37,0x7f,0x1b])
def w_u32(a,v): a+=struct.pack('<I',v & 0xFFFFFFFF)
def w_i32(a,v): a+=struct.pack('<i',v)
def w_fstr(a,s):
    if s=='': a+=struct.pack('<i',0); return
    if all(ord(c)<128 for c in s):
        a+=struct.pack('<i',len(s)+1); a+=s.encode('ascii'); a+=b'\x00'
    else:
        a+=struct.pack('<i',-(len(s)+1)); a+=s.encode('utf-16-le'); a+=b'\x00\x00'
def build_locres(template, tmap):
    order=[]; index={}; refc=[]
    def sid(s):
        if s not in index: index[s]=len(order); order.append(s); refc.append(0)
        i=index[s]; refc[i]+=1; return i
    body=bytearray()
    total=sum(len(ns[2]) for ns in template)
    w_u32(body,total); w_u32(body,len(template))
    for nh,ns,keys in template:
        w_u32(body,nh); w_fstr(body,ns); w_u32(body,len(keys))
        for kh,k,sh in keys:
            i=sid(tmap.get(full_key(ns,k),''))
            w_u32(body,kh); w_fstr(body,k); w_u32(body,sh); w_i32(body,i)
    out=bytearray(); out+=MAGIC; out.append(3)
    offpos=len(out); out+=b'\x00'*8
    out+=body
    stroff=len(out); w_i32(out,len(order))
    for i in range(len(order)): w_fstr(out,order[i]); w_i32(out,refc[i])
    out[offpos:offpos+8]=struct.pack('<q',stroff)
    return bytes(out)

# ---------- helpers ----------
def load_csv_targets(path):
    m={}
    if not os.path.exists(path): return m
    with open(path,encoding='utf-8-sig',newline='') as f:
        r=csv.reader(f); next(r,None)
        for row in r:
            if row and row[0]: m[row[0]]=row[2] if len(row)>2 else ''
    return m
def extract_loc():
    if not (GAME_PAKS and os.path.exists(PAK0)):
        sys.exit('找不到游戏大包。请设置环境变量 CCD2_PAKS 指向游戏 Paks 目录。\n'
                 'Game pak not found. Set CCD2_PAKS to the game Paks folder.')
    out=os.path.join(BUILD,'_loc'); os.makedirs(out,exist_ok=True)
    subprocess.run([REPAK,'unpack',PAK0,'-i',LOC_INCLUDE,'-o',out,'-f'],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    return os.path.join(out,'CityCarDriving2','Content','Localization','Game')
def locres_of(base, culture): return os.path.join(base, culture, 'Game.locres')

def build_template_and_rows(base, cfg):
    ks_ent, ks_str = parse_locres(locres_of(base, cfg['keyset']))
    en_ent, en_str = parse_locres(locres_of(base, 'en'))
    en_map = {full_key(ns,k): en_str[i] for nh,ns,kh,k,sh,i in en_ent}
    ks_map = {full_key(ns,k): ks_str[i] for nh,ns,kh,k,sh,i in ks_ent}
    template=[]; nsidx={}
    for nh,ns,kh,k,sh,i in ks_ent:
        if ns not in nsidx: nsidx[ns]=len(template); template.append([nh,ns,[]])
        template[nsidx[ns]][2].append([kh,k,sh])
    old=load_csv_targets(os.path.join(cfg['folder'], cfg['csv']))
    rows=[]; tmap={}; carried=0; newkeys=[]
    for nh,ns,kh,k,sh,i in ks_ent:
        full=full_key(ns,k); src=en_map.get(full,'')
        if full in old and str(old[full]).strip()!='':
            tgt=old[full]; carried+=1
        else:
            tgt=src if src else ks_map.get(full,''); newkeys.append(full)
        rows.append((full,src,tgt)); tmap[full]=tgt
    return template, rows, tmap, carried, newkeys

def write_csv(path, rows):
    with open(path,'w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['key','source','target'])
        for full,src,tgt in rows: w.writerow([full,src,tgt])
def inject_template(editor, template):
    line='const TEMPLATE = '+json.dumps(template,ensure_ascii=False,separators=(',',':'))+';'
    html=open(editor,'rb').read().decode('utf-8')
    nl='\r\n' if '\r\n' in html else '\n'
    parts=html.split(nl); done=False
    for i,l in enumerate(parts):
        if l.startswith('const TEMPLATE ='): parts[i]=line; done=True; break
    if not done: sys.exit('编辑器里找不到 const TEMPLATE 行: '+editor)
    open(editor,'wb').write(nl.join(parts).encode('utf-8'))
def rebuild_pak(cfg, tmap, template):
    pak=os.path.join(cfg['folder'], cfg['pak'])
    stage=os.path.join(BUILD, cfg['name']+'_stage')
    os.makedirs(stage,exist_ok=True)
    subprocess.run([REPAK,'unpack',pak,'-o',stage,'-f'],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    loc=None
    for p in glob.glob(os.path.join(stage,'**','Game.locres'),recursive=True):
        if (os.sep+cfg['name']+os.sep) in p: loc=p; break
    if not loc: sys.exit('解包后找不到 %s/Game.locres' % cfg['name'])
    open(loc,'wb').write(build_locres(template,tmap))
    tmp=os.path.join(BUILD, cfg['pak'])
    if os.path.exists(tmp): os.remove(tmp)
    subprocess.run([REPAK,'pack',stage,tmp,'--version','V11'],check=True,
                   stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    shutil.copy2(tmp, pak)
    return round(os.path.getsize(pak)/1024/1024,2)

# ---------- modes ----------
def dry():
    base=extract_loc()
    print('Dry run (no files written) / 演练(不写文件)')
    for cfg in LANGS:
        _,rows,_,carried,newkeys=build_template_and_rows(base, cfg)
        print('[%s] strings %d | kept %d | new to translate %d'
              % (cfg['name'],len(rows),carried,len(newkeys)))
        if newkeys: print('     new (first 5):', newkeys[:5])
def run():
    base=extract_loc()
    print('Refresh complete / 刷新完成')
    for cfg in LANGS:
        template,rows,tmap,carried,newkeys=build_template_and_rows(base, cfg)
        write_csv(os.path.join(cfg['folder'], cfg['csv']), rows)
        inject_template(os.path.join(cfg['folder'], cfg['editor']), template)
        mb=rebuild_pak(cfg, tmap, template)
        print('[%s] strings %d | kept %d | new %d | base pak %.2f MB rebuilt'
              % (cfg['name'],len(rows),carried,len(newkeys),mb))
        if newkeys:
            print('     %d new strings use the original as a placeholder; open the editor to translate' % len(newkeys))
    print('Copy the rebuilt .pak(s) into the game Paks to test. / 把重建的 .pak 复制进游戏 Paks 测试。')

if __name__=='__main__':
    os.makedirs(BUILD, exist_ok=True)
    if '--dry' in sys.argv[1:]: dry()
    else: run()
