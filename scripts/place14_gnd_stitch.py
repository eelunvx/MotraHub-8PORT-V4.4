import pcbnew, math, sys
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
MM=pcbnew.FromMM
def to_mm(v): return v/1e6
gnd=b.FindNet('GND')
# collect non-GND copper obstacles
obst_pads=[]; gnd_pads=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox()
        rec=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
        if pad.GetNetname()=='GND': gnd_pads.append(rec)
        else: obst_pads.append(rec)
obst_segs=[]; obst_vias=[]; gnd_vias=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK':
        if t.GetNetname()=='GND': continue
        obst_segs.append((t.GetStart().x/1e6,t.GetStart().y/1e6,t.GetEnd().x/1e6,t.GetEnd().y/1e6,t.GetWidth()/2e6))
    elif t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); rec=(t.GetNetname(),p.x/1e6,p.y/1e6,0.3)
        (gnd_vias if t.GetNetname()=='GND' else obst_vias).append(rec)
def rect_dist(px,py,l,t,r,bt):
    dx=max(l-px,0,px-r); dy=max(t-py,0,py-bt); return math.hypot(dx,dy)
def seg_dist(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    u=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+u*dx),py-(y1+u*dy))
def ok(x,y):
    if not (1.5<=x<=158.5 and 1.5<=y<=128.5): return False
    R=0.3
    # board edge clearance 0.5 + via radius
    if not (1.5<=x<=158.5 and 1.5<=y<=128.5): return False
    for l,t,r,bt in obst_pads:
        if rect_dist(x,y,l,t,r,bt) < R+0.75: return False
    # don't overlap GND pads/holes
    for l,t,r,bt in gnd_pads:
        if rect_dist(x,y,l,t,r,bt) < R+0.30: return False
    for net,vx,vy,rad in obst_vias:
        if math.hypot(x-vx,y-vy) < 0.95: return False
    for x1,y1,x2,y2,rad in obst_segs:
        if seg_dist(x,y,x1,y1,x2,y2) < R+rad+0.35: return False
    for net,vx,vy,rad in gnd_vias:
        if math.hypot(x-vx,y-vy) < 0.95: return False
    return True
# generate perimeter candidates at inset 2.4 and 4.5mm, spacing 4mm
cands=[]
for inset in (2.2,4.2):
    for x in [round(inset+i*4.0,2) for i in range(int((160-2*inset)/4)+1)]:
        cands += [(x,inset),(x,130-inset)]
    for y in [round(inset+i*4.0,2) for i in range(int((130-2*inset)/4)+1)]:
        cands += [(inset,y),(160-inset,y)]
# corners explicit
cands += [(3,3),(157,3),(3,127),(157,127)]
# dedupe and sort by perimeter-ish
seen=set(); ordered=[]
for x,y in cands:
    key=(round(x,1),round(y,1))
    if key in seen: continue
    seen.add(key); ordered.append((x,y))
ok_pts=[p for p in ordered if ok(*p)]
# thin to min spacing 3.2mm from each other
sel=[]
for x,y in ok_pts:
    if all(math.hypot(x-a,y-c)>=3.2 for a,c in sel):
        sel.append((x,y))
print('ok candidates',len(ok_pts),'selected',len(sel))
print(sel)
added=[]
for x,y in sel:
    via=pcbnew.PCB_VIA(b)
    via.SetViaType(pcbnew.VIATYPE_THROUGH)
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    via.SetPosition(pcbnew.VECTOR2I(MM(x),MM(y)))
    via.SetWidth(MM(0.6)); via.SetDrill(MM(0.3)); via.SetNet(gnd)
    b.Add(via); added.append((x,y))
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
pcbnew.SaveBoard(PCB,b)
print('added',len(added),'GND stitching vias; total vias',len([t for t in b.GetTracks() if t.GetClass()=='PCB_VIA']))
