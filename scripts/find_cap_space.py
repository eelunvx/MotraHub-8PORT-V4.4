import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
# Target U1 VDD pads
u1=b.FindFootprintByReference('U1')
targets={}
for pad in u1.Pads():
    if pad.GetNetname()=='3V3':
        p=pad.GetPosition(); targets[pad.GetNumber()]=(p.x/1e6,p.y/1e6)
print('targets',targets)
# gather foreign obstacles on F.Cu: pads other than target caps, all vias, all F tracks
caprefs={'C36','C37','C38','C39','C40','C41','C42','C43','C44','C45'}
obs_pads=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        p=pad.GetPosition(); bb=pad.GetBoundingBox()
        obs_pads.append((fp.GetReference(),pad.GetNetname(),bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6))
obs_vias=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); obs_vias.append((t.GetNetname(),p.x/1e6,p.y/1e6,t.GetWidth()/2e6))
obs_tr=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_TRACK' and t.GetLayer()==pcbnew.F_Cu:
        obs_tr.append((t.GetNetname(),t.GetStart().x/1e6,t.GetStart().y/1e6,t.GetEnd().x/1e6,t.GetEnd().y/1e6,t.GetWidth()/2e6))
def segdist(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1
    if dx==dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
# candidate center, rot: pads along y if rot=90 (span 1.55), body approx 1.2 x 2.7; if rot=0 body 2.7x1.2
def free(cx,cy,rot):
    # body half extents
    hw,hh=(0.65,1.45) if rot%180==90 else (1.45,0.65)
    # body bbox must not collide other pads/ vias (foreign)
    for ref,net,l,t,r,bt in obs_pads:
        if ref in caprefs or ref=='U1': continue
        if not (cx+hw+0.2<l or cx-hw-0.2>r or cy+hh+0.2<t or cy-hh-0.2>bt): return False
    # via clearance from cap pads/body: require within 0.6 of body bbox (conservative 0.35)
    for net,x,y,rad in obs_vias:
        if not (cx+hw+0.1<x-rad or cx-hw-0.1>x+rad or cy+hh+0.1<y-rad or cy-hh-0.1>y+rad): return False
    # F.Cu tracks foreign clearance from body bbox 0.25
    for net,x1,y1,x2,y2,rad in obs_tr:
        # sample segment points
        n=max(1,int(math.hypot(x2-x1,y2-y1)/0.2))
        for i in range(n+1):
            px=x1+(x2-x1)*i/n; py=y1+(y2-y1)*i/n
            if not (cx+hw+0.25+rad<px or cx-hw-0.25-rad>px or cy+hh+0.25+rad<py or cy-hh-0.25-rad>py): return False
    return True
# search near each VDD pin within radius 0..3.5mm, prefer min distance to pin and U1 center
for pn,(tx,ty) in targets.items():
    cands=[]
    for rot in (0,90,180,270):
        for cx in [tx-3+i*0.25 for i in range(25)]:
            for cy in [ty-3+i*0.25 for i in range(25)]:
                # keep outside U1 body (71.5..88.5, 55..69)? U1 pads edges around 72..88,54..70
                if 71.5<cx<88.5 and 55.0<cy<69.0: continue
                d=math.hypot(cx-tx,cy-ty)
                if d>4.0: continue
                if free(cx,cy,rot): cands.append((round(d,2),round(cx,2),round(cy,2),rot))
    cands.sort()
    print('pin',pn,'at',tx,ty,'best',cands[:8])
