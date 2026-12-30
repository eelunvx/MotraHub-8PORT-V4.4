import pcbnew, sys
inp,out=sys.argv[1],sys.argv[2]
b=pcbnew.LoadBoard(inp)
# schematic mapping: U3->U1, U4->U2, ... U9->U7 (RX on pin2, TX on pin5)
fixes={}
for u in range(3,10):
    ch=u-2  # U3->1 ... U9->7
    fixes[('U%d'%u,'2')]='U%d_RX'%ch
    fixes[('U%d'%u,'5')]='U%d_TX'%ch
cnt=0
for fp in b.GetFootprints():
    ref=fp.GetReference()
    for p in fp.Pads():
        key=(ref,str(p.GetNumber()))
        if key in fixes:
            nm=fixes[key]
            net=b.FindNet(nm)
            if net is None:
                raise SystemExit('missing net '+nm)
            old=p.GetNetname()
            p.SetNet(net)
            cnt+=1
            print('FIX',ref,key[1],old,'->',nm)
print('total fixed',cnt)
b.Save(out)
