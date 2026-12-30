import pcbnew, math
b=pcbnew.LoadBoard('/work/audit/V44_place04b.kicad_pcb')
ALLTR=list(b.GetTracks())
REMOVED=set()
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def mm(v): return v/1e6
F=pcbnew.F_Cu; B=pcbnew.B_Cu

def rem_tracks(net, ax,ay,bx,by, tol=0.08):
    n=0
    for t in ALLTR:
        if t.GetClass()=='PCB_VIA': continue
        if t.GetNetname()!=net: continue
        x1,y1,x2,y2=mm(t.GetStart().x),mm(t.GetStart().y),mm(t.GetEnd().x),mm(t.GetEnd().y)
        d1=(abs(x1-ax)<tol and abs(y1-ay)<tol and abs(x2-bx)<tol and abs(y2-by)<tol)
        d2=(abs(x1-bx)<tol and abs(y1-by)<tol and abs(x2-ax)<tol and abs(y2-ay)<tol)
        if (d1 or d2) and id(t) not in REMOVED:
            b.Remove(t); REMOVED.add(id(t)); n+=1
    print('rem_tracks',net,ax,ay,bx,by,'->',n)
def rem_via(net,x,y,tol=0.08):
    n=0
    for t in ALLTR:
        if t.GetClass()!='PCB_VIA': continue
        if t.GetNetname()!=net: continue
        if abs(mm(t.GetPosition().x)-x)<tol and abs(mm(t.GetPosition().y)-y)<tol and id(t) not in REMOVED:
            b.Remove(t); REMOVED.add(id(t)); n+=1
    print('rem_via',net,x,y,'->',n)
