import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u1=b.FindFootprintByReference('U1'); ub=u1.GetBoundingBox(); U1=(ub.GetLeft()/1e6,ub.GetTop()/1e6,ub.GetRight()/1e6,ub.GetBottom()/1e6)
targets={p.GetNumber():(p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in u1.Pads() if p.GetNetname()=='3V3'}
caprefs={'C36','C37','C38','C39','C40','C41','C42','C43','C44','C45'}
pads=[]; vias=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox(); pads.append((fp.GetReference(),pad.GetNetname(),bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6,0.4))
def ov(a,b,cl=0.2): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
def pads_for(cx,cy,rot):
    if rot%180==90: return (cx-.475,cy-1.25,cx+.475,cy-.30),(cx-.475,cy+.30,cx+.475,cy+1.25)
    return (cx-1.25,cy-.475,cx-.30,cy+.475),(cx+.30,cy-.475,cx+1.25,cy+.475)
def ok(cx,cy,rot):
    r1,r2=pads_for(cx,cy,rot)
    # overall cap bbox must clear U1 bbox by .25 and board edges
    cap=(min(r1[0],r2[0]),min(r1[1],r2[1]),max(r1[2],r2[2]),max(r1[3],r2[3]))
    if not (cap[2]+.25<U1[0] or cap[0]-.25>U1[2] or cap[3]+.25<U1[1] or cap[1]-.25>U1[3]): return False
    if cap[0]<0.8 or cap[2]>159.2 or cap[1]<0.8 or cap[3]>129.2: return False
    for ref,net,l,t,r,bt in pads:
        if ref in caprefs: continue
        if ov(r1,(l,t,r,bt)) or ov(r2,(l,t,r,bt)): return False
    for net,x,y,rad in vias:
        for rr in (r1,r2):
            if ov(rr,(x-rad,y-rad,x+rad,y+rad),0.1): return False
    return True
for pn,(tx,ty) in targets.items():
    best=[]
    for rot in (0,90,180,270):
        for ix in range(-24,25):
            for iy in range(-24,25):
                cx=round(tx+ix*0.2,2); cy=round(ty+iy*0.2,2)
                if not ok(cx,cy,rot): continue
                r1,r2=pads_for(cx,cy,rot)
                # nearest pad center distance to target (approx)
                d=min(math.hypot((r1[0]+r1[2])/2-tx,(r1[1]+r1[3])/2-ty),math.hypot((r2[0]+r2[2])/2-tx,(r2[1]+r2[3])/2-ty))
                if d<4.0: best.append((round(d,2),cx,cy,rot))
    best.sort(); print('pin',pn,'at',tx,ty,'best',best[:6])
