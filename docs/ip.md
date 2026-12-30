# P3E 与 P3D-R5 硬宏工程评审包

**签核阻塞。** 当前候选供授权环境中的物理集成、接口和验证评审使用。禁止据此承诺上电复位可靠性或流片合格。[P3E 状态](../reports/ip/status.json)、[P3D-R5 状态](../reports/ip_r5/status.json) 与 [原理图实验](p3e.md) 分开记录。原 P2 交付快照没有被覆盖。

P3E 用于复核快速响应与布线寄生，P3D-R5 用于大面积匹配器件的对照。两者没有一版同时满足失配和快速后仿要求。不得将两版各自最佳结果合并为单一 IP 的规格。

## 接口和选型

宏名 `ics55_por_rc`，端序 `c io g rst`。Core 电源 1.2 V、IO 电源 3.3 V、共地。`rst` 是 Core 域低有效异步输出，Core 失电时没有可依赖的逻辑电平。每个目的时钟域单独实例化 `rtl/por_sync.v`，异步置复位、两拍同步释放。顶层必须复核时钟、恢复移除、负载、扇出、毛刺以及数字最低工作电压。宏不含 PAD、同步器、封环或顶层复位树。

数字功能仿真使用 `models/ics55_por_p3e_mv.sv` 和 `models/ics55_por_precision_mv.sv`。输入是 16 位毫伏值。根据 TT 分序慢斜坡和原回归首行选取 Core 947/854 mV、IO 2726/2536 mV 和 9932 ns 延时。这是逻辑近似，不表达斜率、寄生、失配或断电模拟行为。综合示例 `rtl/por_top.v` 使用 `rtl/ics55_por_rc.v` 黑盒。P3D-R5 使用 `models/ics55_por_p3dr5_mv.sv`，对应 Core 954/837 mV、IO 2723/2471 mV、9931 ns。P2、P3E、P3D-R5 的端口和物理宏名相同，只加载一版。不可混用同名 GDS、LEF、CDL 和仿真网表。

## 交付内容

| 位置 | 内容 |
|---|---|
| `dist/ics55_ecos_por-p3e-preview-source.tar.gz` | 独立白名单 `ip.files` 中的源文件、测试、文档、汇总数据和包状态。保留历史 P2 文件供基线重建 |
| `dist/ics55_ecos_por-p3e-preview-internal.tar.gz` | 授权环境内部使用，含工艺相关视图、仿真记录、局部工具路径和数字映射证据 |
| `build/ip_p3e/analog/xschem/` | 22 张候选原理图及符号。根目录 `analog/xschem/` 仍属 P2 |
| `build/ip_p3e/build/physical/` | `core.gds`、`core.spice`、`core.cdl`、`ics55_por_rc.lef`、`ics55_por_rc.lib` 和 `ports.json`。另含五角完整和降阶寄生网表 |
| `build/ip_p3e/build/` | 标准单元功能模型、同步器综合网表、16 角 STA 日志和 Xschem 导出结果 |

P3D-R5 的独立归档使用文件名前缀 `ics55_ecos_por-p3dR5-preview`，候选目录改为 `build/ip_p3dR5/`。其余层次与 P3E 相同。两种归档的源码及对照报告共享，`IP_STATUS.json` 和内部视图分别对应文件名标识的方案。

以 P3E 为例，同版两个归档解至同一个父目录，合并到 `ics55_ecos_por-p3e-preview/`。先在归档所在目录运行 `sha256sum -c ics55_ecos_por-p3e-preview-*.tar.gz.sha256`，再在合并目录内执行 `sha256sum -c source.sha256 internal.sha256` 及 `python3 ip_check.py`。原厂模型、KPEX 适配副本、完整标准单元库和规则库均不在包内。测试网表含本地文件路径，复建时使用生成脚本。交付许可参见 [NOTICE.md](../NOTICE.md)。

## 复建与验收

1. `make ip-test` 只需 Python 3.10+、Make、Icarus Verilog 和 Yosys。它验证行为模型、同步器、综合回放和冻结报告。
2. 按 [P3E 验证流程](p3e.md) 重跑原理图及失配检查。`make ip-build` 在独立目录生成候选物理视图、块级验证、五角提取、后仿、同步器映射和回放。依赖见 [环境说明](verification.md)。同一输出目录只能串行复建。
3. `python3 ip_check.py` 验证工程证据完整性并列出阻塞项。`make ip-signoff` 对仍有阻塞项的候选返回非零。通过本地检查也不能替代工艺方和芯片级签核。
4. `make ip-package` 在有完整本地构建结果和授权工具的环境执行。重建原理图与版图，检查 GDS 图形异或、标签、接口和十个提取拓扑，复测数字回放，分包后在干净目录验摘要并回归。工程评审包允许携带失败记录。源包内的 `IP_STATUS.json` 标明限制。`make package` 和 `make evidence` 仍是历史 P2 命令。

