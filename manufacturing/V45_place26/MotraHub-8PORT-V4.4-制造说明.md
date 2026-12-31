# MotraHub-8PORT V4.5（place26）制造说明

日期：2026-12-31  
版本基准：**V4.5 / place26**（Git tag `v4.5.0` 的 PCB/原理图，制造包按 `v4.5.1` 收口）  
PCB SHA-256：`55ba68982bc63e36f9f1497a3277fc371894534fde88670d4826f149fec07efd`  
根原理图 SHA-256：`c92e03349ffca87d1f42b60a8d19493a3ca4bd228467a752e4a8b6ffcef973b7`  
`PORT_CH1_8.kicad_sch` SHA-256：`ccf1d20c2564af6a0733bb96dcb3f8c1e0bba6a8cf168dbd5e1e061bb444a87c`  
`MCU_CH32V307.kicad_sch` SHA-256：`b0564988287a2f5896dbe424f6570571e91e2ed6601407d0495c9fb28dfcb6cc`  
`PWR_INPUT_PD_MUX.kicad_sch` SHA-256：`f1f3f51f0d3505f6a1f94a83aeb2de5c6efb42b1bddfaa6f93f5b74043237a60`  

**作废声明**：place08 ZIP（UART 网名错位）已作废；place09–place21、V4.4 place22 为历史发布包；**V4.5 place26 为当前打样基线**；旧 V4.2 制造包不得用于本板。  
**防错拿旧包**：工程内 Gerber/BOM/CPL 文件名仍沿用 `MotraHub-8PORT-V4.4-*`；上传板厂时务必只选 **`manufacturing/V45_place26/`** 或 **`output/MotraHub-8PORT-V4.5_place26_release.zip`**，不要误传 `manufacturing/V44_place22/`。板面丝印仍为 `MOTRA-8PORT V4.4 160x130`（本轮不改丝印板名）。

## 1. 叠层、工艺与阻抗

- 4 层，名义板厚 1.6 mm，板框 160×130 mm；叠层按嘉立创 **JLC04161H-3313**：F.Cu 0.035 / PP 0.0994 / In1.Cu(GND) 0.0152 / Core 1.265 / In2.Cu(PWR/3V3) 0.0152 / PP 0.0994 / B.Cu 0.035；**外层 1 oz、内层 0.5 oz，不升铜厚**。
- 中间层：**In1 整面 GND**（参考/回流/屏蔽，面积 19220.7 mm²）；**In2 整面 3V3 电源平面**（18684.3 mm²）。F.Cu 高速优先，B.Cu 为 20V_BUS 电源铜带并保留 GND 覆铜。
- 表面处理：本包 `job.gbrjob` 的 `Finish` 字段为 `HASL`（未细分有铅/无铅）。板上有 0.5 mm 间距 LQFP-100（U1）、WSON-12（U21）、HTSSOP-16-1EP（U10–U17），**强烈建议下单选无铅喷锡（LF-HASL）或沉金（ENIG）**；若在板厂选择 ENIG/无铅工艺，请在下单页与制板备注中明确，正式投产前以板厂工程确认与 3D/DFM 预览为准。
- 禁止盘中孔、POFV、盲埋孔；板内过孔 0.3 mm 钻孔 / 0.6 mm 焊盘。
- 阻抗控制目标：**USB_DP/USB_DM 90 Ω ±10%**（F.Cu 0.18 mm，主参考 In1 GND）；**RS-422 差分 100 Ω ±10%**（0.15 mm，2D 估算约 96–103 Ω、贴下限）。**下单备注必须写明 JLC04161H-3313、4 层 1.6 mm、外层 1 oz/内层 0.5 oz，并请板厂按场解/阻抗条核对 USB 90 Ω 与 RS-422 100 Ω**；本包 2D 估算不作为达标结论。
- 板边/四角 GND 缝合过孔；F.Cu/B.Cu GND 覆铜 0.5 mm 间距；B.Cu GND 面积 14587.8 mm²（V4.5 局部绕行后比 V4.4 减少 36.6 mm²，In1 GND 不变）。

## 2. V4.5（place26）相对 V4.4（place22）的制造相关变更

1. **端口 OVP 分压**：`R36–R43` 由 191 kΩ 改为 **215 kΩ 1% 0603**（`0603WAF2153T5E`，LCSC **C22954**，8 只）；`R5=191k/R6=10k`（C22932）保持，`R44–R51=10k` 保持。TPS26600 上升 OVP 典型 26.78 V（min 26.33 V、max 27.56 V）> LM74800-Q1 max 25.47 V；恢复典型 24.75 V（min 24.41 V）。
2. **20V_BUS 避让 U22**：保留 x=15 串联桥（删除它会断开顶部 P0–P3），在 U22 右侧 `x=20.0`、`y=53.5..62.5` 做 B.Cu 3.0 mm 局部绕行；20V_BUS 铜皮不再与 U22 包围盒重叠，U22 焊盘正下方 B.Cu GND 恢复。USB_DP/USB_DM 未改走线，仍为 62.3619/62.3623 mm（差 0.0004 mm）。
3. **防呆丝印**：J2 旁 `USB DATA ONLY` / `NEEDS J3 20V`；J13 旁 `SWD 3V3` / `NO J3 20V`，均为 0.8 mm F.Silkscreen，无压焊盘。
4. **一致性修正**：Y1 的 PCB Value 同步为 `8MHz 12pF SMD3225-4P`；FID1–FID3 标记为 board-only。
5. **静态验证**：KiCad DRC 0 violations / 0 unconnected / 0 schematic parity；ERC 0；网表 parity 898/898 节点、261/261 网络、0 差异；236 footprints / 1070 pads / 1881 tracks / 642 vias / 4 zones。

