import pcbnew, json, sys
path=sys.argv[1]; out=sys.argv[2]
b=pcbnew.LoadBoard(path)
def mm(v): return round(v/1e6,4)
zones=[]
for z in b.Zones():
    lay=z.GetLayer()
    if lay not in (pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu): continue
    poly=z.GetFilledPolysList(lay)
    outs=[]
    for i in range(poly.OutlineCount()):
        o=poly.Outline(i)
        pts=[[mm(o.CPoint(j).x), mm(o.CPoint(j).y)] for j in range(o.PointCount())]
        outs.append(pts)
    zones.append({'layer': b.GetLayerName(lay), 'net': z.GetNetname(), 'area_mm2': round(z.GetFilledArea()/1e12,2), 'outlines': outs})
json.dump(zones, open(out,'w'))
print('zones', [(z['layer'], z['net'], z['area_mm2'], len(z['outlines'])) for z in zones])
