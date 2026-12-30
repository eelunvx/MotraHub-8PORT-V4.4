import pcbnew
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P)
ks=[z for z in b.Zones() if z.GetIsRuleArea()]
for z in ks: b.Remove(z)
print('removed rule areas',len(ks))
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save(P)
print('saved fix7')