### 2.1 单供电与首板关键实测

- **J2 USB-C 仅数据，无 5 V 预供电**：单插 J2 时 MCU 不上电；烧录/进 ISP 必须同时给 J3 XT30 上 20 V，或仅用 J13 SWD 3V3 针脚供电，**严禁 J13 3V3 与 J3 20 V 同时供电**。
- **M22**：J3 上电 20 V 后 50–500 ms 内实测 PE7（EXT_EN）是否可靠拉高且不振荡。
- **OVP**：20–24 V 调压不应误触发 LM74800/TPS26600；升至 >25.5 V 时确认前级 LM74800 先动作（TPS 最小 OVP 26.33 V）。
- **USB HS**：8 口带载启停时 J2 USB HS（480 Mbps）应稳定不掉线。
- **满载电源**：8 口限流约 0.57–0.61 A/口，加板载 3V3 折算输入电流接近 5 A；**满载必须配 20 V / 6 A（120 W）及以上适配器**；首板实测 F2、Q3/Q4、TPS26600 温升及 F2 压降（F2 额定 8 A，按 80% 降额持续 ≤6.4 A）。

## 3. 制造文件清单（manufacturing/V45_place26/）

- `gerbers/`：12 文件（F/B_Cu、GND、PWR、F/B_Mask、F/B_Silkscreen、F/B_Paste、Edge_Cuts、job.gbrjob）；由 KiCad 9.0.9 从 V4.5 place26 PCB 导出；B_Paste 为空白层，SMT 仅顶面。
- `drill/`：**分拆的 `-PTH.drl`（738 孔）和 `-NPTH.drl`（22 孔）**，各附钻孔图 PDF，另有 `-drill.rpt`；避免 MixedPlating 被误识别，NPTH 定位孔/安装孔不会被误电镀。
- `output/`：`-BOM.csv`、`-BOM-flat.csv`、`-BOM-SMT.csv`、`-THT_manual.csv`、**重新从 V4.5 PCB 导出的 `-CPL.csv`（217 行，Val 与 BOM 一致）**、`-Schematic.pdf`、`-测试点表.*`、`-制造说明.md`。
- 注意：`-Assembly.pdf` 为历史装配示意图，本轮未重新生成；贴片坐标与料值以 `CPL.csv` + `BOM-SMT.csv` 为准。

## 4. 贴装/检验要点

- BOM 64 组 / 229 refs：SMT 217、THT/手工 12；按 BOM-SMT 贴装；DNP 不贴；H1–H4 安装孔、FID1–FID3 不贴不列 BOM/CPL。
- 关键料号：F2 `0451008.MRL`（C142876，2410，8 A/125 V）；R36–R43 `0603WAF2153T5E`（**C22954**，215 kΩ 1%）；C100–C119 `CC0402KRX7R8BB104`（C105883）；Y1 `CF4008M00012001`（C7294546）；D44 `LM4040BELT-3.0`（C5267759）；C9/C10 `0603J0500180JCT`（C2258823）。
- CPL 217 行，原点为 PCB 左上角，Y 向下为正，全部 Top；F2 位于 (150.5, 49.5) 旋转 90°，封装 `Fuse_2410_6125Metric`；已由 V4.5 PCB 重新导出，`R36–R43=215k`、`Y1=8MHz 12pF SMD3225-4P`，与 BOM-SMT 逐项一致。
- 关键丝印/方向：J3 极性（+ 靠近 J3.2、− 靠近 J3.1，本体开口朝右）；J2 数据口标记；J2/J13 防呆丝印；P4–P7 已对齐下排 J9–J12；8 口 LED COMM/ACT 与 `NON-STANDARD 20V RJ45 / NOT PoE - DO NOT CONNECT TO SWITCH`；U59/U1 1 脚、J2/J3 开口方向、Q3/Q4 与二极管阴极线需在贴片厂 3D 预览中再肉眼确认。
- 不承诺带电热插拔；首板上电按 `docs/V4.4-首板上电检查单.md` 与测试点表执行；未填仪器校准/未实测不得签通过。

## 5. 下单前仍需执行

1. 板厂 DFM/阻抗核对：RS-422 0.15 mm 与 USB 0.18 mm 均需 JLC04161H-3313 场解/阻抗条确认。
2. 表面处理统一：当前 `job.gbrjob` 为 `HASL`；下单建议无铅 HASL 或 ENIG，若选 ENIG 需在订单/制板备注统一（本制造包未擅自改 job 字段）。
3. 独立 Gerber 查看器复看与板厂确认；3 个 Mark 点为板内 Mark，若贴片厂要求工艺边由板厂加边。
4. 受控 WARN：C109 3V3 焊盘距 pin11 2.779 mm（>2 mm）、C110 GND 过孔 1.266 mm、C111 GND 过孔 1.634 mm（>1 mm）、C118 GND 过孔 1.700 mm；8 MBaud/5 m 误码、3V3 纹波/瞬态、F2 压降/温升待首板实测。
5. 六类分析（热/PI/SI/降额/WCCA/FMEA）与安规/EMC 路径尚未全部闭环；首板实测 M1–M36 尚未执行；本包不宣称首板通过。
