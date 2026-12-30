import pcbnew, math
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
net=b.FindNet('USB_DM')
target=None
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetNetname()=='USB_DM' and tr.GetLayer()==pcbnew.F_Cu:
        s=(tr.GetStart().x/1e6,tr.GetStart().y/1e6); e=(tr.GetEnd().x/1e6,tr.GetEnd().y/1e6)
        if abs(s[0]-59.175)<0.05 and abs(s[1]-55.6)<0.05 and abs(e[0]-16.2)<0.05:
            target=tr; break
print('target',target is not None)
pts=[(16.2,56.9),(35.0,56.331),(35.25,55.249),(35.75,55.264),(36.0,56.301),(59.175,55.6)]
# remove target
b.Remove(target)
for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
    t=pcbnew.PCB_TRACK(b)
    t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1)))
    t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
    t.SetWidth(pcbnew.FromMM(0.18)); t.SetLayer(pcbnew.F_Cu); t.SetNet(net); b.Add(t)
# metrics
lengths={}
from collections import defaultdict
L=defaultdict(float)
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetNetname() in ('USB_DP','USB_DM'):
        L[tr.GetNetname()]+=math.hypot(tr.GetEnd().x-tr.GetStart().x,tr.GetEnd().y-tr.GetStart().y)/1e6
print('lengths',dict(L),'diff',L['USB_DP']-L['USB_DM'])
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); pcbnew.SaveBoard(PCB,b)
