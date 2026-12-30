import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u=b.FindFootprintByReference('U1')
for p in sorted(u.Pads(), key=lambda p:(p.GetPosition().y,p.GetPosition().x)):
    x=p.GetPosition().x/1e6; y=p.GetPosition().y/1e6
    if x<73 and 57<=y<=62.5:
        bb=p.GetBoundingBox(); print(p.GetNumber(),p.GetNetname(),(round(x,2),round(y,2)),'bbox',tuple(round(v/1e6,2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())))
print('tracks at U1 left:')
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition(); x,y=p.x/1e6,p.y/1e6
        if 68<x<74 and 57<y<62.5: print(' VIA',t.GetNetname(),round(x,3),round(y,3),t.GetWidth()/1e6,t.GetDrill()/1e6)
    else:
        s=t.GetStart();e=t.GetEnd(); x1,y1,x2,y2=s.x/1e6,s.y/1e6,e.x/1e6,e.y/1e6
        if min(x1,x2)<73.5 and max(x1,x2)>68 and min(y1,y2)<62.5 and max(y1,y2)>57:
            print(' TRK',t.GetNetname(),t.GetLayerName(),(round(x1,2),round(y1,2)),(round(x2,2),round(y2,2)),t.GetWidth()/1e6)
