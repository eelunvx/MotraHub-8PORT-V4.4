import pcbnew
b=pcbnew.LoadBoard('/work/audit/V44_place02_filled.kicad_pcb')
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
# ================= 1. Input: J3 -> F2 (EXT_CONN_VBUS) =================
poly('EXT_CONN_VBUS',[(157.5,65.0),(154.0,61.5),(154.0,54.9),(151.5,52.4)],3.0,F)
poly('EXT_CONN_VBUS',[(151.5,52.4),(150.5,51.4),(150.5,50.9)],1.5,F)
# ================= 2. Fused front-end local F.Cu =================
# F2.2 -> D2.1
poly('EXT_VBUS_FUSED',[(150.5,48.1),(150.5,43.3),(150.0,42.15)],2.0,F)
# F2.2 -> right via pair
via('EXT_VBUS_FUSED',152.3,46.3); via('EXT_VBUS_FUSED',152.3,48.1)
poly('EXT_VBUS_FUSED',[(150.5,48.1),(152.3,48.1)],1.2,F)
poly('EXT_VBUS_FUSED',[(152.3,46.3),(152.3,48.1)],1.0,F)
# C85/C84 left via pair + pads
via('EXT_VBUS_FUSED',141.0,51.5); via('EXT_VBUS_FUSED',141.0,54.0)
poly('EXT_VBUS_FUSED',[(141.0,51.5),(143.55,51.5)],1.2,F)
poly('EXT_VBUS_FUSED',[(141.0,54.0),(143.55,54.0)],1.2,F)
# U59 VIN via pair
via('EXT_VBUS_FUSED',111.5,59.8); via('EXT_VBUS_FUSED',111.5,60.8)
poly('EXT_VBUS_FUSED',[(111.5,59.8),(111.5,60.8)],1.0,F)
poly('EXT_VBUS_FUSED',[(111.5,60.8),(111.5,63.37),(113.525,63.365)],0.5,F)
# Q3 input via pair + F bus + stubs
via('EXT_VBUS_FUSED',118.6,78.8); via('EXT_VBUS_FUSED',118.6,80.3)
poly('EXT_VBUS_FUSED',[(118.6,78.8),(118.6,80.3)],1.0,F)
poly('EXT_VBUS_FUSED',[(118.6,78.8),(119.4,78.8)],1.5,F)
poly('EXT_VBUS_FUSED',[(119.4,78.8),(119.4,73.59)],1.8,F)
for yy in (73.59,74.86,76.14):
    poly('EXT_VBUS_FUSED',[(119.4,yy),(121.28,yy)],0.5,F)
# U21 supply/sense pins2-4
via('EXT_VBUS_FUSED',127.2,81.25)
poly('EXT_VBUS_FUSED',[(127.2,81.25),(128.4,81.25)],0.8,F)
poly('EXT_VBUS_FUSED',[(128.4,80.75),(128.4,81.75)],0.5,F)
for yy in (80.75,81.25,81.75):
    poly('EXT_VBUS_FUSED',[(128.4,yy),(129.56,yy)],0.25,F)

# ---- EXT_VBUS_FUSED extras: R5, R99, R109 ----
# R5 pad1 from Q3 fused via
poly('EXT_VBUS_FUSED',[(118.6,80.3),(118.6,81.7),(119.17,82.0)],0.4,F)
# R109 pad1 via
via('EXT_VBUS_FUSED',105.8,69.5)
poly('EXT_VBUS_FUSED',[(105.8,69.5),(107.67,69.5)],0.4,F)
# R99 pad1 via
via('EXT_VBUS_FUSED',67.8,75.0)
poly('EXT_VBUS_FUSED',[(67.8,75.0),(69.17,75.0)],0.4,F)

