import pcbnew, re
src='/work/audit/V44_opt23_ref.kicad_pcb'
out='/work/audit/V44_blank.kicad_pcb'
b=pcbnew.LoadBoard(src)
mp={0:0,1:7,2:1,3:2,4:3,5:4,6:5,7:6}
pat=re.compile(r'^U([0-7])_(TX|RX)$')
items={}
for name,n in list(b.GetNetInfo().NetsByNetcode().items()):
    nm=n.GetNetname()
    if pat.match(nm): items[nm]=n
for name,n in items.items(): n.SetNetname('TMP_'+name)
for name,n in items.items():
    m=pat.match(name); old=int(m.group(1)); sig=m.group(2)
    n.SetNetname(f'U{mp[old]}_{sig}')
# remove zones first (cache tuple; avoid list() wrapper issue)
zs=b.Zones()
for i in range(len(zs)-1,-1,-1):
    b.Remove(zs[i])
# remove drawings
ds=b.GetDrawings()
for i in range(len(ds)-1,-1,-1):
    b.Remove(ds[i])
# remove tracks last
ts=b.GetTracks()
for i in range(len(ts)-1,-1,-1):
    b.Remove(ts[i])
rect=pcbnew.PCB_SHAPE(b)
rect.SetShape(pcbnew.SHAPE_T_RECT)
rect.SetLayer(pcbnew.Edge_Cuts)
rect.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(0), pcbnew.FromMM(0)))
rect.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(160), pcbnew.FromMM(130)))
rect.SetWidth(pcbnew.FromMM(0.1))
b.Add(rect)
for fp in b.GetFootprints():
    fp.SetPosition(pcbnew.VECTOR2I(0,0))
    fp.SetOrientationDegrees(0)
b.Save(out)
print('saved',out,'footprints',len(b.GetFootprints()),'nets',len(b.GetNetInfo().NetsByNetcode()))
