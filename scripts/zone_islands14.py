import pcbnew
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
for z in b.Zones():
    print('ZONE',b.GetLayerName(z.GetLayer()),z.GetNetname(),'area',round(z.GetFilledArea()/1e12,1),'islands mode',z.GetIslandRemovalMode(),'min area',z.GetMinIslandArea()/1e12 if hasattr(z,'GetMinIslandArea') else '?')
    try:
        polys=z.GetFilledPolysList(z.GetLayer())
        print('  polys',polys.OutlineCount())
        areas=[]
        for i in range(polys.OutlineCount()):
            p=polys.Outline(i)
            # polygon area via shoelace
            a=0.0
            for j in range(p.PointCount()):
                x1,y1=p.CPoint(j).x/1e6,p.CPoint(j).y/1e6
                x2,y2=p.CPoint((j+1)%p.PointCount()).x/1e6,p.CPoint((j+1)%p.PointCount()).y/1e6
                a+=x1*y2-x2*y1
            areas.append((round(abs(a)/2,2),i))
        print('  smallest',sorted(areas)[:8])
    except Exception as e:
        print('  err',e)
