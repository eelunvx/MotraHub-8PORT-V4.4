import pcbnew,math
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
u=b.FindFootprintByReference('U8'); print('U8 bbox', [round(v/1e6,2) for v in (u.GetBoundingBox().GetLeft(),u.GetBoundingBox().GetTop(),u.GetBoundingBox().GetRight(),u.GetBoundingBox().GetBottom())])
for p in u.Pads():
    if p.GetNetname() in ('3V3','GND'):
        print(p.GetNumber(),p.GetNetname(),round(p.GetPosition().x/1e6,2),round(p.GetPosition().y/1e6,2))
for fp in b.GetFootprints():
    bb=fp.GetBoundingBox()
    if bb.GetLeft()/1e6<106 and bb.GetRight()/1e6>92 and bb.GetTop()/1e6<95 and bb.GetBottom()/1e6>82:
        print('near',fp.GetReference(),fp.GetValue(),round(bb.GetLeft()/1e6,1),round(bb.GetTop()/1e6,1),round(bb.GetRight()/1e6,1),round(bb.GetBottom()/1e6,1))
