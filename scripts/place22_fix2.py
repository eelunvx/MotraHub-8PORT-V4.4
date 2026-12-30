import pcbnew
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
        # remove direct DP bridge
        if n=='USB_DP' and L=='F.Cu' and near(min(y1,y2),58.95) and near(max(y1,y2),58.95) and min(x1,x2)>=13.3:
            rm.append(t); print('rm dp bridge',x1,y1,x2,y2); continue
        # remove leftover old DP serpentine leftovers
        if n=='USB_DP' and L=='F.Cu' and min(x1,x2)>=12.4 and max(x1,x2)<=15.7 and min(y1,y2)>=59.9 and max(y1,y2)<=60.4:
            rm.append(t); print('rm dp chain',x1,y1,x2,y2); continue
        # remove GND stub feeding U22.2 (test zone direct connection)
        if n=='GND' and L=='F.Cu' and ((near(min(y1,y2),58.0) and near(max(y1,y2),58.0) and min(x1,x2)>=14.4 and max(x1,x2)<=15.7) or
           (near(min(x1,x2),14.5) and near(max(x1,x2),14.5) and near(min(y1,y2),58.0) and near(max(y1,y2),59.6)) or
           (near(min(y1,y2),59.6) and near(max(y1,y2),59.6) and min(x1,x2)>=11.9 and max(x1,x2)<=14.6)):
            rm.append(t); print('rm gnd stub',x1,y1,x2,y2); continue
        # remove CC1 B tracks for reroute at x=8.0
        if n=='USB_CC1' and L=='B.Cu':
            rm.append(t); print('rm cc1 b',x1,y1,x2,y2); continue
        # remove bottom GND stub for reroute
        if n=='GND' and L=='F.Cu' and y1>60.8 and y2>60.8 and max(x1,x2)<9.0:
            rm.append(t); print('rm gnd bot',x1,y1,x2,y2); continue
    elif name=='PCB_VIA' and n=='GND':
        x,y=map(mm,(t.GetPosition().x,t.GetPosition().y))
        if near(x,12.0) and near(y,59.6):
            rm.append(t); print('rm gnd via',x,y); continue
print('removing',len(rm))
for t in rm: b.Remove(t)
# re-add CC1 B at x=8.0
chain('USB_CC1','B',[(9.2,56.55),(8.0,56.55),(8.0,64.0),(11.35,64.0)],0.2)
# re-add GND bottom stub to via8.8,62.5
addtr('GND',7.695,61.25,8.2,61.25,'F',0.25); addtr('GND',8.2,61.25,8.8,62.5,'F',0.25)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(P); print('saved fix2')
