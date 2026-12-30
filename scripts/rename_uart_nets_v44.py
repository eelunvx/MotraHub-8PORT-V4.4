import pcbnew, sys
inp,out=sys.argv[1],sys.argv[2]
b=pcbnew.LoadBoard(inp)
mp={'U7':'U1','U1':'U2','U2':'U3','U3':'U4','U4':'U5','U5':'U6','U6':'U7'}
items=[]
for old,new in mp.items():
    for sig in ('RX','TX'):
        n=b.FindNet(f'{old}_{sig}')
        if n is None: raise SystemExit('missing '+old+sig)
        items.append((n,f'{old}_{sig}',f'{new}_{sig}'))
for n,old,new in items:
    n.SetNetname('__TMP__'+old)
for n,old,new in items:
    n.SetNetname(new)
print('renamed',len(items),'nets')
for n,old,new in items:
    print(' ',old,'->',n.GetNetname())
b.Save(out)
