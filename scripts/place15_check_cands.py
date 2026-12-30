import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
fp0=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
def rect_dist(r,x,y):
    dx=max(r[0]-x,0,x-r[2]); dy=max(r[1]-y,0,y-r[3]); return math.hypot(dx,dy)
for cx,cy,rot in [(70.53,57.9,90),(86.2,71.67,90),(75.8,71.67,90),(89.47,55.0,90)]:
    fp=pcbnew.FOOTPRINT(fp0); fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
    boxes=[]
    for p in fp.Pads():
        bb=p.GetBoundingBox(); boxes.append((p.GetNumber(),(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6),(p.GetPosition().x/1e6,p.GetPosition().y/1e6)))
    print('=== cand',cx,cy,rot,'pads',[(n,tuple(round(v,2) for v in r)) for n,r,pc in boxes])
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA': continue
        if t.GetLayer()!=pcbnew.F_Cu: continue
        s=t.GetStart();e=t.GetEnd(); p1=(s.x/1e6,s.y/1e6);p2=(e.x/1e6,e.y/1e6);w=t.GetWidth()/1e6
        hit=False
        for n,r,pc in boxes:
            for i in range(31):
                tt=i/30; x=p1[0]+(p2[0]-p1[0])*tt; y=p1[1]+(p2[1]-p1[1])*tt
                if r[0]-w/2-0.18<=x<=r[2]+w/2+0.18 and r[1]-w/2-0.18<=y<=r[3]+w/2+0.18: hit=True;break
            if hit:break
        if hit: print('  track',t.GetNetname(),round(w,2),tuple(round(v,2) for v in p1),tuple(round(v,2) for v in p2))
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA':
            p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
            for n,r,pc in boxes:
                if rect_dist(r,x,y)<0.3+0.18: print('  via',t.GetNetname(),round(x,2),round(y,2))
