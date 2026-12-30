# MotraHub-8PORT V4.4（place25 U1 扇出试改第 2 阶段分支 / cleanup-v4.4-u1-fanout-s2）

日期：2026-12-31  
状态：**可打样工程包（非首板实测放行）**；place08–place21 为历史迭代，place22（`main` / `v4.4.0`）为当前主线基线，place23/place24 为待验收分支。  
唯一固件标准：`https://github.com/AsterTrack/AsterTrack`（当前可复现 `main` `8c19ffd`；不改源码）。  
产品边界（方案 A）：REV_1_0+ 相机、UART SOF 同步、J3 XT30 20 V 单电源、8 口 20 V 直出、无逐口 5 V 预检、无 USB-C PD 供电。


## 最新（place25 / 分支 cleanup/v4.4-u1-fanout-s2，试改第 2 阶段）

- 在 place24 stage-1 基础上扩展 U1 **底部/右侧/顶端/内部**普通信号扇出：新增 **11 个**过孔吸附到 **0.5 mm 栅格**，入射短走线按 45°/水平/垂直重接；U1 周边受检普通信号过孔对齐数 **16/50 → 27/50**（place23 基线 1/50）。
- 锁定项不动：GND/3V3 及其去耦局部回路、OSC、USB、RS-422 差分对、20V_BUS、`STATUS_LED`；关键网络长度逐网与 place24 完全一致（USB_DP=USB_DM=62.362 mm，差 0.000 mm）。
- 静态复验：**DRC 0/0**、**ERC 0**、**网表 parity 898/898 节点、261/261 网络、0 差异**；236 footprints / 1070 pads / 2465 tracks / 643 vias / 4 zones；非 45° 段 313→313 不变。
- PCB SHA-256：`95d358fcb830de6cfb44b5e9600b2505defc609a70f07953be84ec90992e57c2`；报告见 `docs/V4.4-place25-U1扇出过孔局部整理报告-第2阶段.md`；对比图 `audit/place25_u1_before_after.png`。
- 制造输出：`manufacturing/V44_place25/` 重新生成 Gerbers/钻孔；发布包 `output/MotraHub-8PORT-V4.4_place25_release.zip`；证据 `audit/V44_place25_*`。
- 本分支尚未合并到 `main`；剩余 23 个普通信号过孔需局部拆线重排，列为可选深改阶段。下节 place24 为第 1 阶段记录。

## 上一轮（place24 / 分支 cleanup/v4.4-u1-fanout，试改第 1 阶段）

- 在 place23 基础上只整理 **U1 左侧/左下普通信号扇出过孔**：16 个过孔吸附到与 LQFP-100 引脚间距一致的 **0.5 mm 栅格**，入射短走线按 45°/水平/垂直重接；该区域普通信号过孔栅格对齐数 **0/30 → 16/30**。
- 锁定项不动：GND/3V3 及其去耦局部回路、OSC、USB、RS-422 差分对、20V_BUS、`STATUS_LED`；关键网络长度逐网与 place23 完全一致（USB_DP=USB_DM=62.362 mm，差 0.000 mm）。
- 静态复验：**DRC 0/0**、**ERC 0**、**网表 parity 898/898 节点、261/261 网络、0 差异**；236 footprints / 1070 pads / 2452 tracks / 643 vias / 4 zones；非 45° 段 313→313 不变。
- PCB SHA-256：`af1af988662ccca603f550d072599e892be391969d17c2faa6e7d1377ef28514`；报告见 `docs/V4.4-place24-U1扇出过孔局部整理报告.md`；对比图 `audit/place24_u1_before_after.png`。
- 制造输出：`manufacturing/V44_place24/` 重新生成 Gerbers/钻孔；发布包 `output/MotraHub-8PORT-V4.4_place24_release.zip`；证据 `audit/V44_place24_*`。
- 本分支尚未合并到 `main`；剩余 11 个普通信号过孔因邻域拥挤保留原位，下一阶段需局部拆线重排。下节 place23 为上一轮分支记录。

