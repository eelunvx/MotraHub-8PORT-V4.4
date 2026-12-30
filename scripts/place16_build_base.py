import pcbnew
IN='/work/MotraHub-8PORT-V4.4.kicad_pcb'
OUT='/work/audit/_base16.kicad_pcb'
b=pcbnew.LoadBoard(IN)
def mm(v): return round(v/1e6,4)
def pt(x,y): return (round(x,3),round(y,3))
def ends(t): return tuple(sorted([pt(t.GetStart().x/1e6,t.GetStart().y/1e6),pt(t.GetEnd().x/1e6,t.GetEnd().y/1e6)]))
# tracks/vias to remove (place15 additions around C108-C111)
rm_trk=[
 ('GND',(70.21,58.5),(69.3,58.3)),
 ('3V3',(70.85,58.5),(72.325,58.5)),
 ('GND',(70.85,59.8),(71.075,60.5)),
 ('3V3',(70.21,59.8),(70.21,60.5)),
 ('GND',(75.8,71.99),(75.01,71.85)),
 ('3V3',(75.8,71.35),(75.0,70.925)),
 ('GND',(86.0,71.79),(84.7,71.79)),
 ('3V3',(86.0,71.15),(86.8,71.15)),
 ('3V3',(86.8,71.15),(86.8,72.5)),
 ('3V3',(86.8,72.5),(88.05,72.5)),
]
rm_sets={n:tuple(sorted([tuple(a),tuple(c)])) for n,a,c in rm_trk}
rm_vias=[('3V3',70.21,60.5),('GND',75.01,71.85),('GND',84.7,71.79)]
cnt_t=cnt_v=0
for t in list(b.GetTracks()):
    if t.GetClass()=='PCB_VIA':
        p=t.GetPosition()
        for n,x,y in rm_vias:
            if t.GetNetname()==n and abs(p.x-pcbnew.FromMM(x))<1000 and abs(p.y-pcbnew.FromMM(y))<1000:
                b.Remove(t); cnt_v+=1; break
    else:
        k=(t.GetNetname(),ends(t))
        if k in rm_sets:
            b.Remove(t); cnt_t+=1
print('removed trk',cnt_t,'vias',cnt_v)
# remove old C108-C111 footprints last
for fp in list(b.GetFootprints()):
    if fp.GetReference() in ('C108','C109','C110','C111'):
        b.Delete(fp)

# Restore original diagonal 3V3 track pin50 -> via88.05,72.5 (place14 baseline)
trk=pcbnew.PCB_TRACK(b)
trk.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(86.0),pcbnew.FromMM(69.675)))
trk.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(88.05),pcbnew.FromMM(72.5)))
trk.SetWidth(pcbnew.FromMM(0.25)); trk.SetLayer(pcbnew.F_Cu); trk.SetNet(b.FindNet('3V3'))
b.Add(trk)
filler=pcbnew.ZONE_FILLER(b); filler.Fill(b.Zones())
pcbnew.SaveBoard(OUT,b)
print('saved',OUT)
