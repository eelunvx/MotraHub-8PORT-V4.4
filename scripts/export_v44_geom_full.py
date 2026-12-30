import pcbnew, json, sys
path=sys.argv[1] if len(sys.argv)>1 else '/work/audit/V44_place04b.kicad_pcb'
out=sys.argv[2] if len(sys.argv)>2 else '/work/audit/V44_place04b_full.json'
b=pcbnew.LoadBoard(path)
def mm(v): return round(v/1e6,4)
pads=[]
for fp in b.GetFootprints():
    ref=fp.GetReference()
    for p in fp.Pads():
        ls=[]
        if p.IsOnLayer(pcbnew.F_Cu): ls.append('F')
        if p.IsOnLayer(pcbnew.B_Cu): ls.append('B')
        dr=mm(p.GetDrillSize().x)
        if not ls and dr<=0: continue
        bb=p.GetBoundingBox()
        pads.append({'ref':ref,'num':p.GetNumber(),'net':p.GetNetname(),'x':mm(p.GetPosition().x),'y':mm(p.GetPosition().y),
            'x1':mm(bb.GetLeft()),'y1':mm(bb.GetTop()),'x2':mm(bb.GetRight()),'y2':mm(bb.GetBottom()),
            'layers':ls,'drill':dr,'attr':p.GetAttribute()})
tracks=[]; vias=[]
for t in b.GetTracks():
    if t.GetClass()=='PCB_VIA':
        vias.append({'net':t.GetNetname(),'x':mm(t.GetPosition().x),'y':mm(t.GetPosition().y),'r':mm(t.GetWidth(pcbnew.F_Cu)/2),'drill':mm(t.GetDrill())})
    else:
        tracks.append({'net':t.GetNetname(),'layer':'F' if t.GetLayer()==pcbnew.F_Cu else 'B',
            'x1':mm(t.GetStart().x),'y1':mm(t.GetStart().y),'x2':mm(t.GetEnd().x),'y2':mm(t.GetEnd().y),'w':mm(t.GetWidth())})
json.dump({'pads':pads,'tracks':tracks,'vias':vias},open(out,'w'))
print('pads',len(pads),'tracks',len(tracks),'vias',len(vias))
