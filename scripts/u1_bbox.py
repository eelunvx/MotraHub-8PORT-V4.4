import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u=b.FindFootprintByReference('U1')
print('pos',u.GetPosition().x/1e6,u.GetPosition().y/1e6,'orient',u.GetOrientationDegrees())
bb=u.GetBoundingBox(); print('bbox',bb.GetLeft()/1e6,bb.GetTop()/1e6,bb.GetRight()/1e6,bb.GetBottom()/1e6)
print('fpid',u.GetFPIDAsString())
for p in u.Pads():
    if p.GetNumber() in ('1','6','11','21','22','28','50','75','100'):
        q=p.GetPosition(); print(p.GetNumber(),p.GetNetname(),q.x/1e6,q.y/1e6,'pad bw',p.GetBoundingBox().GetWidth()/1e6,p.GetBoundingBox().GetHeight()/1e6)