# ================= 3. Fused B.Cu trunk =================
poly('EXT_VBUS_FUSED',[(152.3,46.3),(152.3,48.1)],2.0,B)
poly('EXT_VBUS_FUSED',[(152.3,48.1),(141.0,48.1),(141.0,54.0)],2.5,B)
poly('EXT_VBUS_FUSED',[(141.0,54.0),(112.0,54.0),(112.0,59.8),(111.5,59.8)],2.5,B)
poly('EXT_VBUS_FUSED',[(111.5,59.8),(111.5,60.8)],1.2,B)
poly('EXT_VBUS_FUSED',[(128.0,54.0),(128.0,79.5),(118.6,79.5)],2.5,B)
poly('EXT_VBUS_FUSED',[(118.6,78.8),(118.6,80.3)],1.2,B)
poly('EXT_VBUS_FUSED',[(127.2,79.5),(127.2,81.25)],1.2,B)

# fused low-current branches to R99 / R109 (B.Cu)
poly('EXT_VBUS_FUSED',[(112.0,60.0),(105.8,60.0),(105.8,69.5)],1.0,B)
poly('EXT_VBUS_FUSED',[(112.0,54.0),(67.8,54.0),(67.8,75.0)],1.0,B)

# ================= 4. EXT_SW between Q3 and Q4 (Q4 rot180) =================
# Q3 right pins5-8 + pad9; Q4 left pins5-8 + pad9
poly('EXT_SW',[(126.4,73.3),(126.4,77.7)],0.8,F)
poly('EXT_SW',[(125.2,74.86),(127.0,74.86)],0.7,F)
poly('EXT_SW',[(125.2,76.14),(127.0,76.14)],0.7,F)
poly('EXT_SW',[(132.2,73.3),(132.2,77.7)],0.8,F)
poly('EXT_SW',[(132.0,74.86),(134.0,74.86)],0.7,F)
poly('EXT_SW',[(132.0,76.14),(134.0,76.14)],0.7,F)
poly('EXT_SW',[(126.4,75.5),(132.2,75.5)],2.5,F)
# U21 EXT_SW pins 12 (80.25) and 10 (81.25)
poly('EXT_SW',[(132.44,77.6),(132.44,80.25)],0.25,F)
poly('EXT_SW',[(132.44,80.25),(133.4,80.25),(133.4,81.25),(132.44,81.25)],0.25,F)

# C3 pad2 / C4 pad1 (EXT_SW)
poly('EXT_SW',[(133.4,81.25),(134.9,81.25),(135.5,81.85),(135.5,82.22)],0.25,F)
poly('EXT_SW',[(135.5,82.22),(137.0,82.22),(138.2,83.42),(138.2,87.28),(136.5,87.28)],0.4,F)

# ================= 5. 20V_BUS at Q4 -> vias -> C5/C68 =================
poly('20V_BUS',[(138.0,74.86),(138.0,77.41)],0.8,F)
for yy in (74.86,76.14,77.41):
    poly('20V_BUS',[(137.72,yy),(138.0,yy)],0.6,F)
via('20V_BUS',140.0,79.6); via('20V_BUS',142.0,79.6)
poly('20V_BUS',[(138.0,77.41),(138.8,77.41)],0.8,F)
poly('20V_BUS',[(138.8,77.41),(140.0,78.61),(140.0,79.6)],2.0,F)
poly('20V_BUS',[(140.0,79.6),(142.0,79.6)],2.0,F)
poly('20V_BUS',[(141.8,79.6),(141.8,101.5)],2.5,F)

# ================= 6. 20V_BUS B.Cu C-shaped trunk =================
top_x=[32.0,64.0,96.0,128.0]
bot_x=[32.0,64.0,96.0,128.0]
for x0 in top_x:
    via('20V_BUS',x0-5.6,23.6); via('20V_BUS',x0-4.6,23.6)
for x0 in bot_x:
    via('20V_BUS',x0+4.6,106.4); via('20V_BUS',x0+5.6,106.4)
poly('20V_BUS',[(15.0,23.6),(123.4,23.6)],3.0,B)
poly('20V_BUS',[(15.0,23.6),(15.0,114.5)],3.0,B)
poly('20V_BUS',[(15.0,114.5),(148.0,114.5)],3.0,B)
poly('20V_BUS',[(148.0,114.5),(148.0,79.6)],3.0,B)
poly('20V_BUS',[(142.0,79.6),(148.0,79.6)],2.5,B)
poly('20V_BUS',[(140.0,79.6),(142.0,79.6)],2.0,B)
for x0 in bot_x:
    poly('20V_BUS',[(x0+5.1,106.4),(x0+5.1,114.5)],2.4,B)