## 上轮（place23 / 分支 cleanup/v4.4-routing）

- 基于 place22 基线（`main` / tag `v4.4.0`）做**分区整理 + 必要局部修补**：423 段非 45° 信号走线规整为 45°/水平/垂直，全板非 45° 段由 758 降到 335（含保护网络原有斜线 + 13 段受限保留）。
- 关键网络保持不变：USB_DP/USB_DM=62.362 mm（差 0.000 mm）；RS-422、20V_BUS、3V3/GND 等长度逐网与 place22 一致；仅新增 1 个 GND 缝合过孔（Y1 附近 `(65.1,64.1)`）并修正 `STATUS_LED`/`U2.6` 局部连接。
- 静态复验：**DRC 0/0**、**ERC 0**、**网表 parity 898/898 节点、261/261 网络、0 差异**；236 footprints / 1070 pads / 2427 tracks / 643 vias / 4 zones。
- PCB SHA-256：`4eaffa9807505d14802abe131e2dbe3432f97675c8a786700c475acaa4865cef`；报告见 `docs/V4.4-place23-布线45度整理报告.md`。
- 制造输出：`manufacturing/V44_place23/` 重新生成 Gerbers/钻孔；发布包 `output/MotraHub-8PORT-V4.4_place23_release.zip`；证据 `audit/V44_place23_*`。
- 本分支尚未合并到 `main`；是否合并/打 tag 待确认。下节 place22 为 `main` 首版基线记录。

## 本轮（place22）改动与结果

- **J2 USB-C 方向修正**：place21 的 J2 位于 `(5.3,58.0) rot90`，封装本地 `+y` 开口方向映射到板内 `+x`，虽然焊盘靠板边但插口朝板内。place22 将 J2 移到 `(3.65,58.0) rot270`，开口朝左板外；官方 3D 模型复核壳体伸出板边、插口与金色触点朝向正确。
- **J2 局部重布**：重布 USB_CC1/CC2、VBUS_SENSE、DP/DM 与 GND 显式路径；CHASSIS_GND 新壳环绕开 NPTH 并恢复全板壳环；删除旧局部壳环与冲突丝印，同步本地封装库。U22 附近避开 B.Cu 20V_BUS（x≈13.5..16.5）禁布区。
- **USB 等长**：USB_DP/USB_DM 均 62.362 mm，差 0.000 mm；DM 增加三组 U 形波纹补偿 DP 的 U 形绕线。
- **静态复验**：DRC **0 violations / 0 unconnected**；ERC **0 violations**；网表 parity **898/898 节点、261/261 网络、0 差异**；236 footprints / 1070 pads / 1877 tracks / 642 vias / 4 zones。
- **PCB SHA-256**：`0a01d9968eca93dc1e518279b4f93dd8f61814e409156989f9fd8134aae86171`；原理图 SHA-256 不变。
- **制造文件**：重新导出 Gerber/钻孔到 `manufacturing/V44_place22/`；新增 `docs/V4.4-place22-J2 USB-C方向与USB布线修正报告.md`。
- **布线策略复盘**：原脚本为逐网络 A*，缺拐弯/层偏好/通道规划，是“横七竖八”的诱因；本轮仅修正 J2 区域，全板全局重布另列下一轮（详见报告第 3 节）。

## 上轮（place21）改动与结果

- **P4–P7 丝印对齐**：下排 J9–J12 旋转 180° 后，RJ45 本体中心相对上排镜像左移 7.12 mm；原 P4–P7 丝印偏右 7.12 mm；已将 P4/P5/P6/P7 的 x 改为 **40.88/72.88/104.88/136.88**（−7.12 mm），y=123.0 不变；未改铜层/网络/原理图。
- **复验**：place21 DRC **0/0**、ERC **0**、parity **898/898 节点、261/261 网络、0 差异**；PCB SHA-256 `592eca9af4a7bb7967b5ca1f54eafbded879a524f52f7f9ec41a8ac8124910a8`。

