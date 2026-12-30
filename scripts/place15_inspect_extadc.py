import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
        if 73<x<78 and 70<y<75: print('VIA',t.GetNetname(),round(x,2),round(y,2))
    elif t.GetLayer()==pcbnew.F_Cu and t.GetNetname()!='EXT_ADC':
        s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=s.x/1e6,s.y/1e6,e.x/1e6,e.y/1e6
        if max(x1,x2)>72.5 and min(x1,x2)<77.5 and max(y1,y2)>70.5 and min(y1,y2)<75:
            print('TRK',t.GetNetname(),round(t.GetWidth()/1e6,2),tuple(round(v,2) for v in (x1,y1)),tuple(round(v,2) for v in (x2,y2)))
for fp in b.GetFootprints():
    if fp.GetReference()=='U1': continue
    bb=fp.GetBoundingBox()
    if bb.GetRight()/1e6>72.5 and bb.GetLeft()/1e6<77.5 and bb.GetBottom()/1e6>70.5 and bb.GetTop()/1e6<75:
        print('FP',fp.GetReference(),round(bb.GetLeft()/1e6,2),round(bb.GetTop()/1e6,2),round(bb.GetRight()/1e6,2),round(bb.GetBottom()/1e6,2))
