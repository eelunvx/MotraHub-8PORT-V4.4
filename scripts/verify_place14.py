import pcbnew, math, json
from collections import Counter, defaultdict
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
tracks=[t for t in b.GetTracks() if t.GetClass()=='PCB_TRACK']
vias=[t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']
print('tracks',len(tracks),'vias',len(vias),'GND_vias',sum(1 for v in vias if v.GetNetname()=='GND'))
print('Q4 20V neck tracks:')
for t in tracks:
    if t.GetNetname()=='20V_BUS' and t.GetLayer()==pcbnew.F_Cu:
        sx,sy,ex,ey=t.GetStart().x/1e6,t.GetStart().y/1e6,t.GetEnd().x/1e6,t.GetEnd().y/1e6
        if min(sx,ex)>136 and max(sx,ex)<139 and min(sy,ey)>73 and max(sy,ey)<79:
            print(' ',round(sx,2),round(sy,2),'->',round(ex,2),round(ey,2),'w',round(t.GetWidth()/1e6,2))
rs=[]
for t in tracks:
    if t.GetNetname().startswith('P') and ('_TX_' in t.GetNetname() or '_RX_' in t.GetNetname()): rs.append(round(t.GetWidth()/1e6,3))
print('RS422 tracks',len(rs),'widths',Counter(rs))
L=defaultdict(float)
for t in tracks:
    if t.GetNetname() in ('USB_DP','USB_DM'):
        L[t.GetNetname()]+=math.hypot(t.GetEnd().x-t.GetStart().x,t.GetEnd().y-t.GetStart().y)/1e6
print('USB lengths', {k:round(v,4) for k,v in L.items()}, 'diff',round(L['USB_DP']-L['USB_DM'],4))
# cap distances
u=b.FindFootprintByReference('U1'); vdd=[(p.GetNumber(),p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in u.Pads() if p.GetNetname()=='3V3']
for ref in ['C36','C37','C38','C39','C40','C41','C42','C43','C44','C45']:
    fp=b.FindFootprintByReference(ref); best=None
    for pad in fp.Pads():
        if pad.GetNetname()!='3V3': continue
        q=pad.GetPosition(); x,y=q.x/1e6,q.y/1e6
        for pn,vx,vy in vdd:
            d=math.hypot(x-vx,y-vy)
            if best is None or d<best[0]: best=(round(d,2),pn)
    print(ref,best)
