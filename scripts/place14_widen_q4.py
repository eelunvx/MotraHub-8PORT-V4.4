import pcbnew
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
n=0
for tr in b.GetTracks():
    if tr.GetClass()=='PCB_TRACK' and tr.GetNetname()=='20V_BUS' and tr.GetLayer()==pcbnew.F_Cu:
        w=tr.GetWidth()/1e6
        sx,sy,ex,ey=tr.GetStart().x/1e6,tr.GetStart().y/1e6,tr.GetEnd().x/1e6,tr.GetEnd().y/1e6
        if abs(w-1.3)<0.01 and min(sx,ex)>136 and max(sx,ex)<139 and min(sy,ey)>73 and max(sy,ey)<79:
            print('widen',sx,sy,'->',ex,ey,w,'to 1.8')
            tr.SetWidth(pcbnew.FromMM(1.8)); n+=1
print('changed',n)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
pcbnew.SaveBoard(PCB,b)
