# MotraHub-8PORT V4.4（place25）制造说明

日期：2026-12-31  
版本冻结：place25（cleanup/v4.4-u1-fanout-s2，试改第 2 阶段）；PCB SHA-256 `95d358fcb830de6cfb44b5e9600b2505defc609a70f07953be84ec90992e57c2`；根原理图 SHA-256 `c92e03349ffca87d1f42b60a8d19493a3ca4bd228467a752e4a8b6ffcef973b7`；`MCU_CH32V307.kicad_sch` SHA-256 `b0564988287a2f5896dbe424f6570571e91e2ed6601407d0495c9fb28dfcb6cc`；`PWR_INPUT_PD_MUX.kicad_sch` SHA-256 `f1f3f51f0d3505f6a1f94a83aeb2de5c6efb42b1bddfaa6f93f5b74043237a60`。  
**作废声明**：place08 ZIP（UART 网名错位）已作废；place09–place20 为历史迭代；place21/place22 为历史基线；place23/place24 为待验收分支包；place25 为 U1 扇出局部试改第 2 阶段分支包；旧 V4.2 制造包不得用于本板。


- **place25（本轮）：U1 底部/右侧/顶端/内部普通信号过孔栅格整理（试改第 2 阶段）**
  - 在 place24 stage-1 基础上新增 11 个普通信号过孔吸附到 0.5 mm 栅格，入射短走线按 45°/水平/垂直重接；U1 周边受检普通信号过孔对齐数 16/50 → 27/50（place23 基线 1/50）；剩余 23 个因邻域拥挤保留原位。
  - 锁定网络不变：GND/3V3 及去耦局部回路、OSC、USB、RS-422 差分对、20V_BUS、STATUS_LED；关键网络长度逐网与 place24 一致（USB_DP=USB_DM=62.362 mm，差 0.000 mm）。
  - 复验：DRC 0/0、ERC 0、parity 898/898 节点/261 网络/0差异；236 footprints/1070 pads/2465 tracks/643 vias/4 zones；非 45° 段 313→313 不变。
  - 本版 Gerber/钻孔已由 place25 板重新导出到 `manufacturing/V44_place25/`；BOM/CPL/装配图/原理图 PDF/测试点表因封装/原理图未变沿用 place24。
- **place24（上轮）：U1 左侧/左下普通信号过孔栅格整理（试改第 1 阶段）**
  - 将 U1 左侧/左下 16 个普通信号过孔吸附到 0.5 mm 统一栅格，入射短走线按 45°/水平/垂直重接；该区域普通信号过孔栅格对齐数 0/30 → 16/30；剩余 11 个因邻域被焊盘/走线/去耦过孔阻挡保留原位。
  - 锁定网络不变：GND/3V3 及去耦局部回路、OSC、USB、RS-422 差分对、20V_BUS、STATUS_LED；关键网络长度逐网与 place23 一致（USB_DP=USB_DM=62.362 mm，差 0.000 mm）。
  - 复验：DRC 0/0、ERC 0、parity 898/898 节点/261 网络/0差异；236 footprints/1070 pads/2452 tracks/643 vias/4 zones；非 45° 段 313→313 不变。
  - 本版 Gerber/钻孔已由 place24 板重新导出到 `manufacturing/V44_place24/`；BOM/CPL/装配图/原理图 PDF/测试点表因封装/原理图未变沿用 place23。
- **place23（上轮）：布线 45° 整理**
  - 基于 place22 基线对 423 段非 45° 信号走线做 45°/水平/垂直规整；全板非 45° 段 758→335（保护网络保持原几何）。
  - 关键网络不变：USB_DP/USB_DM=62.362 mm（差 0.000 mm）；20V_BUS/RS-422/3V3/GND 等长度与 place22 一致。
  - 局部修补：`STATUS_LED` 绕开 C9/C109/U1；`U2.6` GND 焊盘实心铺铜连接；Y1 附近 `(65.1,64.1)` 增加 1 个 GND 缝合过孔消除铺铜孤岛。
  - 复验：DRC 0/0、ERC 0、parity 898/898 节点/261 网络/0差异；236 footprints/1070 pads/2427 tracks/643 vias/4 zones。

