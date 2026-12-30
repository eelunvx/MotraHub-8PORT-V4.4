import csv, collections, re
V42BOM='../MotraHub-8PORT-V4.2/output/MotraHub-8PORT-V4.2-BOM.csv'
flat=list(csv.DictReader(open('output/BOM_flat_raw.csv',encoding='utf-8-sig')))
refs=[r for r in flat if r['Ref'].strip()]
v42=list(csv.DictReader(open(V42BOM,encoding='utf-8-sig')))
info={}
for r in v42:
    for ref in r['References'].split(','):
        info[ref.strip()]=r
rows=[]
for r in refs:
    ref=r['Ref']; old=info.get(ref)
    if old is None:
        fp=r['Footprint']
        if 'C_0402' in fp and r['Value']=='100nF/25V':
            desc='100nF 25V X7R 0402 MLCC（place16 全部 20 颗去耦；U1 C108–C111 由 0201 改 0402）'
            mpn='待采购确认'; lcsc=''; assy='SMT'; notes='place16；C100–C119 全部 0402；MPN/LCSC 下单前按 25V X7R 0402 核对'
        
        else:
            raise SystemExit('no V4.2 info for '+ref+' '+r['Value']+' '+fp)
    else:
        desc=old['Description']; mpn=old['MPN']; lcsc=old['LCSC']; assy=old['Assembly']; notes=old['Notes']
    if ref=='J2':
        desc='USB-C DEVICE DATA ONLY (HRO TYPE-C-31-M-12, 16P SMD + 4PTH shield)'
        assy='THT/手工焊'
        notes='USB-C DEVICE DATA ONLY；M-12/16P 数据口；16 SMD 信号脚+4 PTH 屏蔽脚；手工焊或选择性焊接；不进 SMT CPL/钢网'
    if ref=='SW3':
        notes='FLASH/BOOT 按键（原 V4.2 标 USER）'
    rows.append({'Ref':ref,'Value':r['Value'],'Footprint':r['Footprint'],'Qty':1,'DNP':'No','Assembly':assy,'MPN':mpn,'LCSC':lcsc,'Description':desc,'Notes':notes})
# flat enriched
cols=['Ref','Value','Footprint','Qty','DNP','Assembly','MPN','LCSC','Description','Notes']
with open('output/MotraHub-8PORT-V4.4-BOM-flat.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(rows)
def natkey(ref):
    m=re.match(r'([A-Za-z]+)(\d+)',ref)
    return (m.group(1),int(m.group(2))) if m else (ref,0)
# grouped BOM
groups=collections.OrderedDict()
for r in rows:
    key=(r['Value'],r['Footprint'],r['Description'],r['MPN'],r['LCSC'],r['Assembly'],r['Notes'])
    groups.setdefault(key,[]).append(r['Ref'])
bom=[]; item=1
for key,rs in groups.items():
    rs=sorted(rs,key=natkey)
    bom.append({'Item':item,'Quantity':len(rs),'References':','.join(rs),'Value':key[0],'Footprint':key[1],'Description':key[2],'MPN':key[3],'LCSC':key[4],'DNP':'No','Assembly':key[5],'Notes':key[6]}); item+=1
bomcols=['Item','Quantity','References','Value','Footprint','Description','MPN','LCSC','DNP','Assembly','Notes']
with open('output/MotraHub-8PORT-V4.4-BOM.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=bomcols); w.writeheader(); w.writerows(bom)
smt=[b for b in bom if b['Assembly']=='SMT']
with open('output/MotraHub-8PORT-V4.4-BOM-SMT.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=bomcols); w.writeheader(); w.writerows(smt)
tht=[b for b in bom if b['Assembly']!='SMT']
with open('output/MotraHub-8PORT-V4.4-THT_manual.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=bomcols); w.writeheader(); w.writerows(tht)
# CPL: filter SMT only, convert Y negative KiCad pos to board-coordinate positive Y-down, rename columns like V4.2
smt_refs={r['Ref'] for r in rows if r['Assembly']=='SMT'}
pos=list(csv.DictReader(open('output/CPL_raw_kiCad.csv',encoding='utf-8-sig')))
cpl=[]
for p in pos:
    ref=p['Ref']
    if ref not in smt_refs: continue
    cpl.append({'Designator':ref,'Val':p['Val'],'Package':p['Package'],'Mid X':f"{float(p['PosX']):.4f}",'Mid Y':f"{float(p['PosY'])*-1:.4f}",'Layer':'Top' if p['Side']=='top' else 'Bottom','Rotation':f"{float(p['Rot']):.2f}"})
cplcols=['Designator','Val','Package','Mid X','Mid Y','Layer','Rotation']
with open('output/MotraHub-8PORT-V4.4-CPL.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=cplcols); w.writeheader(); w.writerows(cpl)
print('flat',len(rows),'grouped',len(bom),'SMT groups',len(smt),'SMT refs',len(cpl),'THT refs',sum(len(b['References'].split(',')) for b in tht))
print('CPL excludes:',sorted(smt_refs-{p['Ref'] for p in pos}))
