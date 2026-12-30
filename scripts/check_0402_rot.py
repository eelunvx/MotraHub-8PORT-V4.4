import pcbnew
for rot in (0,90,180,270):
    fp=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
    fp.SetPosition(pcbnew.VECTOR2I_MM(50,50)); fp.SetOrientationDegrees(rot)
    print('rot',rot,[(p.GetNumber(),round(p.GetPosition().x/1e6-50,2),round(p.GetPosition().y/1e6-50,2)) for p in fp.Pads() if p.GetNumber() in ('1','2')])
    bb=next(p for p in fp.Pads() if p.GetNumber()=='1').GetBoundingBox()
    print('  pad1 bbox',tuple(round(v/1e6-50,2) for v in (bb.GetLeft(),bb.GetTop(),bb.GetRight(),bb.GetBottom())))
