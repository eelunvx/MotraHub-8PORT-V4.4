import os, hashlib, zipfile
paths=[]
for f in ['MotraHub-8PORT-V4.4.kicad_pcb','MotraHub-8PORT-V4.4.kicad_sch','MotraHub-8PORT-V4.4.kicad_pro','MotraHub-8PORT-V4.4.kicad_prl','MotraHub-8PORT-V4.4.kicad_dru','MCU_CH32V307.kicad_sch','PORT_CH1_8.kicad_sch','PWR_INPUT_PD_MUX.kicad_sch','SYNC_IO.kicad_sch','USB_HS_DATA.kicad_sch','fp-lib-table','sym-lib-table','README.md']:
    paths.append(f)
for dp,dn,fn in os.walk('lib'):
    for f in fn: paths.append(os.path.join(dp,f))
for dp,dn,fn in os.walk('reference/firmware_upstream'):
    for f in sorted(fn): paths.append(os.path.join(dp,f))
for f in sorted(os.listdir('docs')):
    if f.startswith('V4.4'): paths.append('docs/'+f)
for f in sorted(os.listdir('output')):
    if not f.endswith('.zip'): paths.append('output/'+f)
for dp,dn,fn in os.walk('manufacturing/V44_place10'):
    for f in sorted(fn): paths.append(os.path.join(dp,f))
for f in ['V44_place10_sch.net.xml','V44_place10_drc_root.json','V44_place10_erc.json','V44_place10_final_full.json','V44_place10_texts.json','V44_place10_components.json','V44_place10_full.png','V44_place10_u59_zoom.png','V44_place10_20v_zoom.png']:
    paths.append('audit/'+f)
for f in ['fix_v44_place10_engineering.py','check_parity_v44.py','make_testpoints_v44_place10.py','export_v44_geom_full.py','export_v44_texts.py','export_assembly10.py','render_v44_place10.py','make_package_v44.py']:
    paths.append('scripts/'+f if not f.startswith('export_assembly10') else 'tools/'+f)
paths=sorted(set(paths))
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
for p in paths:
    if not os.path.exists(p): raise SystemExit('missing '+p)
lines=[f'{sha(p)}  {p}' for p in paths]
open('MANIFEST-SHA256.txt','w').write('\n'.join(lines)+'\n')
paths.append('MANIFEST-SHA256.txt')
out='output/MotraHub-8PORT-V4.4_place10_release.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(paths):
        z.write(p,arcname='MotraHub-8PORT-V4.4/'+p)
print('files',len(paths),'zip',out,'bytes',os.path.getsize(out),'sha',sha(out))
