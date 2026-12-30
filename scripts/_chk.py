import pcbnew
b=pcbnew.LoadBoard('/work/audit/V44_place06a.kicad_pcb')
def mm(v): return round(v/1e6,3)
for t in b.GetTracks():
 if isinstance(t,pcbnew.PCB_TRACK) and t.GetNetname()=='P0_VCC':
  a=(mm(t.GetStart().x),mm(t.GetStart().y)); c=(mm(t.GetEnd().x),mm(t.GetEnd().y))
  if 34<a[0]<40 and 15<a[1]<28 or 34<c[0]<40 and 15<c[1]<28:
   print('tr',a,c,'w',mm(t.GetWidth()),'L',t.GetLayer(), 'net',t.GetNetname())
for p in b.FindFootprintByReference('C20').Pads():
 if p.GetNumber()=='1':
  print('pad',p.GetNetname(),mm(p.GetPosition().x),mm(p.GetPosition().y),'size',mm(p.GetSize().x),mm(p.GetSize().y),'bbox',mm(p.GetBoundingBox().GetX()),mm(p.GetBoundingBox().GetY()),mm(p.GetBoundingBox().GetWidth()),mm(p.GetBoundingBox().GetHeight()),'layer',p.GetLayer())
