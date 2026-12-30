import pcbnew
P='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(P); mm=pcbnew.ToMM
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def net(n): return b.FindNet(n)
# 1) STATUS_LED: y59.1 past C9, 45 up after C9, then y59.0 to original node
rm=[]
for t in b.GetTracks():
    if t.GetClass()!='PCB_TRACK' or t.GetNetname()!='STATUS_LED' or t.GetLayerName()!='F.Cu': continue
    x1,y1,x2,y2=map(mm,(t.GetStart().x,t.GetStart().y,t.GetEnd().x,t.GetEnd().y))
    if min(y1,y2)>58.9 and max(y1,y2)<59.2 and min(x1,x2)>66.9 and max(x1,x2)<72.4: rm.append(t)
for t in rm: b.Remove(t)
print('rm status',len(rm))
def addtr(x1,y1,x2,y2,w=0.2):
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(pcbnew.F_Cu); t.SetNet(net('STATUS_LED')); b.Add(t)
for seg in [(67.0,59.1,68.7,59.1),(68.7,59.1,68.8,59.0),(68.8,59.0,72.325,59.0)]: addtr(*seg)
# 2) U2 pad6 solid GND
for p in b.FindFootprintByReference('U2').Pads():
    if p.GetNumber()=='6': p.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_FULL); print('U2.6 full')
# 3) keepout rule areas over two tiny isolated GND F.Cu pockets (so fill does not create isolated copper)
for k,(x1,y1,x2,y2) in enumerate([(29.9,27.57,30.45,28.13),(61.9,27.57,62.45,28.13)]):
    z=pcbnew.ZONE(b); z.SetIsRuleArea(True); z.SetDoNotAllowCopperPour(True); z.SetDoNotAllowTracks(False); z.SetDoNotAllowVias(False); z.SetDoNotAllowPads(False)
    z.SetLayer(pcbnew.F_Cu); z.SetNetCode(0)
    o=z.Outline(); o.NewOutline()
    for x,y in [(x1,y1),(x2,y1),(x2,y2),(x1,y2)]: o.Append(pcbnew.FromMM(x),pcbnew.FromMM(y))
    b.Add(z); print('added keepout',k)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); b.Save(P); print('saved fix4')
