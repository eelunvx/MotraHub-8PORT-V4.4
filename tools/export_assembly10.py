import pcbnew,json
b=pcbnew.LoadBoard('/work/MotraHub-8PORT-V4.4.kicad_pcb')
def mm(v): return round(v/1e6,4)
out=[]
for fp in b.GetFootprints():
 if fp.GetAttributes() & pcbnew.FP_BOARD_ONLY: continue
 bb=fp.GetBoundingBox(False,False)
 out.append({'ref':fp.GetReference(),'val':fp.GetValue(),'layer':'B' if fp.IsFlipped() else 'F','x':mm(fp.GetPosition().x),'y':mm(fp.GetPosition().y),'x1':mm(bb.GetLeft()),'y1':mm(bb.GetTop()),'x2':mm(bb.GetRight()),'y2':mm(bb.GetBottom()),'attr':int(fp.GetAttributes())})
json.dump(out,open('/work/audit/V44_place10_components.json','w'))
print('components',len(out))
