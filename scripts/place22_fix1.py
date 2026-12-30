import pcbnew
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'; ORIG='/work/audit/_place21_before_usb.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def net(name):
    n=b.FindNet(name); assert n is not None,name; return n
def addtr(nm,x1,y1,x2,y2,L,w=0.2):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(net(nm)); b.Add(t)
def addvia(nm,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(net(nm)); b.Add(v)
def chain(nm,L,pts,w):
    for a,c in zip(pts,pts[1:]):
        if abs(a[0]-c[0])>1e-6 or abs(a[1]-c[1])>1e-6: addtr(nm,a[0],a[1],c[0],c[1],L,w)
def near(a,b,t=0.02): return abs(a-b)<=t
# --- 1. remove old unfinished DP chain + tiny dangling stubs; keep right exit U22.1->16.2
rm=[]
for t in b.GetTracks():
    if t.GetClass()!='PCB_TRACK': continue
    n=t.GetNetname(); L=t.GetLayerName()
    x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
    if n=='USB_DP' and L=='F.Cu':
        # old serpentine chain 12.5..15.6 and its tie to U22.1
        if (near(x1,12.5) and near(y1,60.2)) or (near(x2,12.5) and near(y2,60.2)) or \
           (min(x1,x2)>=12.45 and max(x1,x2)<=14.55 and min(y1,y2)>=59.95 and max(y1,y2)<=60.25) or \
           (near(x1,15.6) and near(y1,59.2)) or (near(x2,15.6) and near(y2,59.2)):
            rm.append(t)
print('remove DP chain',len(rm))
# --- 2. remove old CC1 B tracks -> replan at x=8.5
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and t.GetNetname()=='USB_CC1' and t.GetLayerName()=='B.Cu':
        rm.append(t)
print('total rm',len(rm))
for t in rm: b.Remove(t)
# --- 3. re-add CC1 B at x=8.5
chain('USB_CC1','B',[(9.2,56.55),(8.5,56.55),(8.5,64.0),(11.35,64.0)],0.2)
# --- 4. U22 pass-through bridges on F.Cu (same as original concept, straight under body)
addtr('USB_DM',13.363,57.05,15.637,57.05,'F',0.18)
addtr('USB_DP',13.363,58.95,15.637,58.95,'F',0.18)
# --- 5. CHASSIS ring: replace right vertical with detour x=7.25 around two NPTH pegs
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_TRACK' and t.GetNetname()=='CHASSIS_GND' and t.GetLayerName()=='B.Cu':
        x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
        if near(x1,6.78) and near(x2,6.78) and {round(y1,2),round(y2,2)}=={53.68,62.32}:
            b.Remove(t)
# remove existing top-right vertical 6.78 48.5->53.68? keep; add ring detour
for seg in [((6.78,53.68),(7.25,53.68)),((7.25,53.68),(7.25,62.32)),((7.25,62.32),(6.78,62.32))]:
    addtr('CHASSIS_GND',seg[0][0],seg[0][1],seg[1][0],seg[1][1],'B',0.8)
# --- 6. restore all original CHASSIS_GND tracks except the old J2 shell ring (moved below). Avoid duplicates.
ob=pcbnew.LoadBoard(ORIG)
def key(L,x1,y1,x2,y2):
    a=(round(x1,2),round(y1,2)); c=(round(x2,2),round(y2,2)); a,c=(a,c) if a<=c else (c,a)
    return (L,a,c)
exclude={
 key('B.Cu',6.35,62.32,2.17,62.32),
 key('B.Cu',6.35,62.32,6.35,53.68),
 key('B.Cu',2.17,53.68,6.35,53.68),
 key('B.Cu',6.35,53.68,6.35,48.5),
}
have=set()
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and t.GetNetname()=='CHASSIS_GND':
        x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
        have.add(key(t.GetLayerName(),x1,y1,x2,y2))
added=0
for t in ob.GetTracks():
    if t.GetClass()!='PCB_TRACK' or t.GetNetname()!='CHASSIS_GND': continue
    L=t.GetLayerName(); x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y)); k=key(L,x1,y1,x2,y2)
    if k in exclude or k in have: continue
    w=mm(t.GetWidth()); addtr('CHASSIS_GND',x1,y1,x2,y2,'F' if L=='F.Cu' else 'B',w); have.add(k); added+=1
print('restored chassis tracks',added)
# --- 7. GND pads: explicit short stubs + stitching vias; disable zone thermal on J2 GND pads
fp=b.FindFootprintByReference('J2')
zgnd=[p for p in fp.Pads() if p.GetNetname()=='GND']
for p in zgnd:
    try: p.SetZoneConnection(pcbnew.ZONE_CONNECTION_NONE)
    except Exception as e: print('zoneconn err',e)
addtr('GND',7.695,54.75,8.5,54.75,'F',0.25); addtr('GND',8.5,54.75,9.0,54.4,'F',0.25); addvia('GND',9.0,54.4)
addtr('GND',7.695,61.25,8.5,61.25,'F',0.25); addtr('GND',8.5,61.25,8.8,62.5,'F',0.25); addvia('GND',8.8,62.5)
# --- 8. J2 silk: delete clipped lines; move ref to clear spot
for g in list(fp.GraphicalItems()):
    if g.GetClass()=='PCB_SHAPE' and g.GetLayerName()=='F.Silkscreen':
        fp.Remove(g)
fp.Reference().SetPosition(V(4.5,51.7))
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(P); print('done fix1')
