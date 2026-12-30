import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u1=b.FindFootprintByReference('U1')
targets={}
for pad in u1.Pads():
    if pad.GetNetname()=='3V3':
        p=pad.GetPosition(); targets[pad.GetNumber()]=(p.x/1e6,p.y/1e6)
caprefs={'C36','C37','C38','C39','C40','C41','C42','C43','C44','C45'}
# obstacles: pads of other footprints + U1 pads; vias
pads=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox()
        pads.append((fp.GetReference(),pad.GetNetname(),bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6))
vias=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6,0.4))
def rect_overlap(a,b,cl=0.2):
    return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
def cap_ok(cx,cy,rot):
    # pads at +/-0.775 along y for rot 90/270, along x for 0/180; pad size .95x.95 approx
    if rot%180==90:
        r1=(cx-.475,cy-1.25,cx+.475,cy-.30); r2=(cx-.475,cy+.30,cx+.475,cy+1.25)
    else:
        r1=(cx-1.25,cy-.475,cx-.30,cy+.475); r2=(cx+.30,cy-.475,cx+1.25,cy+.475)
    for ref,net,l,t,r,bt in pads:
        if ref in caprefs: continue
        if rect_overlap(r1,(l,t,r,bt)) or rect_overlap(r2,(l,t,r,bt)): return False
    for net,x,y,rad in vias:
        for rr in (r1,r2):
            if rect_overlap(rr,(x-rad,y-rad,x+rad,y+rad),0.1): return False
    return True
for pn,(tx,ty) in targets.items():
    cands=[]
    for rot in (0,90,180,270):
        for ix in range(-16,17):
            for iy in range(-16,17):
                cx=round(tx+ix*0.25,2); cy=round(ty+iy*0.25,2)
                d=math.hypot(cx-tx,cy-ty)
                if d>4.0: continue
                if cap_ok(cx,cy,rot): cands.append((round(d,2),cx,cy,rot))
    cands.sort()
    print('pin',pn,'at',tx,ty,'n',len(cands),'best',cands[:10])
