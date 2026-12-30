import pcbnew, json, sys
path=sys.argv[1]; out=sys.argv[2]
b=pcbnew.LoadBoard(path)
def mm(v): return round(v/1e6,4)
texts=[]
for d in b.GetDrawings():
    if d.GetClass()=='PCB_TEXT':
        layer=b.GetLayerName(d.GetLayer())
        if 'Silk' in layer:
            bb=d.GetBoundingBox()
            texts.append({'text':d.GetText(),'layer':layer,'x':mm(d.GetPosition().x),'y':mm(d.GetPosition().y),'x1':mm(bb.GetLeft()),'y1':mm(bb.GetTop()),'x2':mm(bb.GetRight()),'y2':mm(bb.GetBottom()),'size':mm(d.GetTextHeight())})
refs=[]
for fp in b.GetFootprints():
    t=fp.Reference()
    layer=b.GetLayerName(t.GetLayer())
    if t.IsVisible() and 'Silk' in layer:
        bb=t.GetBoundingBox(); p=t.GetPosition()
        refs.append({'ref':fp.GetReference(),'layer':layer,'x':mm(p.x),'y':mm(p.y),'x1':mm(bb.GetLeft()),'y1':mm(bb.GetTop()),'x2':mm(bb.GetRight()),'y2':mm(bb.GetBottom())})
json.dump({'board_texts':texts,'ref_texts':refs},open(out,'w'))
print('board_texts',len(texts),'ref_texts',len(refs))
