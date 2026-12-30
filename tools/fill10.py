import pcbnew
p='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(p)
f=pcbnew.ZONE_FILLER(b)
f.Fill(b.Zones())
pcbnew.SaveBoard(p,b)
print('zones',len(b.Zones()))
