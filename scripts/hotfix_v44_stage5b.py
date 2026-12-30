import pcbnew, sys
IN='/work/MotraHub-8PORT-V4.4.kicad_pcb'; OUT=IN
b=pcbnew.LoadBoard(IN)
ALLTR=list(b.GetTracks())
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def mm(v): return round(v/1e6,4)
def same(a,b,tol=0.003):
    return (abs(a[0]-b[0])<tol and abs(a[1]-b[1])<tol)
def del_seg(net,L,x1,y1,x2,y2):
    n=0
    for t in ALLTR:
        if getattr(t,'_removed',False): continue
        if isinstance(t,pcbnew.PCB_VIA): continue
        if t.GetNetname()!=net: continue
        if t.GetLayer()!=(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu): continue
        a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
        if (same(a,(x1,y1)) and same(c,(x2,y2))) or (same(a,(x2,y2)) and same(c,(x1,y1))):
            b.Remove(t); t._removed=True; n+=1
    print('del',net,L,(x1,y1),(x2,y2),'->',n)
    return n
def add_seg(net,L,x1,y1,x2,y2,w=0.2):
    n=b.FindNet(net); assert n is not None,net
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w))
    t.SetLayer(pcbnew.F_Cu if L=='F' else pcbnew.B_Cu); t.SetNet(n); b.Add(t)
# --- U21 EXT_HGATE: shorten horizontal to x=133.2 so it stays clear of 20V_BUS via (133.9,82.6) ---
del_seg('EXT_HGATE','F',132.4375,82.25,133.425,82.25)
del_seg('EXT_HGATE','F',133.425,82.25,133.2,82.4)
add_seg('EXT_HGATE','F',132.4375,82.25,133.2,82.25)
add_seg('EXT_HGATE','F',133.2,82.25,133.2,82.4)
# --- U21 EXT_GATE: approach pad1 along y=80.1, clear of EXT_VBUS_FUSED 0.5mm bar top corner ---
del_seg('EXT_GATE','F',129.5625,80.25,128.475,80.25)
del_seg('EXT_GATE','F',128.2,80.2,128.475,80.25)
del_seg('EXT_GATE','F',127.9,79.9,128.2,80.2)
del_seg('EXT_GATE','F',127.8,79.9,127.9,79.9)
add_seg('EXT_GATE','F',127.8,79.9,128.0,80.1)
add_seg('EXT_GATE','F',128.0,80.1,129.3,80.1)
add_seg('EXT_GATE','F',129.3,80.1,129.5625,80.25)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save(OUT); print('saved')
