import csv, json, math, re
G=json.load(open('audit/V44_place10_final_full.json'))
pads={(p['ref'],str(p['num'])):p for p in G['pads']}
vias=G['vias']
def getpad(spec):
    m=re.match(r'([A-Za-z]+\d+)\.([A-Za-z0-9]+)',spec.strip())
    return pads[(m.group(1),m.group(2))]
def nearest_gnd(x,y):
    best=None
    for v in vias:
        if v['net']!='GND': continue
        d=math.hypot(v['x']-x,v['y']-y)
        if best is None or d<best[0]: best=(d,v)
    return best
rows=list(csv.DictReader(open('../MotraHub-8PORT-V4.2/output/MotraHub-8PORT-V4.2-测试点表.csv',encoding='utf-8-sig')))
meta={
 '1':('M3','A2/A3','直流电压/断电对地电阻','DMM 直流档；断电档测 J3.1–J3.2；接地夹 J3.2'),
 '2':('M17','A3/C4','直流压降','DMM 直流档跨 F2.1–F2.2；参考就近 GND 过孔'),
 '3':('M3','A3','直流电压','DMM 直流档；接地夹就近 GND 过孔'),
 '4':('M11/M12','A5/B4/C4','直流母线电压/纹波','DMM；纹波用示波器短地弹簧；参考就近 GND 过孔'),
 '5':('M1/M2','A4/A8','直流电压/纹波','DMM；纹波用示波器短地弹簧'),
 '6':('M4','A8','开关频率/峰值（高压）','示波器 ≥500 MHz；10× 高压探头 + 短地弹簧；就近 GND 过孔'),
 '7':('M5','A8','自举差分电压','高压差分/隔离探头跨 C83.1–C83.2；禁止以 GND 为参考'),
 '8':('M11(B)','B4','采样记录（不称引脚直测）','DMM；距 U17.1 约 9 mm，仅作 20V_BUS 采样'),
 '9':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '10':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '11':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '12':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '13':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '14':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '15':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '16':('M13','B5/C2','端口输出直流电压','DMM；接地夹就近 GND 过孔'),
 '25':('M27','B8','串阻压降/3.3 V TTL 电平','示波器/ DMM；短地弹簧；3.3 V TTL 非 RS-422'),
 '26':('M27','B8','钳位/共地检查','DMM 二极管/电阻档；断电测'),
 '27':('M29','A1/C5','对地电阻/蜂鸣（应高阻）','DMM 电阻档；断电测；禁止在 EP 打 GND 孔'),
 '28':('M30','A1/C3/C5','EP 导通电阻 + 热像','DMM 导通；热像仪固定布点；≤1 Ω'),
 '29':('M30','C3','仅热像布点（开关节点）','仅热像仪；严禁夹 GND 夹/万用表接地'),
 '30':('M30','C3','仅热像布点（开关节点）','仅热像仪；严禁夹 GND 夹/万用表接地'),
 '31':('M9','A7/B6','直流电压（≤22 V 正常监测）','DMM；禁止 >22 V/38.9 V 注入'),
 '32':('M8','A6/B3','直流电压（下拉核查）','DMM；先测 R98.1 再上 20 V'),
 '33':('M10','A5/B3','使能电平','DMM/示波器；阶段 A≈0 V，阶段 B≈3.3 V'),
 '34':('M6','A8/B6','反馈电压','DMM 直流档；稳态≈0.8 V'),
 '35':('M17','C4','直流压降（F2 前后）','DMM 跨 F2.1–F2.2；与 F2.2 一起记录'),
}
for n in range(17,25):
    meta[str(n)]=('M16','C2','远端直流电压（pin4/pin5 并联）','DMM；pin4/pin5 同网，单列 pin5 坐标；接地夹就近 GND 过孔')
out=[]
for r in rows:
    r=dict(r); i=r['序号']; spec=r['测试点焊盘']; primary=spec.split('/')[0].strip()
    tp=getpad(primary); x,y=tp['x'],tp['y']
    r['测试点焊盘']=primary
    r['坐标X_mm']=f'{x:.2f}'; r['坐标Y_mm']=f'{y:.2f}'
    r['焊盘尺寸_mm']=f"{tp['x2']-tp['x1']:.2f}x{tp['y2']-tp['y1']:.2f}"; r['层']='F.Cu'; r['实际网络']=tp.get('net') or ''
    # second pin
    secinfo=''
    if '/' in spec:
        sp2=spec.split('/')[1].strip(); p2=getpad(sp2)
        secinfo=f"{sp2} ({p2['x']:.2f},{p2['y']:.2f})"
        r['测量/备注']=f"双引脚并联，第二引脚 {sp2} 坐标({p2['x']:.2f},{p2['y']:.2f})；"+r['测量/备注'].split('；记录近端')[0] if '记录近端' in r['测量/备注'] else r['测量/备注']
    r['第二测试点']=secinfo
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
    m,sop,nature,probe=meta[i]
    r['M编号']=m; r['SOP步骤']=sop; r['测量性质']=nature; r['探针接法/接地方式']=probe
    r['测量/备注']=r['测量/备注'].replace('V4.2','V4.4')
    if i=='35': r['测量/备注']=r['测量/备注'].replace('pin5 坐标见备注；','')
    out.append(r)
cols=['序号','M编号','SOP步骤','网络/信号','用途','测试点焊盘','坐标X_mm','坐标Y_mm','焊盘尺寸_mm','层','实际网络','第二测试点','参考端/地焊盘','参考端X_mm','参考端Y_mm','参考端尺寸_mm','参考端网络','测量性质','探针接法/接地方式','测量/备注']
with open('output/MotraHub-8PORT-V4.4-测试点表.csv','w',newline='',encoding='utf-8-sig') as f:
    w=csv.DictWriter(f,fieldnames=cols,extrasaction='ignore'); w.writeheader(); w.writerows(out)
with open('output/MotraHub-8PORT-V4.4-测试点表.md','w',encoding='utf-8') as f:
    f.write('# MotraHub-8PORT V4.4（place10）测试点表\n\n')
    f.write(f'共 {len(out)} 数据行；坐标为 PCB 左上角 (0,0) 原点，单位 mm，X 向右、Y 向下；由最终 place10 PCB 焊盘与 GND 过孔重算。\n\n')
    f.write('字段覆盖：M 编号、SOP 步骤、pin5 单列第二测试点、测量性质、探针接法/接地方式、就近 GND 参考坐标；未测项目不得写成通过。\n\n')
    f.write('| '+' | '.join(cols)+' |\n|'+'|'.join(['---']*len(cols))+'|\n')
    for r in out: f.write('| '+' | '.join(str(r[c]) for c in cols)+' |\n')
print('rows',len(out))
for i in ['3','6','17','21','28','35']:
    r=out[int(i)-1]; print(i,r['M编号'],r['SOP步骤'],r['测试点焊盘'],r['坐标X_mm'],r['坐标Y_mm'],'ref',r['参考端/地焊盘'],r['参考端X_mm'],r['参考端Y_mm'])
