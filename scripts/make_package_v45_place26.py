import os, hashlib, zipfile
paths=[]
base=['MotraHub-8PORT-V4.4.kicad_pcb','MotraHub-8PORT-V4.4.kicad_sch','MotraHub-8PORT-V4.4.kicad_pro','MotraHub-8PORT-V4.4.kicad_prl','MotraHub-8PORT-V4.4.kicad_dru','MCU_CH32V307.kicad_sch','PORT_CH1_8.kicad_sch','PWR_INPUT_PD_MUX.kicad_sch','SYNC_IO.kicad_sch','USB_HS_DATA.kicad_sch','fp-lib-table','sym-lib-table','README.md','CHANGELOG.md']
paths+=base
for root in ['lib','reference/firmware_upstream','manufacturing/V45_place26']:
    for dp,dn,fn in os.walk(root):
        for f in sorted(fn): paths.append(os.path.join(dp,f))
for f in sorted(os.listdir('docs')):
    if f.startswith(('V4.4','V4.2','V4.5')): paths.append('docs/'+f)
for f in sorted(os.listdir('output')):
    if not f.endswith('.zip'): paths.append('output/'+f)
audit_keep=['V45_place26_drc.json','V45_place26_erc.json','V45_place26_full.json','V45_place26_manufacturing.json','V45_place26_parity.txt','V45_place26_sch.xml','V45_place26_texts.json','V45_place26_zones.json','V45_place26_full.png','V45_place26_j2_u22_zoom.png','V45_place26_j13_silk_zoom.png']
for f in audit_keep:
    if os.path.exists('audit/'+f): paths.append('audit/'+f)
for f in sorted(os.listdir('scripts')):
    if f.endswith('.py'): paths.append('scripts/'+f)
for f in sorted(os.listdir('tools')):
    if f.endswith('.sh') or f.endswith('.py'): paths.append('tools/'+f)
paths=sorted(set(paths))
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
for p in paths:
    if not os.path.exists(p): raise SystemExit('missing '+p)
open('MANIFEST-SHA256.txt','w').write('\n'.join(f'{sha(p)}  {p}' for p in paths)+'\n')
paths.append('MANIFEST-SHA256.txt')
out='output/MotraHub-8PORT-V4.5_place26_release.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for p in sorted(paths): z.write(p,arcname='MotraHub-8PORT-V4.5/'+p)
print('files',len(paths),'zip',out,'bytes',os.path.getsize(out),'sha',sha(out))
