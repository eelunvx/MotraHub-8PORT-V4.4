import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
# geometry helpers mm
def rect_dist(r, x, y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
def seg_rect_hit(p1,p2,r,cl):
    # expand rect by cl; sample closest distance seg to rect
    x1,y1=p1; x2,y2=p2
    # quick bbox reject
    if max(x1,x2)+cl < r[0] or min(x1,x2)-cl > r[2] or max(y1,y2)+cl < r[1] or min(y1,y2)-cl > r[3]: return False
    # segment-rect intersection: test endpoints inside expanded, or edge intersections, or min distance corners/edges
    n=20
    for i in range(n+1):
        t=i/n; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        if r[0]-cl<=x<=r[2]+cl and r[1]-cl<=y<=r[3]+cl: return True
    return False
def seg_seg_dist(a,b,c,d):
    # min distance between segments approx via sampling + endpoints
    def pt_seg(p,s1,s2):
        px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
        if dx==dy==0: return math.hypot(px-x1,py-y1)
        t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
        return math.hypot(px-(x1+t*dx), py-(y1+t*dy))
    return min(pt_seg(a,c,d),pt_seg(b,c,d),pt_seg(c,a,b),pt_seg(d,a,b))
pads=[]; vias=[]; segs=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox()
        pads.append((fp.GetReference(),pad.GetNetname(),round(bb.GetLeft()/1e6,3),round(bb.GetTop()/1e6,3),round(bb.GetRight()/1e6,3),round(bb.GetBottom()/1e6,3)))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6,0.6))
    else:
        if t.GetLayer()==pcbnew.F_Cu:
            s=t.GetStart(); e=t.GetEnd()
            segs.append((t.GetNetname(),(s.x/1e6,s.y/1e6),(e.x/1e6,e.y/1e6),0.6))
FP={}
for key,lib,name in [('0603','/work/lib/CTRL-8PORT.pretty','C_0603_1608Metric'),('0402','/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')]:
    FP[key]=pcbnew.FootprintLoad(lib,name)
def pad_boxes(fp, cx, cy, rot):
    tmp=pcbnew.FOOTPRINT(fp); tmp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); tmp.SetOrientationDegrees(rot)
    res=[]
    for p in tmp.Pads():
        bb=p.GetBoundingBox(); res.append((p.GetNumber(),tuple(round(v/1e6,3) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())),(p.GetPosition().x/1e6,p.GetPosition().y/1e6)))
    return res
def board_ok(r):
    return r[0]>=1.0 and r[1]>=1.0 and r[2]<=159.0 and r[3]<=129.0
def find_cap(fpkey, tx, ty, rmin=0.0, rmax=7.0, clearance=0.22, track_clear=0.18):
    best=[]
    step=0.2
    xs=[round(tx+i*step,2) for i in range(-int(rmax/step), int(rmax/step)+1)]
    ys=[round(ty+j*step,2) for j in range(-int(rmax/step), int(rmax/step)+1)]
    for rot in (0,90,180,270):
        for cx in xs:
            for cy in ys:
                d=math.hypot(cx-tx,cy-ty)
                if d<rmin or d>rmax: continue
                boxes=pad_boxes(FP[fpkey],cx,cy,rot)
                ok=True; minpad=1e9
                for num,r,pc in boxes:
                    if not board_ok(r): ok=False; break
                    for ref,net,l,t,rr,bt in pads:
                        if ref in (['U1'] if fpkey=='0402' else []): continue
                        # exclude existing same ref? none new
                        if not (r[2]+clearance<l or r[0]-clearance>rr or r[3]+clearance<t or r[1]-clearance>bt): ok=False; break
                    if not ok: break
                    for net,x,y,rad in vias:
                        if rect_dist(r,x,y)<rad+clearance*0.7: ok=False; break
                    if not ok: break
                    for net,p1,p2,w in segs:
                        if seg_rect_hit(p1,p2,r, w/2+track_clear): ok=False; break
                    if not ok: break
                    minpad=min(minpad,math.hypot(pc[0]-tx,pc[1]-ty))
                if ok: best.append((round(minpad,2),cx,cy,rot,d))
    best.sort(key=lambda z:(z[0],z[4]))
    return best
# targets: U2-U9 3V3 pins
print('=== transceiver targets ===')
for i,ref in enumerate(['U2','U3','U4','U5','U6','U7','U8','U9']):
    pass
for i,ref in enumerate(['U2','U3','U4','U5','U6','U7','U8','U9']):
    u=b.FindFootprintByReference(ref)
    p3=[p for p in u.Pads() if p.GetNetname()=='3V3'][0]
    cand=find_cap('0402',p3.GetPosition().x/1e6,p3.GetPosition().y/1e6,0.6,4.0,clearance=0.2,track_clear=0.16)
    print(ref,'pin',p3.GetNumber(),(p3.GetPosition().x/1e6,p3.GetPosition().y/1e6),'cands',cand[:4])
print('=== U1 targets ===')
u1=b.FindFootprintByReference('U1')
for pn in ['6','28','50','100']:
    p=[p for p in u1.Pads() if p.GetNumber()==pn][0]
    cand=find_cap('0402',p.GetPosition().x/1e6,p.GetPosition().y/1e6,0.8,3.0,clearance=0.2,track_clear=0.16)
    print('pin',pn,(p.GetPosition().x/1e6,p.GetPosition().y/1e6),'cands',cand[:4])
