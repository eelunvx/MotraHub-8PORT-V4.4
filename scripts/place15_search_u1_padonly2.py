import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
fp0=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
u1=b.FindFootprintByReference('U1'); ubb=u1.GetBoundingBox(); UB=(ubb.GetLeft()/1e6,ubb.GetTop()/1e6,ubb.GetRight()/1e6,ubb.GetBottom()/1e6)
print('U1 bbox',tuple(round(v,2) for v in UB))
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
pads=[];vias=[];segs=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox(); pads.append((fp.GetReference(),pad.GetNumber(),pad.GetNetname(),(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6))
    elif t.GetLayer()==pcbnew.F_Cu:
        s=t.GetStart();e=t.GetEnd();segs.append((t.GetNetname(),(s.x/1e6,s.y/1e6),(e.x/1e6,e.y/1e6),t.GetWidth()/1e6))
def ov(a,b,cl=0): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
for pn in ['11','21','22','75','100']:
    pin=next(p for p in u1.Pads() if p.GetNumber()==pn); tx,ty=pin.GetPosition().x/1e6,pin.GetPosition().y/1e6
    best=[]
    for rot in (0,90,180,270):
        for ix in range(-12,13):
            for iy in range(-12,13):
                cx=round(tx+ix*0.2,2); cy=round(ty+iy*0.2,2)
                fp=pcbnew.FOOTPRINT(fp0); fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
                boxes=[]
                ok=True
                for p in fp.Pads():
                    bb=p.GetBoundingBox(); r=(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6); boxes.append(r)
                    if ov(r,UB,0.1): ok=False;break  # outside U1 bbox
                    for ref,num,net,pr in pads:
                        if ov(r,pr,0.2): ok=False;break
                    if not ok: break
                    for net,x,y in vias:
                        if rect_dist(r,x,y)<0.3+0.15: ok=False;break
                    if not ok: break
                if not ok: continue
                # distance nearest pad center to pin
                ds=[]
                for p in fp.Pads():
                    ds.append(math.hypot(p.GetPosition().x/1e6-tx,p.GetPosition().y/1e6-ty))
                d=min(ds)
                if d>2.0 or d<0.7: continue
                # track blockers
                blk=[]
                for snet,p1,p2,w in segs:
                    if snet=='3V3' or snet=='GND': continue
                    hit=False
                    for r in boxes:
                        # sample segment points inside expanded
                        for i in range(21):
                            tt=i/20; x=p1[0]+(p2[0]-p1[0])*tt; y=p1[1]+(p2[1]-p1[1])*tt
                            if r[0]-w/2-0.18<=x<=r[2]+w/2+0.18 and r[1]-w/2-0.18<=y<=r[3]+w/2+0.18: hit=True;break
                        if hit: break
                    if hit: blk.append((snet,round(w,2),p1,p2))
                best.append((len(blk),round(d,2),cx,cy,rot,blk[:3]))
    best.sort(key=lambda z:(z[0],z[1]))
    print('pin',pn,(round(tx,2),round(ty,2)),'top:')
    for z in best[:6]: print('  ',z)
