import pcbnew, math, sys
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
MM=pcbnew.FromMM
U1=b.FindFootprintByReference('U1'); ub=U1.GetBoundingBox(); U1BB=(ub.GetLeft()/1e6,ub.GetTop()/1e6,ub.GetRight()/1e6,ub.GetBottom()/1e6)
def dist_rect(px,py,r):
    l,t,r2,bt=r; dx=max(l-px,0,px-r2); dy=max(t-py,0,py-bt); return math.hypot(dx,dy)
def seg_dist(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1
    if dx==0 and dy==0: return math.hypot(px-x1,py-y1)
    u=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/(dx*dx+dy*dy)))
    return math.hypot(px-(x1+u*dx),py-(y1+u*dy))
def find_via_spots(netname, padpos, extra_excl=()):
    tx,ty=padpos
    res=[]
    for ix in range(-12,13):
        for iy in range(-12,13):
            x=round(tx+ix*0.15,2); y=round(ty+iy*0.15,2)
            d=math.hypot(x-tx,y-ty)
            if d<0.55 or d>1.8: continue
            if not (0.9<=x<=159.1 and 0.9<=y<=129.1): continue
            if dist_rect(x,y,U1BB)<0.45: continue
            ok=True
            for fp in b.GetFootprints():
                for pad in fp.Pads():
                    if pad.GetNetname()==netname: continue
                    bb=pad.GetBoundingBox()
                    if dist_rect(x,y,(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)) < 0.3+0.55: ok=False; break
                if not ok: break
            if not ok: continue
            for t in b.GetTracks():
                if t.GetClass()=='PCB_TRACK':
                    if t.GetNetname()==netname: continue
                    if seg_dist(x,y,t.GetStart().x/1e6,t.GetStart().y/1e6,t.GetEnd().x/1e6,t.GetEnd().y/1e6) < 0.3+t.GetWidth()/2e6+0.25: ok=False; break
                elif t.GetClass()=='PCB_VIA':
                    if t.GetNetname()==netname: continue
                    p=t.GetPosition()
                    if math.hypot(x-p.x/1e6,y-p.y/1e6) < 0.9: ok=False; break
            if not ok: continue
            for ex,ey in extra_excl:
                if math.hypot(x-ex,y-ey)<0.9: ok=False; break
            if ok: res.append((round(d,2),x,y))
    res.sort(); return res
def move_cap(ref, newxy, rot):
    fp=b.FindFootprintByReference(ref); oldpads=[]
    for pad in fp.Pads():
        oldpads.append((pad.GetPosition().x,pad.GetPosition().y,pad.GetNetname()))
    old_m=(fp.GetPosition().x/1e6,fp.GetPosition().y/1e6)
    # find and remove tracks touching old pads on F.Cu
    rem=[]
    for t in list(b.GetTracks()):
        if t.GetClass()!='PCB_TRACK' or t.GetLayer()!=pcbnew.F_Cu: continue
        if t.GetNetname() not in ('3V3','GND'): continue
        s=(t.GetStart().x,t.GetStart().y); e=(t.GetEnd().x,t.GetEnd().y)
        touch=False
        for ox,oy,net in oldpads:
            if t.GetNetname()!=net: continue
            if math.hypot(s[0]-ox,s[1]-oy)<300000 or math.hypot(e[0]-ox,e[1]-oy)<300000:
                touch=True; break
        if touch and math.hypot(s[0]-e[0],s[1]-e[1])<3.5e6:
            rem.append(t)
    for t in rem: b.Remove(t)
    # remove old vias that were at stub far ends and now isolated
    old_far=[]
    for t in rem:
        s=t.GetStart(); e=t.GetEnd()
        for ox,oy,net in oldpads:
            if math.hypot(s.x-ox,s.y-oy)<300000: old_far.append((t.GetNetname(),e.x,e.y))
            elif math.hypot(e.x-ox,e.y-oy)<300000: old_far.append((t.GetNetname(),s.x,s.y))
    for net,fx,fy in old_far:
        # check via at this point
        v=None
        for t in list(b.GetTracks()):
            if t.GetClass()=='PCB_VIA' and t.GetNetname()==net:
                p=t.GetPosition()
                if math.hypot(p.x-fx,p.y-fy)<250000: v=t; break
        if v is None: continue
        vp=v.GetPosition(); connected=False
        for t in b.GetTracks():
            if t.GetClass()=='PCB_TRACK':
                for ep in (t.GetStart(),t.GetEnd()):
                    if math.hypot(ep.x-vp.x,ep.y-vp.y)<250000: connected=True
            elif t.GetClass()=='PCB_PAD' or t.GetClass()=='PAD': pass
        # pads on via? check footprints
        for f2 in b.GetFootprints():
            for pad in f2.Pads():
                if math.hypot(pad.GetPosition().x-vp.x,pad.GetPosition().y-vp.y)<250000:
                    bb=pad.GetBoundingBox()
                    if vp.x>=bb.GetLeft() and vp.x<=bb.GetRight() and vp.y>=bb.GetTop() and vp.y<=bb.GetBottom(): connected=True
        if not connected:
            print(ref,'remove isolated via',net,round(vp.x/1e6,2),round(vp.y/1e6,2)); b.Remove(v)
    # move footprint
    fp.SetPosition(pcbnew.VECTOR2I(MM(newxy[0]),MM(newxy[1])))
    fp.SetOrientationDegrees(rot)
    b.BuildConnectivity()
    # add for each pad a local via and track
    added_vias=[]
    for pad in fp.Pads():
        net=pad.GetNetname(); netobj=b.FindNet(net); pp=pad.GetPosition(); px,py=pp.x/1e6,pp.y/1e6
        spots=find_via_spots(net,(px,py),added_vias)
        print(ref,'pad',pad.GetNumber(),net,'at',round(px,2),round(py,2),'candidates',spots[:4])
        if not spots:
            print('!! NO VIA SPOT for',ref,pad.GetNumber()); continue
        d,vx,vy=spots[0]
        via=pcbnew.PCB_VIA(b); via.SetViaType(pcbnew.VIATYPE_THROUGH); via.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu)
        via.SetPosition(pcbnew.VECTOR2I(MM(vx),MM(vy))); via.SetWidth(MM(0.6)); via.SetDrill(MM(0.3)); via.SetNet(netobj); b.Add(via)
        tr=pcbnew.PCB_TRACK(b); tr.SetStart(pcbnew.VECTOR2I(MM(px),MM(py))); tr.SetEnd(pcbnew.VECTOR2I(MM(vx),MM(vy)))
        tr.SetWidth(MM(0.25)); tr.SetLayer(pcbnew.F_Cu); tr.SetNet(netobj); b.Add(tr)
        added_vias.append((vx,vy))
    print('moved',ref,old_m,'->',newxy,'rot',rot)
moves={
 'C37': ((73.0,51.73),90),
 'C40': ((90.27,54.2),0),
 'C44': ((75.8,72.08),0),
 'C45': ((83.4,71.67),180),
}
for r,(xy,rot) in moves.items(): move_cap(r,xy,rot)
print('SAVING...',flush=True)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); ok=pcbnew.SaveBoard(PCB,b); print('SAVE_RET',ok,flush=True)
