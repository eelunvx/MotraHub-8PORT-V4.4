import pcbnew,sys
b=pcbnew.LoadBoard(sys.argv[1]); xs=[];ys=[]
for d in b.GetDrawings():
    if d.GetLayer()==pcbnew.Edge_Cuts:
        for p in (d.GetStart(),d.GetEnd()):
            xs.append(pcbnew.ToMM(p.x)); ys.append(pcbnew.ToMM(p.y))
print('edge centerline bbox',round(min(xs),4),round(min(ys),4),round(max(xs),4),round(max(ys),4),'size',round(max(xs)-min(xs),4),round(max(ys)-min(ys),4),'segments',len([d for d in b.GetDrawings() if d.GetLayer()==pcbnew.Edge_Cuts]))
