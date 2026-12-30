import pcbnew
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P)
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
v=pcbnew.PCB_VIA(b); v.SetPosition(V(65.1,64.1)); v.SetWidth(pcbnew.FromMM(0.6)); v.SetDrill(pcbnew.FromMM(0.3)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(b.FindNet('GND')); b.Add(v)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save(P); print('added GND via 65.1,64.1 and refilled')
