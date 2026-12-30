import pcbnew
BOARD='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(BOARD); n3=b.FindNet('3V3'); ng=b.FindNet('GND')
# ref, cx, cy, rot, 3V3_via, gnd_via, 3V3_path_pts (pad center -> via), gnd_path_pts
caps=[
 ('C112',42.70,26.70,0,(42.36,27.49),(43.32,27.49),[(42.22,26.70),(42.36,27.49)],[(43.18,26.70),(43.32,27.49)]),
 ('C113',74.70,26.70,0,(74.36,27.49),(75.32,27.49),[(74.22,26.70),(74.36,27.49)],[(75.18,26.70),(75.32,27.49)]),
 ('C114',106.70,26.70,0,(106.36,27.49),(107.32,27.49),[(106.22,26.70),(106.36,27.49)],[(107.18,26.70),(107.32,27.49)]),
 ('C115',131.70,33.05,90,(132.50,33.53),(132.50,32.57),[(131.70,33.53),(132.50,33.53)],[(131.70,32.57),(132.50,32.57)]),
 ('C116',29.70,106.35,90,(30.50,106.83),(30.50,105.87),[(29.70,106.83),(30.50,106.83)],[(29.70,105.87),(30.50,105.87)]),
 ('C117',63.65,105.60,90,(63.51,106.87),(62.86,105.26),[(63.65,106.08),(63.51,106.87)],[(63.65,105.12),(62.86,105.26)]),
 ('C118',92.20,105.30,0,(91.58,104.51),(94.38,105.30),[(91.72,105.30),(91.58,104.51)],[(92.68,105.30),(94.38,105.30)]),
 ('C119',127.45,105.30,0,(126.83,104.51),(128.73,105.30),[(126.97,105.30),(126.83,104.51)],[(127.93,105.30),(128.73,105.30)]),
]
def add_track(a,c,net,w=0.25):
    t=pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I_MM(*a)); t.SetEnd(pcbnew.VECTOR2I_MM(*c)); t.SetWidth(int(w*1e6)); t.SetLayer(pcbnew.F_Cu); t.SetNet(net); b.Add(t)
def add_via(x,y,net):
    v=pcbnew.PCB_VIA(b); v.SetPosition(pcbnew.VECTOR2I_MM(x,y)); v.SetWidth(int(0.6e6)); v.SetDrill(int(0.3e6)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu); v.SetNet(net); b.Add(v)
for ref,cx,cy,rot,v3,vg,p3,pg in caps:
    fp=pcbnew.FootprintLoad('/work/lib/CTRL-8PORT.pretty','C_0402_1005Metric')
    fp.SetFPID(pcbnew.LIB_ID('CTRL-8PORT','C_0402_1005Metric')); fp.SetReference(ref); fp.SetValue('100nF/25V')
    fp.Reference().SetLayer(pcbnew.F_Fab); fp.Value().SetLayer(pcbnew.F_Fab)
    fp.SetPosition(pcbnew.VECTOR2I_MM(cx,cy)); fp.SetOrientationDegrees(rot)
    next(p for p in fp.Pads() if p.GetNumber()=='1').SetNet(n3); next(p for p in fp.Pads() if p.GetNumber()=='2').SetNet(ng)
    b.Add(fp)
    for a,c in zip(p3,p3[1:]): add_track(a,c,n3)
    for a,c in zip(pg,pg[1:]): add_track(a,c,ng)
    add_via(v3[0],v3[1],n3); add_via(vg[0],vg[1],ng)
    print(ref,'added',cx,cy,rot,v3,vg)
f=pcbnew.ZONE_FILLER(b); print('fill',f.Fill(b.Zones())); pcbnew.SaveBoard(BOARD,b); print('saved')
