import pcbnew, math
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
# set 1.7
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetNetname()=='20V_BUS' and tr.GetLayer()==pcbnew.F_Cu:
        w=tr.GetWidth()/1e6
        sx,sy,ex,ey=tr.GetStart().x/1e6,tr.GetStart().y/1e6,tr.GetEnd().x/1e6,tr.GetEnd().y/1e6
        if abs(w-1.8)<0.01 and min(sx,ex)>136 and max(sx,ex)<139 and min(sy,ey)>73 and max(sy,ey)<79:
            tr.SetWidth(pcbnew.FromMM(1.7))
# move EXT_HGATE via at 138.4,73.9 to 138.8,73.75 if exists
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_VIA' and tr.GetNetname()=='EXT_HGATE':
        p=tr.GetPosition(); x,y=p.x/1e6,p.y/1e6
        if abs(x-138.4)<0.1 and abs(y-73.9)<0.1:
            print('move via',x,y,'to 138.85 73.70')
            tr.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(138.85),pcbnew.FromMM(73.70)))
# print nearby EXT_HGATE tracks
for tr in b.GetTracks():
    if tr.GetNetname()=='EXT_HGATE':
        if tr.GetClass()=='PCB_TRACK':
            print('tr',tr.GetLayerName(),round(tr.GetStart().x/1e6,2),round(tr.GetStart().y/1e6,2),'->',round(tr.GetEnd().x/1e6,2),round(tr.GetEnd().y/1e6,2),'w',tr.GetWidth()/1e6)
        else: print('via',tr.GetPosition().x/1e6,tr.GetPosition().y/1e6)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); pcbnew.SaveBoard(PCB,b)
