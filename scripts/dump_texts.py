import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
print('DRAWING TEXTS:')
for d in b.GetDrawings():
 if d.GetClass()=='PCB_TEXT':
  bb=d.GetBoundingBox(); p=d.GetPosition()
  print(repr(d.GetText()),'layer',b.GetLayerName(d.GetLayer()),'pos',round(pcbnew.ToMM(p.x),2),round(pcbnew.ToMM(p.y),2),'bbox',[round(pcbnew.ToMM(v),1) for v in (bb.GetX(),bb.GetY(),bb.GetWidth(),bb.GetHeight())],'size',round(pcbnew.ToMM(d.GetTextWidth()),2),'thick',round(pcbnew.ToMM(d.GetTextThickness()),3))