## 上轮（place20）改动与结果

- **悬空三角重复走线清理**：删除 R20–R27（16 个 RX 端接焊盘）、R36–R40（5 个 OVP 分压焊盘）、R116.1、R120.1 共 **23 处悬空三线汇聚点的 69 条 F.Cu 冗余走线（约 75.1 mm）**；重灌 4 个 zone，F.Cu GND 面积 **14339.88 → 14356.16 mm²（+16.28 mm²）**；F.Cu GND 之外 3 个 zone 面积不变。
- **静态复验**：DRC **0 violations / 0 unconnected**；ERC **0 violations**；全量网表 parity **898/898 节点，261/261 网络，0 差异**；版图 1070 pads / 1874 tracks / 644 vias / 236 footprints。

## 上轮（place19）改动与结果

- **J3 XT30 方向与极性修正**：恢复官方 AMASS XT30PW-M 极性 **pin1=GND（−）、pin2=EXT_CONN_VBUS（+20V）**；本地封装丝印、原理图 J3 网络、PCB 焊盘网络同步修正。
- **PCB 放置**：J3 由 `(157.5,65) rot90` 改为 `(146.7,70) rot270`（旋转 180°）；本体位于板内、插口朝右板边，前端丝印线距板边 0.09 mm；定位孔 `(156.7,62)/(156.7,73)` 在板内。
- **输入走线**：重新布 F.Cu 3.0 mm：J3.2 `(146.7,65)` → `(150.5,61.3)` → F2.1 `(150.5,51.705)`；F2 2410 与后级铜带不变。
- **接插件复查**：30 个本地封装与 KiCad 官方库批量对比，除 XT30 外未发现第二例 `+`/`−` 文字对调；J2 USB-C、J5–J12 RJ45、J4/J13 排针无同类方向错误。

## 更早轮次（place18 及以前）

- **F2 保险丝升级为 2410 8A**（place18）：`0451008.MRL`（8A/125V，I²t 20.23 A²s，LCSC C142876），推荐焊盘 2.45×2.95 mm/端，中心 (150.5,49.5) 旋转 90°；输入 3.0 mm 直进 F2.1，F2.2 去 B.Cu 母线改为 2.2 mm F.Cu → 7 个 0.3/0.6 mm 过孔簇 → 2.4 mm B.Cu 竖段 → 2.5 mm B.Cu 母线。
- **place17**：Y1 3225-4P（CF4008M00012001）、C9/C10 18 pF、D44 LM4040BELT-3.0 钳位、FID1–FID3 Mark、20 颗 0402 去耦。
- **place16**：U1 本地 C108–C111 由 0201 改 0402；全板 20 颗去耦全部 0402，无 0201。

## 目录导航

| 路径 | 内容 |
|---|---|
| `MotraHub-8PORT-V4.4.kicad_pcb/.kicad_sch`、5 子图、`lib/` | V4.4 place23 根工程（cleanup 分支） |
| `docs/V4.4-place23-布线45度整理报告.md` | 本轮 45° 整理、局部修补、关键网络保持与验证证据 |
| `docs/V4.4-place22-J2 USB-C方向与USB布线修正报告.md` | place22 基线 J2 USB-C 方向修正、局部重布、等长与布线策略复盘 |
| `docs/V4.4-place21-P4-P7丝印对齐报告.md` | 上轮 P4–P7 丝印左移 7.12 mm 与完整验证证据 |
| `docs/V4.4-place20-悬空三角走线清理报告.md` | place20 的 23 处/69 条冗余走线清理、重灌铜与验证证据 |
| `docs/V4.4-place19-J3-XT30方向与极性修正报告.md` | J3 方向/极性修正（place21 继承） |
| `docs/V4.4-place18-F2保险丝2410改版报告.md` | F2 2410 改版（place21 继承） |
| `docs/V4.4-ICD与接口控制文档.md`、`V4.4-固件与源码基线说明.md` | 电源/接口/UART 映射/同步边界与上游 8c19ffd 基线 |
| `docs/V4.4-检测判据与测量链台账.md`、`V4.4-首板上电检查单.md` | 判据、M31 限流验证、M17 F2 压降与上电 SOP |
| `docs/V4.4-设计说明与评审闭环矩阵.md`、`V4.4-需求到判据追溯矩阵.md` | 需求→设计→验证闭环 |
| `output/`、`manufacturing/V44_place23/` | place23 制造文件、测试点表、PDF、BOM/CPL/报告 |
| `audit/V44_place23_*` | 本轮 DRC/ERC/几何/文本/渲染/parity/网表/制造审计证据 |
| `reference/firmware_upstream/` | 上游源码关键文件与 SHA256SUMS |

