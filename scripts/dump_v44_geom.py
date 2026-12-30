import pcbnew, json, sys
path=sys.argv[1] if len(sys.argv)>1 else '/work/MotraHub-8PORT-V4.4.kicad_pcb'
out=sys.argv[2] if len(sys.argv)>2 else '/work/audit/V44_place01_geom.json'
B=pcbnew.LoadBoard(path)
def mm(v): return round(v/1e6,4)
pads=[]
for fp in B.GetFootprints():
    ref=fp.GetReference()
    for p in fp.Pads():
        bb=p.GetBoundingBox()
        pads.append({'ref':ref,'pad':p.GetNumber(),'net':p.GetNetname(),'x':mm(p.GetPosition().x),'y':mm(p.GetPosition().y),
          'x1':mm(bb.GetLeft()),'y1':mm(bb.GetTop()),'x2':mm(bb.GetRight()),'y2':mm(bb.GetBottom()),
          'layers':['F'] if p.IsOnLayer(pcbnew.F_Cu) else (['B'] if p.IsOnLayer(pcbnew.B_Cu) else ['T'])})
tracks=[]
for t in B.GetTracks():
    if t.GetClass()=='PCB_VIA':
        tracks.append({'type':'via','net':t.GetNetname(),'x':mm(t.GetPosition().x),'y':mm(t.GetPosition().y),'r':mm(t.GetWidth(pcbnew.F_Cu)/2),'drill':mm(t.GetDrill())})
    else:
        tracks.append({'type':'trk','net':t.GetNetname(),'layer':'F' if t.GetLayer()==pcbnew.F_Cu else 'B',
          'x1':mm(t.GetStart().x),'y1':mm(t.GetStart().y),'x2':mm(t.GetEnd().x),'y2':mm(t.GetEnd().y),'w':mm(t.GetWidth())})
zones=[]
for i,z in enumerate(B.Zones()):
    o=z.Outline(); polys=[]
    for k in range(o.OutlineCount()):
        oc=o.Outline(k); pts=[[mm(oc.CPoint(j).x),mm(oc.CPoint(j).y)] for j in range(oc.PointCount())]
        polys.append(pts)
    ly='F' if z.GetLayer()==pcbnew.F_Cu else ('B' if z.GetLayer()==pcbnew.B_Cu else 'I')
    zones.append({'kind':'zone','net':z.GetNetname(),'layer':ly,'priority':z.GetAssignedPriority(),'poly':polys[0] if polys else []})
texts=[]; silk=[]
for fp in B.GetFootprints():
    r=fp.Reference()
    if r:
        bb=r.GetBoundingBox(); texts.append({'text':r.GetText(),'x':mm(r.GetPosition().x),'y':mm(r.GetPosition().y),'x1':mm(bb.GetLeft()),'x2':mm(bb.GetRight()),'y1':mm(bb.GetTop()),'y2':mm(bb.GetBottom()),'ref':fp.GetReference(),'layer':r.GetLayerName()})
    for g in fp.GraphicalItems():
        if g.GetLayerName() in ('F.Silkscreen','B.Silkscreen'):
            try: t=g.GetText()
            except Exception: t=None
            if t and not t.startswith('${'):
                bb=g.GetBoundingBox(); texts.append({'text':t,'x':mm(g.GetPosition().x),'y':mm(g.GetPosition().y),'x1':mm(bb.GetLeft()),'x2':mm(bb.GetRight()),'y1':mm(bb.GetTop()),'y2':mm(bb.GetBottom()),'ref':fp.GetReference(),'layer':g.GetLayerName()})
            elif not t:
                try:
                    a=g.GetStart(); b2=g.GetEnd(); silk.append({'x1':mm(a.x),'y1':mm(a.y),'x2':mm(b2.x),'y2':mm(b2.y),'layer':g.GetLayerName()})
                except Exception: pass
json.dump({'pads':pads,'tracks':tracks,'zones':zones,'texts':texts,'silk':silk},open(out,'w'))
print('pads',len(pads),'tracks',len(tracks),'zones',len(zones))
