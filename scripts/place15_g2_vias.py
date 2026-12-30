import pcbnew
BOARD='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(BOARD)
n3=b.FindNet('3V3'); ng=b.FindNet('GND')
pairs=[('P0',43.27,26.27,42.14,26.68),('P1',75.27,26.27,74.14,26.68),('P2',107.27,26.27,106.14,26.68),('P3',131.40,32.80,131.56,33.69),('P4',27.80,107.60,27.59,108.78),('P5',64.97,105.17,63.77,105.17),('P6',91.63,106.87,91.42,105.69),('P7',123.63,106.87,123.42,108.05)]
def addvia(x,y,net):
    for t in b.GetTracks():
        if t.GetClass()=='PCB_VIA' and t.GetNetname()==net.GetNetname() and abs(t.GetPosition().x/1e6-x)<1e-3 and abs(t.GetPosition().y/1e6-y)<1e-3: return False
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I_MM(x,y)); v.SetWidth(int(0.6e6)); v.SetDrill(int(0.3e6)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(net); b.Add(v); return True
for p,x3,y3,xg,yg in pairs:
    print(p,'3V3',x3,y3,addvia(x3,y3,n3),'GND',xg,yg,addvia(xg,yg,ng))
f=pcbnew.ZONE_FILLER(b); print('fill',f.Fill(b.Zones())); pcbnew.SaveBoard(BOARD,b); print('saved')
