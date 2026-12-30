import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for ref in ['C36','C37','C38','C39','C40']:
    fp=b.FindFootprintByReference(ref); print(ref,'pos',round(fp.GetPosition().x/1e6,2),round(fp.GetPosition().y/1e6,2),'rot',fp.GetOrientationDegrees())
    for p in fp.Pads():
        bb=p.GetBoundingBox(); print('  pad',p.GetNumber(),p.GetNetname(),tuple(round(v/1e6,2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())))
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA': continue
    if t.GetLayer()!=pcbnew.F_Cu: continue
    if t.GetNetname() in ('3V3','GND'):
        s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=s.x/1e6,s.y/1e6,e.x/1e6,e.y/1e6
        if max(x1,x2)>68 and min(x1,x2)<80 and max(y1,y2)>48 and min(y1,y2)<56:
            print('TRK',t.GetNetname(),round(t.GetWidth()/1e6,2),tuple(round(v,2) for v in (x1,y1)),tuple(round(v,2) for v in (x2,y2)))