## 仍为 OPEN / WARN（禁止写成通过）

- 板厂 DFM/阻抗条、独立 Gerber 查看器复看、表面处理（PCB/job 为 HASL，如改沉金须书面统一）：OPEN（下单前执行）。
- 阻抗：USB 目标 90 Ω、RS-422 目标 100 Ω；RS-422 0.15 mm 2D 估算 99.8–103.2 Ω（另一口径约 96–100 Ω），贴 100 Ω 下限，待板厂场解/阻抗条与首板 TDR/误码确认。
- L1：C109 3V3 焊盘距 pin11 2.779 mm（>2 mm）；C110 GND 过孔 1.266 mm、C111 GND 过孔 1.634 mm（>1 mm）；C118 GND 过孔 1.700 mm。
- G2：8 MBaud/5 m 误码测试待首板；L1 3V3 纹波/瞬态待首板；F2 压降/温升按 M17 首板实测（8A 额定建议持续 ≤6.4A）。
- 首板实测（20 V 压降/温升、3V3 纹波、REV_1_0+ UART SOF 8 路同步、USB 眼图、误码、Y1 频偏、D44 钳位、校准台账）：未判定。

## 3D 模型路径修正（KiCad 10）

- 根 PCB 的 226 处 3D 模型路径由 `${KICAD9_3DMODEL_DIR}` 更新为 `${KICAD10_3DMODEL_DIR}`，匹配 Windows 上 KiCad 10 的 `3dmodels` 目录。
- 8 颗 RJ45 模型改为 `RJ45_Amphenol_RJHSE538X.step`；8 颗 HTSSOP-16 模型改为 `HTSSOP-16-1EP_4.4x5mm_P0.65mm_EP3.4x5mm.step`；本地封装库同步修改。
- 仅改 3D 模型引用，不碰铜层/焊盘/网络；修正后 **222/236** 个封装可解析到 KiCad 10 官方模型，其余 14 个为无精确模型的 4 个标准封装 + 10 个无引用封装（其中 7 个安装孔/Mark 点本来就应留空）。
- 详见 `docs/V4.4-place18-3D模型路径修正说明.md`。

## GitHub 首版基线（v4.4.0 / place22）

- 本仓库首版基线就是 **MotraHub-8PORT V4.4 place22**（tag `v4.4.0`），可直接从 `main` 分支获取完整工程。
- 主要入口：根目录 `MotraHub-8PORT-V4.4.kicad_pcb` / `.kicad_sch`，制造包 `manufacturing/V44_place22/`，发布压缩包 `output/MotraHub-8PORT-V4.4_place22_release.zip`，验证证据 `audit/V44_place22_*`。
- 旧迭代（place08–place21）保留在本地 `master` 历史分支，不进入 GitHub 首版；如需历史迭代版请单独创建 tag/分支。
- 公开发布前请按你的意愿补充 `LICENSE`（例如 MIT、CERN-OHL-S 或私有仓库不公开）；本首版默认按私有/自用工程保存。