选择 P3D-R5 时，在 `make ip-build`、`make ip-package`、`make ip-signoff` 后加 `IP_VARIANT=p3dR5`，直接运行校验脚本时使用 `python3 ip_check.py --r5`。原理图扩展矩阵用 `python3 p3e_check.py all --r5`。同一版本的两批失配对照可按以下顺序运行，脚本将保留失败数据，回放不满足要求时退出码非零。

```sh
make map
python3 optimize.py baseline
python3 optimize.py validate p3e p3dR5
for name in p3e p3dR5; do
    for first in 1001 2001; do
        python3 p3e_mc.py --name "$name" --first "$first"
        python3 p3e_replay.py --name "$name" --first "$first"
    done
done
```

## P3D-R5 对照

- 368 × 264 µm，面积 0.097152 mm²，26 张 Xschem 图、313 个器件和 270 个电气网络。社区块级 DRC、天线和 LVS 通过，ERC 仍有 8 条提示，其中 4 条 POWER 无 GROUND 路径、2 条 nTap 和 2 条 nWell。工艺方尚未确认。
- [原理图主矩阵](../reports/p3dR5/compare.csv) 35/65 组满足门限和恢复。[18 条前后仿轨迹](../reports/ip_r5/summary_core.csv) 边沿及电平正常，但不能据此判断下降门限。[五角快速后仿](../reports/ip_r5/post.csv) 的功能及恢复为 17/20，完整判据为 0/20。typ、cworst、rcbest 的 3 µs 跌落未通过功能检查。典型角 10 µs 时 IO 已降至约 2.374 V 才复位。
- [第一批完整路径失配](../reports/p3dR5/mc_replay.csv) 100/100 通过，[第二批](../reports/p3dR5/mc_replay_2001.csv) 97/100 通过。第二批 2031、2056、2084 号 IO 复位点低于 2.40 V。裸检测器两批分别为 99/100、97/100。两批采用不同随机种子，检测器以外的器件均为名义值，失配测试只施加 TT、27 ℃、6 µs 单路跌落，未模拟布局梯度或晶圆统计分布。

## P3E 实测结果和边界

- 宏边界 368 × 288 µm，面积 0.105984 mm²，原点和 MET4 接口以 LEF 为准，JSON 坐标单位 nm。Liberty 只描述接口。新增 MOM 分两排布局，偏置抽头引出到独立总线。Xschem 核对 331 个器件。独立重建的 GDS 在 33 层图形和 35 个文本标签上一致。
- 629 条块级 DRC、28 条天线规则无标记，LVS 匹配。未带封环，50 条芯片级规则未执行。6 条 ERC 仍需处置，包含 Rlead 支路的 2 条 POWER 无 GROUND 路径、两个垂直 PNP 的 nTap 接地，以及 Core、IO 保持支路的两条 nWell 未接电源。未删除规则或代为豁免。应由工艺方复核结偏置、反灌及过驱可靠性。
- [完整提取](../reports/ip/connectivity.csv) 与 [1 ps 降阶](../reports/ip/reduced.csv) 五角均为 331 器件、267 个电气网络。沿用 P2 的 MOM 标记和衬底提取限制。后仿使用降阶网表，未对降阶误差作全频签核。
- [18 条轨迹](../reports/ip/summary_core.csv) 含 3 条前仿和 15 条后仿，TT、27 ℃、50 fF、10 µs 斜坡及三种上电顺序，均通过边沿和电平检查。RTL、通用网表及 9T 映射网表分别回放 18 条，采用零延迟功能模型。[16 角 STA](../reports/ip/timing.csv) 仅为 50 MHz 理想时钟下同步器寄存器间路径，最小建立与保持裕量分别为 19.3778 和 0.06876 ns。
- [五角快速后仿](../reports/ip/post.csv) 在 TT、27 ℃、50 fF 下使用 1、3、6、10 µs 跌落。20/20 通过边沿和恢复检查，15/20 同时通过两路门限。1 µs 跌落时全部 5 个互连角的两路复位点均过低。采用比较器局部 MET4 走线并将迟滞开关移到对应输出级旁，typ 角 1 µs 跌落的 Core/IO 复位点从首版布线的 0.711/1.914 V 提升至 0.774/2.234 V，仍低于 0.80/2.40 V 下限。3 µs 跌落时由 0.800/2.328 V 提升至 0.822/2.440 V。不得把原理图 65/65 外推到实际版图。
- [局部失配](../reports/p3e/mc_replay.csv) 仅 10/100 通过完整判据，[第二批](../reports/p3e/mc_replay_2001.csv) 为 12/100，独立裸检测器存在额外边沿。现版本需要解决输入失调和寄生延迟，重新执行失配与后仿闭环。尚缺工艺方 ERC 处置和系统最低工作电压、最大容性负载、允许跌落斜率及最小可检测脉宽的确认。
