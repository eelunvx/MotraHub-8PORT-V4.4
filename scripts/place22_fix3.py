import pcbnew, math
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def net(name): return b.FindNet(name)
def addtr(nm,x1,y1,x2,y2,L,w=0.2):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(net(nm)); b.Add(t)
def addvia(nm,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(net(nm)); b.Add(v)
def chain(nm,L,pts,w):
    for a,c in zip(pts,pts[1:]): addtr(nm,a[0],a[1],c[0],c[1],L,w)
def near(a,b,t=0.03): return abs(a-b)<=t
rm=[]
for t in b.GetTracks():
    n=t.GetNetname(); name=t.GetClass()
    if name=='PCB_TRACK':
        L=t.GetLayerName(); x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
        if n=='USB_CC1' and L=='B.Cu': rm.append(t); print('rm cc1',x1,y1,x2,y2)
        if n=='GND' and L=='F.Cu' and min(x1,x2)>=7.69 and max(x1,x2)<=8.9 and min(y1,y2)>=61.2 and max(y1,y2)<=62.6:
            rm.append(t); print('rm gnd stub',x1,y1,x2,y2)
    elif name=='PCB_VIA' and n=='GND':
        x,y=map(mm,(t.GetPosition().x,t.GetPosition().y))
        if near(x,8.8) and near(y,62.5): rm.append(t); print('rm gnd via',x,y)
for t in rm: b.Remove(t)
# CC1 B x=8.2
chain('USB_CC1','B',[(9.2,56.55),(8.2,56.55),(8.2,64.0),(11.35,64.0)],0.2)
# GND bottom stub to via 8.9,62.5
addvia('GND',8.9,62.5)
chain('GND','F',[(7.695,61.25),(8.2,61.25),(8.9,62.5)],0.25)
# restore U22.2 GND stub + via at 12.0,59.6
chain('GND','F',[(15.637,58.0),(14.5,58.0),(14.5,59.6),(12.0,59.6)],0.2)
addvia('GND',12.0,59.6)
# restore DP right exit U22.1 -> 16.2
addtr('USB_DP',15.637,58.95,16.2,58.95,'F',0.18)
# DP U pass-around under GND stub: branch at 11.25 on y58.95
chain('USB_DP','F',[(11.25,58.95),(11.25,60.4),(15.0,60.4),(15.0,58.95),(15.637,58.95)],0.18)
# compute USB lengths
netlen={}
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and t.GetNetname() in ('USB_DP','USB_DM'):
        x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
        netlen[t.GetNetname()]=netlen.get(t.GetNetname(),0)+math.hypot(x2-x1,y2-y1)
print('LEN', {k:round(v,3) for k,v in netlen.items()})
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(P); print('saved fix3')