def add_trk(net,x1,y1,x2,y2,w,layer=F):
    n=b.FindNet(net)
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(n); b.Add(t); return t
def add_via(net,x,y,size=0.6,drill=0.3):
    n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(size)); v.SetDrill(pcbnew.FromMM(drill)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(n); b.Add(v); return v

# 1) U1 pin6 3V3 fanout moved inward (frees STATUS_LED pin7 left escape)
rem_tracks('3V3', 72.325,58.5, 71.075,58.5); rem_via('3V3',71.075,58.5)
add_trk('3V3',72.325,58.5, 73.9,58.5,0.25); add_via('3V3',73.9,58.5)
# 2) U1 GND pins 19/20 moved inward to a common via (frees U5_RX pin18)
rem_tracks('GND',72.325,65.0, 69.3,65.2); rem_tracks('GND',72.325,65.5, 71.075,65.0); rem_via('GND',71.075,65.0)
add_trk('GND',72.325,65.0, 73.9,65.25,0.25); add_trk('GND',72.325,65.5, 73.9,65.25,0.25); add_via('GND',73.9,65.25)
# 3) U1 bottom GND via (85.5,70.925) moved inward (frees U1_RX pin48 at x85.0)
rem_tracks('GND',85.5,69.675, 85.5,70.925); rem_via('GND',85.5,70.925)
add_trk('GND',85.5,69.675, 85.5,67.8,0.25); add_via('GND',85.5,67.8)
# 4) U1 top pin97 GND via moved deeper inward to let RESET_BTN pin98 enter body and via to B
rem_tracks('GND',74.5,54.325, 74.5,55.575); rem_via('GND',74.5,55.575)
add_trk('GND',74.5,54.325, 74.5,57.0,0.25); add_via('GND',74.5,57.0)
# RESET_BTN escape to B via inside U1 courtyard
add_trk('RESET_BTN',75.0,54.325, 75.0,55.7,0.2)
add_trk('RESET_BTN',75.0,55.7, 76.2,56.2,0.2)
add_trk('RESET_BTN',76.2,56.2, 76.2,57.2,0.2)
add_via('RESET_BTN',76.2,57.2)
# 5) R48 pad2 GND via moved below to free U14 pin5 P4_OVP right escape
rem_tracks('GND',35.675,101.0, 34.925,101.0); rem_via('GND',34.925,101.0)
add_trk('GND',35.675,101.0, 35.675,101.8,0.25)
add_trk('GND',35.675,101.8, 38.5,101.8,0.25)
add_via('GND',38.5,101.8)
# 6) EXT_SW: remove loop around U21 pin11 and C3/C4 old right path; reconnect pin10->C3.2, C3.2->C4.1 via B
for a in [(135.5,82.22,137.0,82.22),(137.0,82.22,138.2,83.42),(138.2,83.42,138.2,87.28),(138.2,87.28,136.5,87.28),
          (133.4,80.25,133.4,81.25),(132.44,80.25,133.4,80.25),(133.4,81.25,132.44,81.25),
          (133.4,81.25,134.9,81.25),(134.9,81.25,135.5,81.85),(135.5,81.85,135.5,82.22)]:
    rem_tracks('EXT_SW',*a)
# pin10 -> C3 pad2
add_trk('EXT_SW',132.4375,81.25, 134.3,81.25,0.25)
add_trk('EXT_SW',134.3,81.25, 135.5,82.225,0.25)
# EXT_CP pin11 -> C3 pad1 on F (passes under C90, around right of C3.2)
add_trk('EXT_CP',132.4375,80.75, 133.0,80.8,0.2)
add_trk('EXT_CP',133.0,80.8, 136.45,80.8,0.2)
add_trk('EXT_CP',136.45,80.8, 136.45,83.775,0.2)
add_trk('EXT_CP',136.45,83.775, 135.5,83.775,0.2)
# C3.2 -> via -> B -> via -> C4.1
add_trk('EXT_SW',135.5,82.225, 134.2,83.6,0.25)
add_via('EXT_SW',134.2,83.6)
add_via('EXT_SW',137.6,87.275)
add_trk('EXT_SW',136.5,87.275, 137.6,87.275,0.25)
pts=[(134.2,83.6),(134.2,84.2),(135.2,84.2),(137.6,86.6),(137.6,87.275)]
for i in range(len(pts)-1):
    x1,y1=pts[i]; x2,y2=pts[i+1]
    add_trk('EXT_SW',x1,y1,x2,y2,0.4,B)

# 7) clear U1 bottom signal escape corridor (pins 34-38): remove redundant 3V3 bar/via and dead GND branches
rem_tracks('3V3',75.72,72.4, 75.0,70.92)
rem_tracks('3V3',75.72,72.4, 79.72,72.4)
rem_via('3V3',78.72,72.4)
for a in [(77.28,72.4,79.58,74.5),(81.28,72.4,79.58,74.5),(73.28,72.4,73.28,71.4)]:
    rem_tracks('GND',*a)

# 8) relocate C43/C44/C45 decoupling caps out of U1 bottom signal escape corridor; reconnect each pad locally
rem_tracks('3V3',71.725,72.4,70.725,72.4)
rem_tracks('3V3',79.725,72.4,78.725,72.4)
rem_via('3V3',70.725,72.4)
rem_via('GND',73.275,71.4, tol=0.15)
def move_ref(ref,tx,ty):
    fp=b.FindFootprintByReference(ref)
    ps=[p for p in fp.Pads()]
    cx=sum(mm(p.GetPosition().x) for p in ps)/len(ps); cy=sum(mm(p.GetPosition().y) for p in ps)/len(ps)
    fp.SetPosition(V(pcbnew.ToMM(fp.GetPosition().x)+(tx-cx), pcbnew.ToMM(fp.GetPosition().y)+(ty-cy)))
    print('moved',ref,'pad centroid',round(cx,2),round(cy,2),'->',tx,ty)
move_ref('C43',68.0,80.0); move_ref('C44',72.0,80.0); move_ref('C45',76.0,80.0)
for ref,xp,y in (('C43',68.0,80.0),('C44',72.0,80.0),('C45',76.0,80.0)):
    x1=xp-0.775; x2=xp+0.775
    add_trk('3V3',x1,y, x1,y+1.5,0.25); add_via('3V3',x1,y+1.5)
    add_trk('GND',x2,y, x2,y+1.5,0.25); add_via('GND',x2,y+1.5)

# 9) reconnect R12 3V3 pull-up and R100 GND after decoupling relocation
rem_tracks('3V3',68.675,70.3,70.725,72.4)
add_trk('3V3',68.675,70.3, 68.9,72.2,0.25); add_via('3V3',68.9,72.2)
rem_tracks('GND',74.825,75.0,73.275,71.4)
add_trk('GND',74.825,75.0, 74.825,76.5,0.25); add_via('GND',74.825,76.5)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/audit/V44_place04c.kicad_pcb')
print('saved place04c')
