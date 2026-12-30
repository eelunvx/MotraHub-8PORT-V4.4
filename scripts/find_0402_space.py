import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u1=b.FindFootprintByReference('U1'); ub=u1.GetBoundingBox(); U1=(ub.GetLeft()/1e6,ub.GetTop()/1e6,ub.GetRight()/1e6,ub.GetBottom()/1e6)
targets={p.GetNumber():(p.GetPosition().x/1e6,p.GetPosition().y/1e6) for p in u1.Pads() if p.GetNetname()=='3V3'}
pads=[]
for fp in b.GetFootprints():
    for pad in fp.Pads():
        bb=pad.GetBoundingBox(); pads.append((fp.GetReference(),pad.GetNetname(),bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6))
vias=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); vias.append((t.GetNetname(),p.x/1e6,p.y/1e6,0.4))
def ov(a,b,cl=0.2): return not (a[2]+cl<b[0] or a[0]-cl>b[2] or a[3]+cl<b[1] or a[1]-cl>b[3])
def pads_for(cx,cy,rot):
    # 0402: pad centers +/-0.48, pad 0.45x0.55 approx
    if rot%180==90: return (cx-.275,cy-.755,cx+.275,cy-.205),(cx-.275,cy+.205,cx+.275,cy+.755)
    return (cx-.755,cy-.275,cx-.205,cy+.275),(cx+.205,cy-.275,cx+.755,cy+.275)
def ok(cx,cy,rot):
    r1,r2=pads_for(cx,cy,rot); cap=(min(r1[0],r2[0]),min(r1[1],r2[1]),max(r1[2],r2[2]),max(r1[3],r2[3]))
    if not (cap[2]+.2<U1[0] or cap[0]-.2>U1[2] or cap[3]+.2<U1[1] or cap[1]-.2>U1[3]): return False
    for ref,net,l,t,r,bt in pads:
        if ov(r1,(l,t,r,bt),0.15) or ov(r2,(l,t,r,bt),0.15): return False
    for net,x,y,rad in vias:
        for rr in (r1,r2):
            if ov(rr,(x-rad,y-rad,x+rad,y+rad),0.05): return False
    return True
for pn,(tx,ty) in targets.items():
    best=[]
    for rot in (0,90,180,270):
        for ix in range(-20,21):
            for iy in range(-20,21):
                cx=round(tx+ix*0.2,2); cy=round(ty+iy*0.2,2)
                if not ok(cx,cy,rot): continue
                r1,r2=pads_for(cx,cy,rot)
                d=min(math.hypot((r1[0]+r1[2])/2-tx,(r1[1]+r1[3])/2-ty),math.hypot((r2[0]+r2[2])/2-tx,(r2[1]+r2[3])/2-ty))
                if d<2.5: best.append((round(d,2),cx,cy,rot))
    best.sort(); print('pin',pn,'at',tx,ty,'best',best[:8])
