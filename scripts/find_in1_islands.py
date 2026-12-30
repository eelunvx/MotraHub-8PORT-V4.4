import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for z in b.Zones():
    if b.GetLayerName(z.GetLayer())!='GND' or z.GetNetname()!='GND': continue
    polys=z.GetFilledPolysList(z.GetLayer())
    for i in range(polys.OutlineCount()):
        p=polys.Outline(i)
        xs=[p.CPoint(j).x/1e6 for j in range(p.PointCount())]; ys=[p.CPoint(j).y/1e6 for j in range(p.PointCount())]
        a=0
        for j in range(p.PointCount()):
            x1,y1=p.CPoint(j).x/1e6,p.CPoint(j).y/1e6; x2,y2=p.CPoint((j+1)%p.PointCount()).x/1e6,p.CPoint((j+1)%p.PointCount()).y/1e6
            a+=x1*y2-x2*y1
        a=abs(a)/2
        if a<10: print('island',i,'area',round(a,2),'bbox',round(min(xs),2),round(min(ys),2),round(max(xs),2),round(max(ys),2),'npts',p.PointCount())
