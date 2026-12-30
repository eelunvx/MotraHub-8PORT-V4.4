import pcbnew, math, json

b=pcbnew.LoadBoard('/work/audit/V44_place01.kicad_pcb')
def mm(v): return pcbnew.ToMM(v)
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def add_trk(net,x1,y1,x2,y2,w=0.2,layer=pcbnew.F_Cu):
    n=b.FindNet(net)
    if n is None: raise SystemExit('no net '+net)
    t=pcbnew.PCB_TRACK(b)
    t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(n)
    b.Add(t)
def poly(net,pts,w=0.2,layer=pcbnew.F_Cu):
    for a,c in zip(pts,pts[1:]): add_trk(net,a[0],a[1],c[0],c[1],w,layer)
def via(net,x,y,size=0.6,drill=0.3):
    n=b.FindNet(net)
    v=pcbnew.PCB_VIA(b)
    v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(size)); v.SetDrill(pcbnew.FromMM(drill))
    v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(n)
    b.Add(v); return v

# ---------------- crystal: all F.Cu, 0 signal vias ----------------
# U1 pin12 OSC_IN upper -> Y1 pad1 upper; U1 pin13 OSC_OUT lower -> Y1 pad2 lower
poly('OSC_IN',[(72.325,61.5),(70.2,61.5),(69.2,60.5),(67.0,60.5)],0.2)
poly('OSC_IN',[(67.0,60.5),(66.225,59.725),(66.225,58.3)],0.2)
poly('OSC_OUT',[(72.325,62.0),(70.8,62.0),(69.8,63.0),(67.0,63.0)],0.2)
poly('OSC_OUT',[(67.0,63.0),(66.225,63.775),(66.225,65.2)],0.2)
# C9 OSC_IN at y58.3, C10 OSC_OUT at y65.2; independent GND vias
poly('GND',[(67.775,58.3),(69.3,58.3)],0.2); via('GND',69.3,58.3)
poly('GND',[(67.775,65.2),(69.3,65.2)],0.2); via('GND',69.3,65.2)

# ---------------- USB-C J2 merge: 2 vias/line, B.Cu jump, order swap to match U22 rot180 ----------------
# DP: B6 (57.25) -> viaDP1 (8.7,56.4); A6 (58.25) -> viaDP2 (9.0,58.4); B connects; output from viaDP2
poly('USB_DP',[(1.255,57.25),(7.6,57.25),(8.4,56.4),(8.7,56.4)],0.2)
poly('USB_DP',[(1.255,58.25),(8.5,58.25),(9.0,58.4)],0.2)
via('USB_DP',8.7,56.4); via('USB_DP',9.0,58.4)
poly('USB_DP',[(8.7,56.4),(9.0,58.4)],0.2,pcbnew.B_Cu)
poly('USB_DP',[(9.0,58.4),(10.5,58.4),(10.5,58.95),(13.363,58.95)],0.2)
# DM: A7 (57.75) -> viaDM1 (9.6,57.4); B7 (58.75) -> viaDM2 (9.65,59.4); B connects; output from viaDM1
poly('USB_DM',[(1.255,57.75),(8.6,57.75),(9.6,57.4)],0.2)
poly('USB_DM',[(1.255,58.75),(8.3,58.75),(8.95,59.4),(9.65,59.4)],0.2)
via('USB_DM',9.6,57.4); via('USB_DM',9.65,59.4)
poly('USB_DM',[(9.6,57.4),(9.95,57.05),(13.363,57.05)],0.2)
poly('USB_DM',[(9.6,57.4),(9.65,59.4)],0.2,pcbnew.B_Cu)

# ---------------- U22 -> R17/R18 -> U1, all F.Cu ----------------
poly('USB_DP',[(15.637,58.95),(16.2,58.95),(17.75,57.4),(24.0,57.4),(25.066,58.466),(25.666,58.466),(26.732,57.4),(59.175,57.4)],0.2)
poly('USB_DM',[(15.637,57.05),(16.05,57.05),(16.2,56.9),(54.0,56.9),(55.3,55.6),(59.175,55.6)],0.2)
# R17 DP lower y57.4, R18 DM upper y55.6, rot180
poly('USB_DM_MCU',[(60.825,55.6),(61.5,55.6),(64.5,52.6),(78.0,52.6),(78.0,54.325)],0.2)
poly('USB_DP_MCU',[(60.825,57.4),(62.0,57.4),(66.3,53.1),(77.5,53.1),(77.5,54.325)],0.2)

# report lengths per net (F and B)
def net_length(name):
    L=0
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA': continue
        if t.GetNetname()==name: L+=mm(t.GetLength())
    return L
for nm in ['USB_DP','USB_DM','USB_DP_MCU','USB_DM_MCU','OSC_IN','OSC_OUT']:
    print(nm, round(net_length(nm),3))
b.Save('/work/audit/V44_place02.kicad_pcb')
print('saved V44_place02 tracks',len(b.GetTracks()))