## 1. 叠层与板厂要求

- 4 层，名义 1.6 mm，板框 160×130 mm；叠层按嘉立创 **JLC04161H-3313**：F.Cu 0.035 / PP 0.0994 / In1.Cu(GND) 0.0152 / Core 1.265 / In2.Cu(PWR/3V3) 0.0152 / PP 0.0994 / B.Cu 0.035；外层 1 oz、内层 0.5 oz，**不升铜厚**。中间层：**In1 整面 GND（参考/回流/屏蔽）**、**In2 整面 3V3 电源平面**；F.Cu 高速优先，B.Cu 为 20V_BUS 低速/电源铜带并保留 GND 覆铜。
- 阻焊/丝印：按 Gerber；板名 `MOTRA-8PORT V4.4 160x130`；表面处理当前 PCB/job 为 `HASL`，如改沉金须先书面统一并重导出 Gerber/job，本包不擅自更改。
- 禁止盘中孔、POFV、盲埋孔；过孔 0.3 mm 钻孔 / 0.6 mm 焊盘（板内）。
- 阻抗控制目标：USB HS 差分 90 Ω ±10%；RS-422 差分 100 Ω ±10%。place13/14 起 USB 线宽 0.18 mm；RS-422 0.15 mm（2D 估算 99.8–103.2 Ω，另一缩放口径约 96–100 Ω，贴下限，**WARN：待板厂 JLC04161H-3313 场解/阻抗条确认**）；板边/四角 GND 缝合过孔；Q4 4 A 细颈 1.7 mm（place14 由 1.3 mm 加宽），下游 2.0/2.5/3.0 mm 铜带；USB_DM 等长差 0.001 mm；F.Cu/B.Cu 均保留 GND 覆铜（0.5 mm 间距）。
- place16：U1 本地 C108–C111 由 0201 改 0402；C100–C107、C112–C119 保持 0402；全板 20 颗去耦全部 0402，无 0201。
- place17：Y1 改 CF4008M00012001（8 MHz/12 pF/SMD3225-4P，LCSC C7294546），OSC_IN/OSC_OUT 顶层直连；C9/C10 改 18 pF 50 V NP0 0603（LCSC C2258823）；新增 D44 LM4040BELT-3.0（SOT-23，LCSC C5267759）对 EXT_ADC 3.0 V 钳位；新增 FID1–FID3 三个 1 mm 铜/2 mm 开窗 Mark。
- **place18：F2 由 1206 改 2410 8A**
  - 料号 **Littelfuse 0451008.MRL**（8 A / 125 V，LCSC **C142876**，451 系列，I²t 20.23 A²s，分断 50 A，冷阻约 5.6 mΩ）。对比原 0685T8000-01 1206 8A 63V、I²t 8 A²s：封装载流/焊接面积更大，I²t 和分断电压更高。
  - 本地封装 `CTRL-8PORT:Fuse_2410_6125Metric`：推荐焊盘 **2.45×2.95 mm/端**、gap 1.96 mm、中心距 4.41 mm（Littelfuse 451/453 推荐焊盘）；中心仍在 (150.5, 49.5)，旋转 90°，F2 不贴丝印位号（仅装配图/CPL 定位）。
  - 输入：J3 3.0 mm 走线直接进入 F2.1 焊盘，**删除原 1.5 mm+1.5 mm 输入细颈**；输出：F2.2 → 2.0 mm 到 D2 分支保持，F2.2 右/左出 **2.2 mm F.Cu** 至 7 个 0.3/0.6 mm 过孔簇（`(147.7,46.3..48.1)` 4 个 + `(147.0,46.6..47.8)` 3 个），经 **2.4 mm B.Cu 竖段 + 2.5 mm B.Cu 母线**至 141,48.1；过孔簇放在 F2 左侧空白区，避开 B.Cu 的 CHASSIS_GND 竖线 x=154.2；原 1.7 mm 端子细颈已不存在。
  - 首板仍按 M17 实测 F2 压降/温升；8 A 额定按 80% 降额，持续电流建议 ≤6.4 A。
