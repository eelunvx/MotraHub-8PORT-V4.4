import xml.etree.ElementTree as ET, json, collections, sys
xmlp=sys.argv[1]; geom=sys.argv[2]
root=ET.parse(xmlp).getroot()
comps={}
for c in root.find('components'):
    ref=c.attrib['ref']
    comps[ref]=(c.findtext('value') or '', c.findtext('footprint') or '')
schnet=collections.defaultdict(dict)  # net -> (ref,pin)->pintype
netname={}
for n in root.find('nets'):
    nm=n.attrib['name']; netname[n.attrib['code']]=nm
    for node in n:
        schnet[nm][(node.attrib['ref'],node.attrib['pin'])]=node.attrib.get('pintype','')
G=json.load(open(geom))
pcbnet=collections.defaultdict(dict)
refs_pcb=set()
for p in G['pads']:
    ref=p.get('ref',''); num=str(p.get('num',''))
    if not ref: continue
    refs_pcb.add(ref)
    if p.get('attr')==3: continue  # NPTH mechanical
    nm=(p.get('net') or '').replace('{slash}','/')
    if nm:
        pcbnet[nm][(ref,num)]=p
# refs
print('SCH comps',len(comps),'PCB refs',len(refs_pcb))
print('missing refs in PCB:',sorted(set(comps)-refs_pcb))
extra=sorted(refs_pcb-set(comps)); print('extra refs in PCB (mounting holes expected):',extra)
assert set(extra)=={'H1','H2','H3','H4','FID1','FID2','FID3'}, extra
# connectivity compare
sch_pairs=set((k,nm) for nm,d in schnet.items() for k in d)
pcb_pairs=set((k,nm) for nm,d in pcbnet.items() for k in d)
only_sch=sorted(sch_pairs-pcb_pairs)
only_pcb=sorted(pcb_pairs-sch_pairs)
print('net nodes sch',len(sch_pairs),'pcb',len(pcb_pairs),'only_sch',len(only_sch),'only_pcb',len(only_pcb))
for x in only_sch[:30]: print('  ONLY_SCH',x)
for x in only_pcb[:30]: print('  ONLY_PCB',x)
# net node groups mismatch: same (ref,pin) with different net name
sp={k:nm for k,nm in sch_pairs}; pp={k:nm for k,nm in pcb_pairs}
mism=[(k,sp[k],pp[k]) for k in sorted(set(sp)&set(pp)) if sp[k]!=pp[k]]
print('same pin different net:',len(mism))
for x in mism[:30]: print('  MISMATCH',x)
# component footprint/value mismatch: footprint library id from pcb full json? compare refs only; values not in geom
# single-node nets and pin counts compare
print('net count sch',len(schnet),'pcb',len(pcbnet))
for nm in sorted(set(schnet)|set(pcbnet)):
    a=len(schnet.get(nm,{})); b=len(pcbnet.get(nm,{}))
    if a!=b:
        print('  NODECOUNT',nm,a,b)
