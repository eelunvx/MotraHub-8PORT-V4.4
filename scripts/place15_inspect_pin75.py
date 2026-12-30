import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': continue
    if t.GetLayer()!=pcbnew.F_Cu: continue
    s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=s.x/1e6,s.y/1e6,e.x/1e6,e.y/1e6
    if max(x1,x2)>87.5 and min(x1,x2)<92.5 and max(y1,y2)>52 and min(y1,y2)<58:
        print(t.GetNetname(),round(t.GetWidth()/1e6,2),tuple(round(v,2) for v in (x1,y1)),tuple(round(v,2) for v in (x2,y2)))
for fp in b.GetFootprints():
    bb=fp.GetBoundingBox()
    if bb.GetRight()/1e6>88.5 and bb.GetLeft()/1e6<92.5 and bb.GetBottom()/1e6>52 and bb.GetTop()/1e6<58:
        print('FP',fp.GetReference(),fp.GetValue(),round(bb.GetLeft()/1e6,2),round(bb.GetTop()/1e6,2),round(bb.GetRight()/1e6,2),round(bb.GetBottom()/1e6,2))
