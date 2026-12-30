import pcbnew, math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
        if abs(x-74)<2.5 and abs(y-51.38)<2.5: print('VIA',t.GetNetname(),round(x,2),round(y,2))
    else:
        s=t.GetStart(); e=t.GetEnd(); x1,y1,x2,y2=s.x/1e6,s.y/1e6,e.x/1e6,e.y/1e6
        if max(x1,x2)>71 and min(x1,x2)<77 and max(y1,y2)>49 and min(y1,y2)<54:
            print('TRK',t.GetLayerName(),t.GetNetname(),round(t.GetWidth()/1e6,2),tuple(round(v,2) for v in (x1,y1)),tuple(round(v,2) for v in (x2,y2)))
