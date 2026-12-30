import pcbnew
for fn in ('/work/audit/V44_place05g.kicad_pcb','/work/audit/V44_place06a.kicad_pcb'):
 b=pcbnew.LoadBoard(fn)
 print(fn,'zones',len(list(b.Zones())),'tracks',len(list(b.GetTracks())))
 for z in b.Zones():
  print(' zone net',z.GetNetname(),'layers',[l for l in (0,31,1,30) if z.IsOnLayer(l)],'filled',z.IsFilled(),'area',round(z.GetFilledArea()/1e12,1))