# ================= 7. 20V_BUS local F.Cu to eFuse inputs + input caps =================
for x0 in top_x:
    # via pair -> C28.1
    poly('20V_BUS',[(x0-5.6,23.6),(x0-3.57,23.6),(x0-3.57,22.5)],0.8,F)
    # C28.1 -> feed -> pins1/2
    poly('20V_BUS',[(x0-3.57,23.6),(x0-1.85,23.6),(x0-1.85,26.55)],0.8,F)
    poly('20V_BUS',[(x0-1.85,26.23),(x0-0.57,26.23)],0.4,F)
    poly('20V_BUS',[(x0-1.85,26.88),(x0-0.57,26.88)],0.4,F)
for x0 in bot_x:
    # via pair -> C32.1
    poly('20V_BUS',[(x0+4.6,106.4),(x0+5.6,106.4)],0.8,F)
    poly('20V_BUS',[(x0+4.6,106.4),(x0+3.58,106.4),(x0+3.58,107.5)],0.8,F)
    # C32.1 -> feed -> pins1/2
    poly('20V_BUS',[(x0+3.58,107.5),(x0+3.58,105.8),(x0+1.45,105.8),(x0+1.45,103.6)],0.8,F)

# ================= 8. Pn_VCC outputs (F.Cu wide local) =================
for i,x0 in enumerate(top_x):
    n=f'P{i}_VCC'
    # eFuse outputs 15/16 -> vertical bus
    poly(n,[(x0+4.98,26.88),(x0+6.8,26.88)],0.4,F)
    poly(n,[(x0+4.98,26.23),(x0+6.8,26.23)],0.4,F)
    poly(n,[(x0+6.8,26.88),(x0+6.8,19.5)],1.8,F)
    # D3 -> J5 pin4
    poly(n,[(x0+5.2,19.5),(x0+3.05,17.35)],1.6,F)
    poly(n,[(x0+3.05,17.35),(x0+3.05,10.28)],1.4,F)
    # J5 pin4 -> pin5
    poly(n,[(x0+3.05,10.28),(x0+4.06,8.5)],0.5,F)
for i,x0 in enumerate(bot_x):
    n=f'P{i+4}_VCC'
    # eFuse outputs 15/16 -> vertical bus
    poly(n,[(x0-3.77,103.12),(x0-6.0,103.12)],0.4,F)
    poly(n,[(x0-3.77,103.78),(x0-6.0,103.78)],0.4,F)
    poly(n,[(x0-6.0,103.12),(x0-6.0,110.5)],1.8,F)
    # D7 -> J9 pin4
    poly(n,[(x0-5.2,110.5),(x0-3.05,112.65)],1.6,F)
    poly(n,[(x0-3.05,112.65),(x0-3.05,119.72)],1.4,F)
    # J9 pin4 -> pin5
    poly(n,[(x0-3.05,119.72),(x0-4.06,121.5)],0.5,F)

# ---- 20V_BUS extras: C8, U21.9, R36-43 pad1 ----
poly('20V_BUS',[(141.8,79.6),(141.8,76.95)],0.8,F)
via('20V_BUS',133.9,82.6)
poly('20V_BUS',[(132.4375,81.75),(133.9,81.75),(133.9,82.6)],0.3,F)
poly('20V_BUS',[(133.9,82.6),(140.0,82.6),(140.0,79.6)],0.8,B)
for x0 in top_x:
    poly('20V_BUS',[(x0-5.6,23.6),(x0-5.6,27.0),(x0-5.325,27.0)],0.4,F)
for x0 in bot_x:
    poly('20V_BUS',[(x0+5.6,106.4),(x0+5.6,103.0),(x0+5.325,103.0)],0.4,F)

# refill In1 GND plane
f=pcbnew.ZONE_FILLER(b)
f.Fill(b.Zones())
b.Save('/work/audit/V44_place03.kicad_pcb')
print('stage3 saved tracks',len(b.GetTracks()))
