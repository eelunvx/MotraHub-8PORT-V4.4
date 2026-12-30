import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def mm(v): return round(v/1e6,3)
def addtr(net,x1,y1,x2,y2,L,w=0.2):
    n=b.FindNet(net); t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(n); b.Add(t)
def addvia(net,x,y):
    n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(n); b.Add(v)
ALL=list(b.GetTracks())
old=[('USB_CC1','F',(1.255,59.25),(4.5,59.25)),('USB_CC1','F',(4.5,59.25),(4.5,64.0)),('USB_CC1','B',(4.5,64.0),(11.03,64.0)),
 ('USB_VBUS_SENSE','F',(1.255,55.55),(2.7,55.9)),('USB_VBUS_SENSE','F',(2.7,55.9),(7.4,55.9)),('USB_VBUS_SENSE','B',(7.4,55.9),(8.0,55.7)),
 ('USB_VBUS_SENSE','F',(1.9,60.2),(5.2,60.2)),('USB_VBUS_SENSE','F',(5.2,60.2),(5.2,63.3)),('USB_VBUS_SENSE','B',(5.2,63.3),(10.5,63.3))]
def same(a,b): return abs(a[0]-b[0])<0.006 and abs(a[1]-b[1])<0.006
for t in ALL:
    if isinstance(t,pcbnew.PCB_VIA):
        nm=t.GetNetname(); p=(mm(t.GetPosition().x),mm(t.GetPosition().y))
        if (nm=='USB_CC1' and same(p,(4.5,64.0))) or (nm=='USB_VBUS_SENSE' and (same(p,(7.4,55.9)) or same(p,(5.2,63.3)))):
            b.Remove(t); print('rm via',nm,p)
        continue
    nm=t.GetNetname(); L='F' if t.GetLayer()==pcbnew.F_Cu else 'B'
    a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
    for net,LL,q1,q2 in old:
        if nm==net and L==LL and ((same(a,q1) and same(c,q2)) or (same(a,q2) and same(c,q1))):
            b.Remove(t); print('rm tr',nm,L,a,c); break
# add revised CC1
for seg in [(1.255,59.25,4.7,59.25,'F'),(4.7,59.25,4.7,64.0,'F'),(4.7,64.0,11.03,64.0,'B')]: addtr('USB_CC1',*seg)
addvia('USB_CC1',4.7,64.0)
# add revised VBUS A9
for seg in [(1.255,55.55,2.7,55.85,'F'),(2.7,55.85,7.4,55.85,'F'),(7.4,55.85,8.0,55.7,'B')]: addtr('USB_VBUS_SENSE',*seg)
addvia('USB_VBUS_SENSE',7.4,55.85)
# add revised VBUS A4
for seg in [(1.9,60.2,4.0,60.2,'F'),(4.0,60.2,4.0,63.3,'F'),(4.0,63.3,10.5,63.3,'B')]: addtr('USB_VBUS_SENSE',*seg)
addvia('USB_VBUS_SENSE',4.0,63.3)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb'); print('fixed usb')
