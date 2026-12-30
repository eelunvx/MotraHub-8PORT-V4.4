import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
fp0=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
def check(cx,cy,rot):
    fp=pcbnew.FOOTPRINT(fp0); fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
    boxes=[]
    for p in fp.Pads():
        bb=p.GetBoundingBox(); boxes.append((p.GetNumber(),(bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)))
    print('cand',cx,cy,rot,'pads',[(n,tuple(round(v,2) for v in r)) for n,r in boxes])
    for t in b.GetTracks():
        if t.GetLayer()!=pcbnew.F_Cu or t.GetClass()=='PCB_VIA': continue
        s=t.GetStart(); e=t.GetEnd(); p1=(s.x/1e6,s.y/1e6); p2=(e.x/1e6,e.y/1e6)
        # check close bbox
        if max(p1[0],p2[0])+0.5<cx-1.5 or min(p1[0],p2[0])-0.5>cx+1.5 or max(p1[1],p2[1])+0.5<cy-1.5 or min(p1[1],p2[1])-0.5>cy+1.5: continue
        print('  track',t.GetNetname(),round(t.GetWidth()/1e6,2),tuple(round(v,2) for v in p1),tuple(round(v,2) for v in p2),'layer',t.GetLayerName())
check(74.4,53.73,0)
check(87.08,56.8,90)
