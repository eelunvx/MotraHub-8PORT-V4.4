import pcbnew, sys
b=pcbnew.LoadBoard(sys.argv[1])
for z in b.Zones():
    name=b.GetLayerName(z.GetLayer())
    try: area=z.GetFilledArea()/1e12
    except Exception as e: area=-1
    print(name,z.GetNetname(),round(area,1))
