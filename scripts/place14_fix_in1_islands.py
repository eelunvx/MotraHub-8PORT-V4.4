import pcbnew, math
PCB='/work/MotraHub-8PORT-V4.4.kicad_pcb'
b=pcbnew.LoadBoard(PCB)
gnd=b.FindNet('GND')
# verify candidate point inside island polygon by point-in-polygon
for z in b.Zones():
    if b.GetLayerName(z.GetLayer())=='GND' and z.GetNetname()=='GND':
        polys=z.GetFilledPolysList(z.GetLayer())
        for i in range(polys.OutlineCount()):
            p=polys.Outline(i)
            xs=[p.CPoint(j).x/1e6 for j in range(p.PointCount())]; ys=[p.CPoint(j).y/1e6 for j in range(p.PointCount())]
            a=0
            for j in range(p.PointCount()):
                x1,y1=p.CPoint(j).x/1e6,p.CPoint(j).y/1e6; x2,y2=p.CPoint((j+1)%p.PointCount()).x/1e6,p.CPoint((j+1)%p.PointCount()).y/1e6
                a+=x1*y2-x2*y1
            if abs(a)/2<10:
                # find point via grid inside polygon (use pcbnew.SHAPE_POLY_SET.Contains)
                cand=None
                for x in [1.0,1.15,1.3,1.45,1.6]:
                    for y in [yy*0.25 for yy in range(int(min(ys)*4),int(max(ys)*4)+1)]:
                        if polys.Contains(pcbnew.VECTOR2I(pcbnew.FromMM(x),pcbnew.FromMM(y))):
                            cand=(x,y); break
                    if cand: break
                print('island',i,'cand',cand)
                if cand:
                    via=pcbnew.PCB_VIA(b); via.SetViaType(pcbnew.VIATYPE_THROUGH)
                    via.SetLayerPair(pcbnew.F_Cu,pcbnew.B_Cu)
                    via.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(cand[0]),pcbnew.FromMM(cand[1])))
                    via.SetWidth(pcbnew.FromMM(0.6)); via.SetDrill(pcbnew.FromMM(0.3)); via.SetNet(gnd)
                    b.Add(via)
f=pcbnew.ZONE_FILLER(b); f.Fill(b.Zones()); pcbnew.SaveBoard(PCB,b)
