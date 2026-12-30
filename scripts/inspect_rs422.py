import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for ref in ['U2','U3','U4','U5','U6','U7','U8','U9']:
    fp=b.FindFootprintByReference(ref)
    if not fp: continue
    p=fp.GetPosition(); print(ref,round(p.x/1e6,1),round(p.y/1e6,1),fp.GetFPIDAsString())
# caps within 8mm of each transceiver
caps=[fp for fp in b.GetFootprints() if fp.GetReference().startswith('C')]
for ref in ['U2','U3','U4','U5','U6','U7','U8','U9']:
    fp=b.FindFootprintByReference(ref)
    if not fp: continue
    p=fp.GetPosition()
    near=[]
    for c in caps:
        q=c.GetPosition(); d=math.hypot(q.x/1e6-p.x/1e6,q.y/1e6-p.y/1e6)
        if d<9:
            nets=[pad.GetNetname() for pad in c.Pads()]
            if '3V3' in nets and 'GND' in nets: near.append((round(d,1),c.GetReference(),round(q.x/1e6,1),round(q.y/1e6,1)))
    print(ref,'3V3/GND caps',sorted(near)[:6])
# count RS422 B.Cu segments by net prefix
from collections import Counter
c=Counter()
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetLayer()==pcbnew.B_Cu and ('RS422' in tr.GetNetname() or tr.GetNetname().startswith('P') and ('TX' in tr.GetNetname() or 'RX' in tr.GetNetname())):
        c[tr.GetNetname()]+=1
print('B.Cu RS422 nets',len(c),'segments',sum(c.values()),c.most_common(12))
