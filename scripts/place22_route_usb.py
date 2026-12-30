import pcbnew
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def net(name):
    n=b.FindNet(name); assert n is not None, name; return n
def pad(ref,num):
    fp=b.FindFootprintByReference(ref); assert fp, ref
    for p in fp.Pads():
        if p.GetNumber()==num: return p
    raise RuntimeError((ref,num))
def addtr(nm,x1,y1,x2,y2,L,w=0.2):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(net(nm)); b.Add(t)
def addvia(nm,x,y):
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(net(nm)); b.Add(v)
def chain(nm,L,pts,w):
    for a,c in zip(pts,pts[1:]):
        if abs(a[0]-c[0])>1e-6 or abs(a[1]-c[1])>1e-6: addtr(nm,a[0],a[1],c[0],c[1],L,w)
# pad centers
for r,n in [('J2','A5'),('J2','B5'),('J2','A4'),('J2','A9'),('J2','B7'),('J2','A7'),('J2','A6'),('J2','B6'),('R15','1'),('R16','1'),('U22','4'),('U22','5'),('U22','6')]:
    p=pad(r,n); print(r,n,round(mm(p.GetPosition().x),3),round(mm(p.GetPosition().y),3),p.GetNetname())
# CC1
vm1=(9.2,56.55); vm2=(11.35,64.0)
chain('USB_CC1','F',[(7.695,56.75),(8.55,56.75),vm1],0.2); addvia('USB_CC1',*vm1)
chain('USB_CC1','B',[vm1,(9.0,56.55),(9.0,64.0),vm2],0.2); addvia('USB_CC1',*vm2)
chain('USB_CC1','F',[vm2,(12.18,64.0)],0.2)
# CC2
chain('USB_CC2','F',[(7.695,59.75),(8.55,59.75),(8.75,59.85),(10.5,59.85),(10.5,66.0),(12.18,66.0)],0.2)
# VBUS
vt=(9.5,55.55); vv=(9.2,61.5); vw=(12.3,58.0)
chain('USB_VBUS_SENSE','F',[(7.695,55.55),vt],0.2); addvia('USB_VBUS_SENSE',*vt)
chain('USB_VBUS_SENSE','F',[(7.695,60.45),(8.5,60.45),(9.2,61.15),vv],0.2); addvia('USB_VBUS_SENSE',*vv)
chain('USB_VBUS_SENSE','B',[vt,(11.35,55.55),(11.35,61.5),(11.35,58.0),(12.3,58.0)],0.2)
chain('USB_VBUS_SENSE','B',[vv,(11.35,61.5)],0.2)
addvia('USB_VBUS_SENSE',*vw)
chain('USB_VBUS_SENSE','F',[vw,(13.36,58.0)],0.2)
# DM
va=(10.0,57.10); vc=(10.0,58.35)
chain('USB_DM','F',[(7.695,57.25),(8.55,57.25),va],0.18); addvia('USB_DM',*va)
chain('USB_DM','F',[(7.695,58.25),(8.55,58.25),vc],0.18); addvia('USB_DM',*vc)
chain('USB_DM','B',[va,vc],0.18)
chain('USB_DM','F',[va,(10.2,57.05),(13.36,57.05)],0.18)
# DP
vb=(10.6,57.75); vd=(10.6,59.10)
chain('USB_DP','F',[(7.695,57.75),vb],0.18); addvia('USB_DP',*vb)
chain('USB_DP','F',[(7.695,58.75),(8.55,58.75),vd],0.18); addvia('USB_DP',*vd)
chain('USB_DP','B',[vb,vd],0.18)
chain('USB_DP','F',[vd,(10.75,58.95),(13.36,58.95)],0.18)
# CHASSIS_GND new shell ring on B.Cu
ch=[(6.35,48.5),(6.78,48.5),(2.6,53.68),(2.6,62.32),(6.78,62.32),(6.78,53.68),(6.78,48.5)]
# draw explicit: trunk link, top, left, bottom, right
for seg in [((6.35,48.5),(6.78,48.5)),((6.78,48.5),(6.78,53.68)),((6.78,53.68),(2.6,53.68)),((2.6,53.68),(2.6,62.32)),((2.6,62.32),(6.78,62.32)),((6.78,62.32),(6.78,53.68))]:
    addtr('CHASSIS_GND',seg[0][0],seg[0][1],seg[1][0],seg[1][1],'B',0.8)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(P); print('saved routes')
