import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def addtr(net,x1,y1,x2,y2,L,w=0.2):
    n=b.FindNet(net); assert n is not None,net
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(n); b.Add(t)
def addvia(net,x,y):
    n=b.FindNet(net); assert n is not None,net
    v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(n); b.Add(v)
# USB_CC1: pad A5 -> F -> via(4.5,64) -> B y64 -> via(11.03,64)=existing stub tip
for seg in [(1.255,59.25,4.5,59.25,'F'),(4.5,59.25,4.5,64.0,'F'),(4.5,64.0,11.03,64.0,'B')]:
    addtr('USB_CC1',*seg)
addvia('USB_CC1',4.5,64.0); addvia('USB_CC1',11.03,64.0)
# USB_VBUS_SENSE pad A9/B4 y55.55 -> F around NPTH -> via(7.4,55.9) -> B -> via(12,58) on U22 stub
for seg in [(1.255,55.55,2.7,55.9,'F'),(2.7,55.9,7.4,55.9,'F'),(7.4,55.9,8.0,55.7,'B'),(8.0,55.7,12.0,55.7,'B'),(12.0,55.7,12.0,58.0,'B'),(11.95,58.0,12.0,58.0,'F')]:
    addtr('USB_VBUS_SENSE',*seg)
addvia('USB_VBUS_SENSE',7.4,55.9); addvia('USB_VBUS_SENSE',12.0,58.0)
# pad A4/B9 y60.45 -> F above NPTH -> down x5.2 -> via(5.2,63.3) -> B east/north -> via(12,58)
for seg in [(1.255,60.45,1.9,60.2,'F'),(1.9,60.2,5.2,60.2,'F'),(5.2,60.2,5.2,63.3,'F'),(5.2,63.3,10.5,63.3,'B'),(10.5,63.3,10.5,58.0,'B'),(10.5,58.0,12.0,58.0,'B')]:
    addtr('USB_VBUS_SENSE',*seg)
addvia('USB_VBUS_SENSE',5.2,63.3)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/MotraHub-8PORT-V4.4.kicad_pcb'); print('usb left routes added')
