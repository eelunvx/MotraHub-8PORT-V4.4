import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1])
refs=sys.argv[2:] if len(sys.argv)>2 else None
for fp in b.GetFootprints():
 r=fp.GetReference(); val=fp.GetValue()
 if refs and r not in refs: continue
 bb=fp.GetBoundingBox(False,False)
 p=fp.GetPosition()
 print(r,repr(val),'pos',round(pcbnew.ToMM(p.x),1),round(pcbnew.ToMM(p.y),1),'rot',fp.GetOrientationDegrees(),'silkbb',[round(pcbnew.ToMM(v),1) for v in (bb.GetX(),bb.GetY(),bb.GetWidth(),bb.GetHeight())])
