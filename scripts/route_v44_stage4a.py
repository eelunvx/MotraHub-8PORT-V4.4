import pcbnew
b=pcbnew.LoadBoard('/work/audit/V44_place03.kicad_pcb')
def V(x,y): return pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))
def add_trk(net,x1,y1,x2,y2,w=0.2,layer=pcbnew.F_Cu):
    n=b.FindNet(net)
    if n is None: raise SystemExit('no net '+net)
    t=pcbnew.PCB_TRACK(b); t.SetStart(V(x1,y1)); t.SetEnd(V(x2,y2)); t.SetWidth(pcbnew.FromMM(w)); t.SetLayer(layer); t.SetNet(n); b.Add(t)
def poly(net,pts,w=0.2,layer=pcbnew.F_Cu):
    for a,c in zip(pts,pts[1:]): add_trk(net,a[0],a[1],c[0],c[1],w,layer)
def via(net,x,y,size=0.6,drill=0.3):
    n=b.FindNet(net); v=pcbnew.PCB_VIA(b); v.SetPosition(V(x,y)); v.SetWidth(pcbnew.FromMM(size)); v.SetDrill(pcbnew.FromMM(drill)); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(n); b.Add(v); return v
F=pcbnew.F_Cu; B=pcbnew.B_Cu

# ===== U59 3V3 buck support nets =====
# SW node: D40.1 -> U59.8; U59.8 -> C83.2; junction -> L3.1
poly('U59_SW',[(114.6,52.0),(115.4,52.8),(116.7,54.5),(117.0,55.0),(117.0,60.6),(118.47,62.09)],1.0,F)
poly('U59_SW',[(118.47,62.09),(121.28,62.09),(121.28,59.9)],0.8,F)
poly('U59_SW',[(121.28,62.09),(122.0,62.8),(122.6,63.4),(123.0,64.0)],1.2,F)
# BOOT: U59.1 -> C83.1 via B.Cu bridge (resolves F.Cu crossing with SW)
via('U59_BOOT',114.5,60.2)
via('U59_BOOT',118.7,60.4)
poly('U59_BOOT',[(113.53,62.09),(114.5,60.2)],0.3,F)
poly('U59_BOOT',[(114.5,60.2),(115.5,60.8),(118.7,60.4)],0.3,B)
poly('U59_BOOT',[(118.7,60.4),(119.72,59.9)],0.3,F)
# FB: R112.2/R113.1 -> U59.5
poly('U59_FB',[(108.83,57.5),(108.83,58.3),(107.17,59.3),(107.17,59.8)],0.25,F)
poly('U59_FB',[(107.17,59.8),(105.8,59.8),(105.8,67.8),(118.47,67.8),(118.47,65.91)],0.25,F)
# COMP: U59.6 -> R114.1/C82.1
poly('U59_COMP',[(118.47,64.64),(119.8,64.64),(120.8,65.6),(120.8,71.8),(114.67,71.8),(114.67,70.0)],0.25,F)
poly('U59_COMP',[(118.22,71.8),(118.22,70.0)],0.25,F)
# COMP_MID: R114.2 -> C81.1 (above COMP row)
poly('U59_COMP_MID',[(116.33,70.0),(116.33,68.5),(111.22,68.5),(111.22,70.0)],0.25,F)
# RT: U59.4 -> R111.1
poly('U59_RT',[(113.53,65.91),(112.5,65.91),(111.8,65.2),(109.17,65.2),(109.17,66.8)],0.25,F)
# EN: D41.1 -> U59.3; R109.2 -> R110.1 -> D41.1 (left side, avoids FB)
poly('U59_EN',[(107.4,62.5),(107.4,64.2),(112.9,64.2),(113.53,64.64)],0.25,F)
poly('U59_EN',[(109.33,69.5),(107.67,71.5)],0.25,F)
via('U59_EN',107.4,64.0)
via('U59_EN',108.0,72.4)
poly('U59_EN',[(107.67,71.5),(108.0,72.4)],0.3,F)
poly('U59_EN',[(107.4,64.0),(107.4,72.4),(108.0,72.4)],0.4,B)

# ===== CHASSIS_GND B.Cu perimeter tree + R96/C71 =====
# top/bottom/left/right rails and shield-tab stubs
poly('CHASSIS_GND',[(6.35,12.8),(154.2,12.8)],0.8,B)
poly('CHASSIS_GND',[(154.2,12.8),(154.2,117.8)],0.8,B)
poly('CHASSIS_GND',[(20.31,117.8),(154.2,117.8)],0.8,B)
poly('CHASSIS_GND',[(6.35,12.8),(6.35,62.32)],0.8,B)
top_tabs=[27.43,43.69,59.43,75.69,91.43,107.69,123.43,139.69]
bot_tabs=[20.31,36.57,52.31,68.57,84.31,100.57,116.31,132.57]
for x in top_tabs: poly('CHASSIS_GND',[(x,9.39),(x,12.8)],0.8,B)
for x in bot_tabs: poly('CHASSIS_GND',[(x,120.61),(x,117.8)],0.8,B)
# J2 shield tabs
poly('CHASSIS_GND',[(2.17,53.68),(6.35,53.68)],0.8,B)
poly('CHASSIS_GND',[(2.17,62.32),(6.35,62.32)],0.8,B)
# R96 pad1 via + B link to left rail
via('CHASSIS_GND',9.4,48.5)
poly('CHASSIS_GND',[(6.35,48.5),(9.4,48.5)],0.8,B)
poly('CHASSIS_GND',[(11.04,48.5),(9.4,48.5)],0.4,F)
# R96.1 -> C71.1 on F.Cu (above, avoids GND pads)
poly('CHASSIS_GND',[(11.04,48.5),(11.04,50.3),(16.52,50.3),(16.52,48.5)],0.4,F)

# ===== In2 3V3 plane =====
z=pcbnew.ZONE(b); z.SetLayer(pcbnew.In2_Cu); z.SetNet(b.FindNet('3V3'))
o=z.Outline(); idx=o.NewOutline()
for x,y in [(0.5,0.5),(159.5,0.5),(159.5,129.5),(0.5,129.5)]: o.Append(V(x,y),idx)
z.SetLocalClearance(pcbnew.FromMM(0.5)); z.SetMinThickness(pcbnew.FromMM(0.25))
z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
z.SetThermalReliefGap(pcbnew.FromMM(0.5)); z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.5))
b.Add(z)

f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones())
b.Save('/work/audit/V44_place04a.kicad_pcb')
print('stage4a saved tracks',len(b.GetTracks()))
