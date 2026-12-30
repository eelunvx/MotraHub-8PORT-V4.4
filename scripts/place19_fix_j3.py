import pcbnew
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
fp=b.FindFootprintByReference('J3')
assert fp is not None
# place at right edge, rotated 180 deg from old rot90 -> rot270, body flush right edge
fp.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(146.7), pcbnew.FromMM(70.0)))
fp.SetOrientationDegrees(270)
b.BuildListOfNets()
nets=b.GetNetsByName()
gnd=b.FindNet('GND'); vbus=b.FindNet('EXT_CONN_VBUS')
assert gnd and vbus
for p in fp.Pads():
    if p.GetNumber()=='1':
        p.SetNet(gnd)
    elif p.GetNumber()=='2':
        p.SetNet(vbus)
# fix silk +/- text positions after rotation: '-' near GND pad1 (y70), '+' near + pad2 (y65)
for g in fp.GraphicalItems():
    if g.GetClass()=='PCB_TEXT' and g.GetLayer()==pcbnew.F_SilkS:
        t=g.GetText()
        if t=='-':
            g.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(146.7),pcbnew.FromMM(73.0)))
            g.SetTextAngleDegrees(90.0)
        elif t=='+':
            g.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(146.7),pcbnew.FromMM(62.0)))
            g.SetTextAngleDegrees(90.0)
# remove old EXT_CONN_VBUS tracks
rm=0
for t in list(b.GetTracks()):
    if t.GetClass()!='PCB_VIA' and t.GetNetname()=='EXT_CONN_VBUS':
        b.Remove(t); rm+=1
print('removed EXT_CONN_VBUS tracks',rm)
# add new 3.0mm F.Cu path from J3 pin2 (146.7,65) to F2 pin1 (150.5,51.705)
pts=[(146.7,65.0),(150.5,61.3),(150.5,51.705)]
for (x1,y1),(x2,y2) in zip(pts,pts[1:]):
    tr=pcbnew.PCB_TRACK(b)
    tr.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(x1),pcbnew.FromMM(y1)))
    tr.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(x2),pcbnew.FromMM(y2)))
    tr.SetWidth(pcbnew.FromMM(3.0))
    tr.SetLayer(pcbnew.F_Cu)
    tr.SetNet(vbus)
    b.Add(tr)
# refill zones
filler=pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())
b.Save(PCB)
# verify
b2=pcbnew.LoadBoard(PCB)
fp2=b2.FindFootprintByReference('J3')
print('J3 pos',pcbnew.ToMM(fp2.GetPosition()),'rot',fp2.GetOrientationDegrees())
for p in fp2.Pads(): print(' pad',p.GetNumber(),p.GetNetname(),pcbnew.ToMM(p.GetPosition()))
for g in fp2.GraphicalItems():
    if g.GetClass()=='PCB_TEXT': print(' text',repr(g.GetText()),g.GetLayerName(),pcbnew.ToMM(g.GetPosition()))
for t in b2.GetTracks():
    if t.GetClass()!='PCB_VIA' and t.GetNetname()=='EXT_CONN_VBUS': print('track',pcbnew.ToMM(t.GetStart()),pcbnew.ToMM(t.GetEnd()),t.GetWidth()/1e6,t.GetLayerName())
