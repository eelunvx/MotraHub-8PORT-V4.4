import csv, json, math, re
G=json.load(open('audit/V44_place09_final_full.json'))
pads={}
for p in G['pads']:
    pads[(p['ref'],str(p['num']))]=p
vias=G['vias']
def getpad(spec):
    # handle 'J5.4/J5.5' -> primary J5.4, secondary note
    primary=spec.split('/')[0].strip()
    m=re.match(r'([A-Za-z]+\d+)\.([A-Za-z0-9]+)',primary)
    if not m: raise ValueError(spec)
    return pads[(m.group(1),m.group(2))]
def nearest_gnd(x,y):
    best=None
    for v in vias:
        if v['net']!='GND': continue
        d=math.hypot(v['x']-x,v['y']-y)
        if best is None or d<best[0]: best=(d,v)
    return best
rows=list(csv.DictReader(open('../MotraHub-8PORT-V4.2/output/MotraHub-8PORT-V4.2-测试点表.csv',encoding='utf-8-sig')))
out=[]; miss=[]
for r in rows:
    r=dict(r)
    spec=r['测试点焊盘']
    try: tp=getpad(spec)
    except Exception as e: miss.append((r['序号'],spec)); continue
    ts=spec.split('/')[0].strip()
    x,y=tp['x'],tp['y']; w=tp['x2']-tp['x1']; h=tp['y2']-tp['y1']
    r['测试点焊盘']=ts
    r['坐标X_mm']=f'{x:.2f}'; r['坐标Y_mm']=f'{y:.2f}'; r['焊盘尺寸_mm']=f'{w:.2f}x{h:.2f}'; r['层']='F.Cu'; r['实际网络']=tp.get('net') or ''
    ref=r['参考端/地焊盘']
    if ref.startswith('最近 GND 过孔'):
        d,v=nearest_gnd(x,y)
        r['参考端/地焊盘']=f"最近 GND 过孔({v['x']:.2f},{v['y']:.2f})"
        r['参考端X_mm']=f"{v['x']:.2f}"; r['参考端Y_mm']=f"{v['y']:.2f}"; r['参考端尺寸_mm']='0.6x0.6'; r['参考端网络']='GND'
        r['测量/备注']=re.sub(r'地距 [0-9.]+ mm',f'地距 {d:.2f} mm',r['测量/备注'])
        r['测量/备注']=re.sub(r'参考距 [0-9.]+ mm',f'参考距 {d:.2f} mm',r['测量/备注'])
    elif ref:
        rp=getpad(ref)
        r['参考端X_mm']=f"{rp['x']:.2f}"; r['参考端Y_mm']=f"{rp['y']:.2f}"; r['参考端尺寸_mm']=f"{rp['x2']-rp['x1']:.2f}x{rp['y2']-rp['y1']:.2f}"; r['参考端网络']=rp.get('net') or ''
        d=math.hypot(rp['x']-x,rp['y']-y)
        r['测量/备注']=re.sub(r'参考距 [0-9.]+ mm',f'参考距 {d:.2f} mm',r['测量/备注'])
    # note secondary pin if slash
    if '/' in spec:
        sec=getpad(spec.split('/')[1].strip())
        r['测量/备注']=f"双引脚并联；第二引脚 {spec.split('/')[1].strip()} 坐标({sec['x']:.2f},{sec['y']:.2f})；"+r['测量/备注']
    r['测量/备注']=r['测量/备注'].replace('V4.2','V4.4')
    out.append(r)
cols=list(rows[0].keys())
with open('output/MotraHub-8PORT-V4.4-测试点表.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); w.writerows(out)
with open('output/MotraHub-8PORT-V4.4-测试点表.md','w',encoding='utf-8') as f:
    f.write('# MotraHub-8PORT V4.4 测试点表（由 V4.4 PCB 实测坐标生成）\n\n')
    f.write('说明：坐标原点为 PCB 左上角 (0,0)，单位 mm，X 向右、Y 向下；所有坐标来自 `MotraHub-8PORT-V4.4.kicad_pcb` 焊盘中心/最近 GND 过孔。\n\n')
    f.write('| '+' | '.join(cols)+' |\n|'+'|'.join(['---']*len(cols))+'|\n')
    for r in out:
        f.write('| '+' | '.join(str(r[c]) for c in cols)+' |\n')
print('rows',len(out),'missing',miss)
for r in out:
    if r['序号'] in ('1','2','3','5','7','17','25','27','28','29','30','33','34','35'):
        print(r['序号'],r['测试点焊盘'],r['坐标X_mm'],r['坐标Y_mm'],r['实际网络'],'| ref',r['参考端/地焊盘'],r['参考端X_mm'],r['参考端Y_mm'])
