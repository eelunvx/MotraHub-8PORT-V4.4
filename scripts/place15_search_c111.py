import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
def pt_seg(p,s1,s2):
    px,py=p; x1,y1=s1; x2,y2=s2; dx=x2-x1; dy=y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def seg_seg(a,b,c,d):
    best=min(pt_seg(a,c,d),pt_seg(b,c,d),pt_seg(c,a,b),pt_seg(d,a,b))
    for i in range(1,10):
        t=i/10; p=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); best=min(best,pt_seg(p,c,d))
        p=(c[0]+(d[0]-c[0])*t,c[1]+(d[1]-c[1])*t); best=min(best,pt_seg(p,a,b))
    return best
def seg_rect(p1,p2,r,cl):
    x1,y1=p1; x2,y2=p2
    if max(x1,x2)+cl<r[0] or min(x1,x2)-cl>r[2] or max(y1,y2)+cl<r[1] or min(y1,y2)-cl>r[3]: return False
    for i in range(41):
        t=i/40; x=x1+(x2-x1)*t; y=y1+(y2-y1)*t
        if r[0]-cl<=x<=r[2]+cl and r[1]-cl<=y<=r[3]+cl: return True
    return False
def get_items():
    pads=[]; vias=[]; segs=[]
    for fp in b.GetFootprints():
        for pad in fp.Pads():
            bb=pad.GetBoundingBox(); pads.append((fp.GetReference(),pad.GetNumber(),pad.GetNetname(),(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6))
        else:
            s=t.GetStart(); e=t.GetEnd(); segs.append((t.GetNetname(),t.GetLayerName(),(s.x/1e6,s.y/1e6),(e.x/1e6,e.y/1e6),t.GetWidth()/1e6))
    return pads,vias,segs
def via_clear(x,y,net,exclude_refs=()):
    if not (1<=x<=159 and 1<=y<=129): return False
    pads,vias,segs=get_items(); rad=0.3
    for ref,num,pnet,r in pads:
        if ref in exclude_refs: continue
        if rect_dist(r,x,y)<rad+0.2: return False
    for vnet,vx,vy in vias:
        if vnet==net: continue
        if math.hypot(vx-x,vy-y)<0.8: return False
    for snet,layer,p1,p2,w in segs:
        if snet==net: continue
        if pt_seg((x,y),p1,p2)<rad+w/2+0.2: return False
    return True
def via_near(xy,net,ownref,maxr=1.3):
    for ir in range(8,int(maxr*10)+1):
        r=ir*0.1
        for ang in range(0,360,10):
            x=round(xy[0]+r*math.cos(math.radians(ang)),2); y=round(xy[1]+r*math.sin(math.radians(ang)),2)
            if via_clear(x,y,net,[ownref]): return (x,y)
    return None
fp0=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
u1=b.FindFootprintByReference('U1'); pin=next(p for p in u1.Pads() if p.GetNumber()=='100'); tx,ty=pin.GetPosition().x/1e6,pin.GetPosition().y/1e6
net3=b.FindNet('3V3'); netg=b.FindNet('GND')
res=[]
for rot in (0,90,180,270):
    for ix in range(-9,14):
        for iy in range(-12,12):
            cx=round(tx+0.8+ix*0.2,2); cy=round(ty+iy*0.2,2)
            # quick pad-only collision against original pads
            pads,vias,segs=get_items()
            fp=pcbnew.FOOTPRINT(fp0); fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
            boxes=[]
            ok=True
            for p in fp.Pads():
                bb=p.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6); boxes.append((p.GetNumber(),r))
                if not (r[0]>=2 and r[1]>=2 and r[2]<=158 and r[3]<=128): ok=False;break
                for ref,num,net,pr in pads:
                    if not (r[2]+0.2<pr[0] or r[0]-0.2>pr[2] or r[3]+0.2<pr[1] or r[1]-0.2>pr[3]): ok=False;break
                if not ok: break
                for net,vx,vy in vias:
                    if rect_dist(r,vx,vy)<0.3+0.18: ok=False;break
                if not ok: break
                for snet,layer,p1,p2,w in segs:
                    if layer=='F.Cu' and seg_rect(p1,p2,r,w/2+0.15): ok=False;break
                if not ok: break
            if not ok: continue
            fp.SetReference('C111');
            pads_sorted=sorted(fp.Pads(), key=lambda p: math.hypot(p.GetPosition().x/1e6-tx,p.GetPosition().y/1e6-ty))
            pads_sorted[0].SetNet(net3); pads_sorted[1].SetNet(netg)
            b.Add(fp); b.BuildListOfNets()
            xy3=(pads_sorted[0].GetPosition().x/1e6,pads_sorted[0].GetPosition().y/1e6)
            xyg=(pads_sorted[1].GetPosition().x/1e6,pads_sorted[1].GetPosition().y/1e6)
            v3=via_near(xy3,net3,'C111',1.2); vg=via_near(xyg,netg,'C111',1.2)
            b.Remove(fp)
            if v3 and vg:
                res.append((round(math.hypot(xy3[0]-tx,xy3[1]-ty),2),cx,cy,rot,xy3,xyg,v3,vg,round(math.hypot(xy3[0]-v3[0],xy3[1]-v3[1]),2),round(math.hypot(xyg[0]-vg[0],xyg[1]-vg[1]),2)))
res.sort()
print('found',len(res))
for r in res[:12]: print(r)
