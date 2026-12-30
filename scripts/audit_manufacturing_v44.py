import pcbnew, json, sys, collections, math
pcb=sys.argv[1]; out=sys.argv[2]
b=pcbnew.LoadBoard(pcb)
res={}
bb=b.GetBoardEdgesBoundingBox()
res['board_bbox_mm']=[round(pcbnew.ToMM(bb.GetX()),3),round(pcbnew.ToMM(bb.GetY()),3),round(pcbnew.ToMM(bb.GetWidth()),3),round(pcbnew.ToMM(bb.GetHeight()),3)]
try:
    res['board_thickness_mm']=round(pcbnew.ToMM(b.GetDesignSettings().GetBoardThickness()),3)
except Exception as e: res['board_thickness_mm']=str(e)
# copper layers
res['copper_layers']=[b.GetLayerName(l) for l in b.GetEnabledLayers().CuStack()]
# pads/footprints
res['footprints']=len(list(b.GetFootprints()))
res['pads']=len(list(b.GetPads()))
# tracks/vias
tw=collections.Counter(); vias=collections.Counter(); lens=collections.defaultdict(float); ntracks=0
minw=999
for t in b.GetTracks():
    if isinstance(t,pcbnew.PCB_VIA):
        vias[(round(pcbnew.ToMM(t.GetWidth()),3),round(pcbnew.ToMM(t.GetDrillValue()),3))]+=1
    else:
        ntracks+=1; w=round(pcbnew.ToMM(t.GetWidth()),3); tw[w]+=1; minw=min(minw,w)
        lens[t.GetNetname()]+=pcbnew.ToMM(t.GetLength())
res['tracks']=ntracks; res['track_width_hist']={str(k):v for k,v in sorted(tw.items())}; res['min_track_width_mm']=minw
res['vias_total']=sum(vias.values()); res['via_hist']={f"{k[0]}/{k[1]}":v for k,v in sorted(vias.items())}
res['min_via_annular_mm']=min((w-d)/2 for w,d in vias)
# zones
zs=[]
for z in b.Zones():
    try: area=round(z.GetFilledArea()/1e12,1)
    except Exception: area=None
    zs.append({'net':z.GetNetname(),'layer':b.GetLayerName(z.GetLayer()),'area_mm2':area,'min_thickness':round(pcbnew.ToMM(z.GetMinThickness()),3)})
res['zones']=zs
# nets
res['net_count']=b.GetNetCount()
new_nets=sorted(n for n in lens if n.startswith('U') and (n.endswith('_RX') or n.endswith('_TX')))
res['uart_net_lengths_mm']={n:round(lens[n],1) for n in new_nets}
# test points from ledger (ref,pin expected net)
tp=[('J3','1',''),('F2','2',''),('U59','2',''),('C68','1',''),('L3','2',''),('U59','8',''),('C83','1',''),('C83','2',''),('C35','1',''),('R120','1',''),('R120','2',''),('D43','1',''),('U21','13',''),('U59','9',''),('Q3','9',''),('Q4','9',''),('R100','1',''),('R98','1',''),('U21','6',''),('U59','5',''),('F2','1','')]+[(f'D{i}', '1','') for i in range(3,11)]+[(f'J{i}','4','') for i in range(5,13)]
padmap=collections.defaultdict(list)
for fp in b.GetFootprints():
    for p in fp.Pads(): padmap[(fp.GetReference(),str(p.GetNumber()))].append(p.GetNetname())
tp_res=[]; miss=0
for r,pnum,_ in tp:
    nets=padmap.get((r,pnum))
    ok=bool(nets)
    if not ok: miss+=1
    tp_res.append({'ref':r,'pin':pnum,'ok':ok,'net':nets[0] if ok else None})
res['testpoint_checks']=tp_res; res['testpoint_missing']=miss
print(json.dumps(res,ensure_ascii=False,indent=1))
json.dump(res,open(out,'w'),ensure_ascii=False,indent=1)