- **place19：J3 XT30 方向与极性修正**
  - 官方 AMASS XT30PW-M 标准极性：**pin1=GND（−）、pin2=+（20V）**；本地封装丝印与原理图 J3 引脚网络已同步修正，不再沿用旧版 `pin1=EXT_CONN_VBUS / pin2=GND` 的错误定义。
  - J3 PCB 放置：中心 `(146.7, 70.0)`，旋转 `-90°`（等价 270°，相对旧版 rot90 旋转 180°）；J3.1=GND 焊盘 `(146.7,70.0)`，J3.2=EXT_CONN_VBUS 焊盘 `(146.7,65.0)`；定位孔 `(156.7,62.0)/(156.7,73.0)`；连接器本体位于板内、插口朝右板边，前端丝印线距板边约 0.09 mm。
  - 输入走线：J3.2 (146.7,65.0) → (150.5,61.3) → F2.1 (150.5,51.705)，全程 F.Cu 3.0 mm；F2 及其后级铜带保持不变。
  - 首板上电接线：**+20V 接 J3.2，GND 接 J3.1**；详见 `docs/V4.4-place19-J3-XT30方向与极性修正报告.md`。
- **place21（本轮）：P4–P7 丝印对齐**
  - 下排 J9–J12 旋转 180° 后 RJ45 本体中心相对上排镜像左移 7.12 mm；原 `P4–P7` 丝印仍按上排坐标 x=48/80/112/144 放置，偏右 7.12 mm。
  - 仅移动 4 个 F.Silkscreen 文字：P4/P5/P6/P7 的 x 由 48/80/112/144 改为 **40.88/72.88/104.88/136.88**（−7.12 mm），y=123.0 不变；不动任何焊盘、走线、过孔、铺铜、网络或原理图。
  - 复验：DRC **0/0**（4 条已知 parity 警告不变）、ERC **0**、网表 parity **898/898 节点、261/261 网络、0 差异**；全板几何/铺铜/制造统计与 place20 完全一致；除 `F_Silkscreen.gto` 与时间戳外，其余 Gerber/钻孔与 place20 一致；见 `docs/V4.4-place21-P4-P7丝印对齐报告.md`。
  - place21 PCB SHA-256：`592eca9af4a7bb7967b5ca1f54eafbded879a524f52f7f9ec41a8ac8124910a8`；原理图 SHA-256 不变。
- **place20：悬空三角重复走线清理**
  - 删除 R20–R27（16 个 RX 端接焊盘）、R36–R40（5 个 OVP 分压焊盘）、R116.1、R120.1 共 **23 处悬空三线汇聚点的 69 条 F.Cu 冗余走线（约 75.1 mm）**；保留所有有效焊盘/过孔/走线和铺铜。
  - 删除后重灌 4 个 zone：F.Cu GND 面积 **14339.88 → 14356.16 mm²（+16.28 mm²）**；其余 3 个 zone 面积不变；见 `docs/V4.4-place20-悬空三角走线清理报告.md`。
  - 版本冻结 SHA-256：PCB `b7219e0cd2d760fef55c2d5e86f7fa8e40dfce2e9cfcec6481666227bbde284a`；根原理图 `c92e03349ffca87d1f42b60a8d19493a3ca4bd228467a752e4a8b6ffcef973b7`；`MCU_CH32V307.kicad_sch` `b0564988287a2f5896dbe424f6570571e91e2ed6601407d0495c9fb28dfcb6cc`；`PWR_INPUT_PD_MUX.kicad_sch` `f1f3f51f0d3505f6a1f94a83aeb2de5c6efb42b1bddfaa6f93f5b74043237a60`。
- 8×RJ45 上下 4+4 贴边；J2 USB-C 16 SMD + 4 PTH 屏蔽脚，手工焊/选择性焊，不进 SMT CPL/钢网；J3 XT30、J4 SYNC、J5–J12 RJ45 为 THT。

