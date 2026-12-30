import os, hashlib, zipfile
paths=[]
for f in ['MotraHub-8PORT-V4.4.kicad_pcb','MotraHub-8PORT-V4.4.kicad_sch','MotraHub-8PORT-V4.4.kicad_pro','MotraHub-8PORT-V4.4.kicad_prl','MotraHub-8PORT-V4.4.kicad_dru','MCU_CH32V307.kicad_sch','PORT_CH1_8.kicad_sch','PWR_INPUT_PD_MUX.kicad_sch','SYNC_IO.kicad_sch','USB_HS_DATA.kicad_sch','fp-lib-table','sym-lib-table','README.md']:
    paths.append(f)
for root in ['lib','reference/firmware_upstream']:
    for dp,dn,fn in os.walk(root):
        for f in sorted(fn): paths.append(os.path.join(dp,f))
for f in sorted(os.listdir('docs')):
    if f.startswith('V4.4') or f.startswith('V4.2'): paths.append('docs/'+f)
for f in sorted(os.listdir('output')):
    if not f.endswith('.zip'): paths.append('output/'+f)
for dp,dn,fn in os.walk('manufacturing/V44_place22'):
    for f in sorted(fn): paths.append(os.path.join(dp,f))
for f in ['V44_place22_drc.json','V44_place22_erc.json','V44_place22_full.json','V44_place22_zones.json','V44_place22_texts.json','V44_place22_manufacturing.json','V44_place22_parity.txt','V44_place22_sch.xml','V44_place22_full.png','V44_place22_j2_zoom.png','V44_place22_3d_j2_rot_crop.png','V44_place22_3d_top.png']:
    paths.append('audit/'+f)
for f in ['check_parity_v44.py','export_v44_geom_full.py','export_v44_texts.py','export_v44_zones.py','render_v44_place22.py','make_release_files_v44.py','make_package_v44_place22.py','audit_manufacturing_v44.py','place22_move_j2.py','place22_route_usb.py','place22_fix1.py','place22_fix2.py','place22_fix3.py','place22_fix4.py']:
    paths.append('scripts/'+f)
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
out='output/MotraHub-8PORT-V4.4_place22_release.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(paths):
        z.write(p,arcname='MotraHub-8PORT-V4.4/'+p)
print('files',len(paths),'zip',out,'bytes',os.path.getsize(out),'sha',sha(out))