## 2. 制造文件清单（manufacturing/V44_place21/）

- `gerbers/`：12 文件（F/B Cu、GND、PWR、F/B Mask、F/B Silkscreen、F/B Paste、Edge.Cuts、job），Protel 扩展名；由 KiCad 9.0.9 从最终 place21 PCB 导出；**B_Paste 为空白层**，SMT 仅顶面。
- `drill/`：PTH、NPTH、钻孔图 PDF、`MotraHub-8PORT-V4.4-drill.rpt`。
- `output/`：`MotraHub-8PORT-V4.4-BOM*.csv`、`-CPL.csv`、`-THT_manual.csv`、`-测试点表.*`、`-制造说明.md`、`-Schematic.pdf`、`-Assembly.pdf`。
- 根目录 `README.md`、`MANIFEST-SHA256.txt`、`reference/firmware_upstream/`、`reference/V4.2-BOM.csv`。

## 3. 贴装/检验要点

- BOM 63 组 / 229 refs：SMT 217、THT/手工 12；按 BOM-SMT 贴装；DNP 不贴；H1–H4 安装孔、FID1–FID3 不贴不列 BOM/CPL。
- 料号：F2 `0451008.MRL`（C142876，2410）；C100–C119 `CC0402KRX7R8BB104`（C105883）；Y1 `CF4008M00012001`（C7294546）；D44 `LM4040BELT-3.0`（C5267759）；C9/C10 `0603J0500180JCT`（C2258823）。
- CPL 217 行，原点为 PCB 左上角，Y 向下为正，全部 Top；F2 位于 (150.5, 49.5) 旋转 90°，封装 `Fuse_2410_6125Metric`；与 BOM-SMT 逐项核对。
- 关键丝印：U59 方向/1 脚、U1 1 脚、**J3 极性（+ 靠近 J3.2、− 靠近 J3.1，本体开口朝右）**、J2 数据口标记、**P4–P7 已对齐下排 J9–J12 本体（place21）**、8 口 LED COMM/ACT、`NON-STANDARD 20V RJ45 / NOT PoE - DO NOT CONNECT TO SWITCH`；F2 位号在板面丝印保留 `F2` 字样，封装内 ref 隐藏。
- 不承诺带电热插拔；首板上电按 `docs/V4.4-首板上电检查单.md` 与 `output/MotraHub-8PORT-V4.4-测试点表.*` 执行；未填仪器校准/未实测不得签通过。M31 38.9 V 注入为限流 ≤1 mA 受控验证（D44 3.0 V 钳位，理论 ≤3.2 V）。

## 4. 下单前仍需执行

1. 板厂 DFM/阻抗核对：RS-422 0.15 mm 2D 估算 99.8–103.2 Ω（另一口径约 96–100 Ω），贴 100 Ω 下限；USB 90 Ω 与 RS-422 100 Ω 均需板厂 JLC04161H-3313 场解/阻抗条确认，不以本包 2D 估算作为达标结论。
2. 表面处理统一：当前 PCB/job 为 HASL；如采用沉金（ENIG），须重导出 Gerber/job 并在下单备注统一。
3. 独立 Gerber 查看器复看与板厂确认（本包仅 KiCad 导出与 DRC/ERC 静态验证，无 DRC 豁免项）；3 个 Mark 点为板内 Mark，若贴片厂要求工艺边，由板厂/贴片厂加边。
4. 受控 WARN：C109 3V3 焊盘距 pin11 2.779 mm（>2 mm）、C110 GND 过孔 1.266 mm、C111 GND 过孔 1.634 mm（>1 mm）、C118 GND 过孔 1.700 mm、G2 首板 8 MBaud/5 m 误码测试、L1 首板 3V3 纹波/瞬态验证、F2 首板压降/温升确认；RS-422 阻抗靠下限。
5. 六类分析（热/PI/SI/降额/WCCA/FMEA）与安规/EMC 路径尚未全部闭环；首板实测（M1–M36）尚未执行；本包不宣称首板通过。
