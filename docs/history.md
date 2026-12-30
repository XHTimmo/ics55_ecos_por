# ICS55 双电源 POR 原型

## 第四版 · 分段 P+ POLY 电阻和 MOM 电容

`make rc` 生成网表、运行 22 组双电源瞬态、17 组独立检测和 17 组静态测试，并检查建议目标。`make rc-report` 重新检查现有结果。`make check` 仍然用于第三版。详细假设见 [RC 物理实现评估](RC.md)。

## 第三版 · 温度补偿双电源 POR

理想无源器件版本的顶层为 `ics55_por_precision`。保持 1.2 V Core、3.3 V IO、公共地和低有效 Core 输出的接口，50 fF 负载。保留第二版用于对照。

```spice
* 还需加载社区模型库的 MOS 和 BJT 角，如 tt_mos 和 tt_bjt
.include 'analog/por.sp'
.include 'analog/precision.sp'
Xpor vdd12 vdd33 0 rst_n ics55_por_precision
```

`pr_detect` 由 IO 供电。两只不同发射极面积、不同偏置电流的垂直 PNP 产生两个 VBE。电阻加权与 PMOS 差分比较器利用 VBE 和 ΔVBE 的温度特性补偿门限。比较器控制电阻支路产生迟滞。Core 采样电阻经过 OD33 隔离开关，减少单路掉电反灌。两路标志均在 IO 域，通过串联 OD33 NMOS 合并到 Core 域。5 MΩ 和 2.7 pF 定时，快速掉电时另有电容保持的放电支路。Core 失电时输出无驱动保证。

### 仿真与复现

`make check` 从头运行下列测试并汇总，`make report` 读取已有 CSV 检查目标。模型路径配置见下文。Icarus Verilog 使用本机 `$(COMMUNITY)/iv/usr`，也可用 `make behavior IVERILOG=iverilog IVFLAGS= VVP=vvp`。

| 命令 | 输出与覆盖 |
|---|---|
| `make detector` | `build/detect/results.csv`，135 组。5 个 MOS 角 × 3 个 BJT 角 × 3 个温度 × 3 个 IO 电压。Core 固定 1.2 V 扫 IO，再固定 IO 扫 Core，约 100 µs 斜坡 |
| `make transient` | `build/precision/results.csv`，462 组。第二版的 366 组使用 TT BJT，另加 FF、SS MOS 和 BJT 的高低温边界组合 96 组。保持时间加长以覆盖约 10 µs 延时 |
| `make standby` | `build/standby/results.csv`，61 组。TT BJT，60 个 MOS、温度、电压边界组合加典型点。149 µs 测静态电流，单轨断电约 98 µs 后测反灌，再切换到 1 GΩ 对地和 10 pF 负载约 548 µs 后测残压 |
| `make behavior` | `models/ics55_por_precision_mv.sv` 与 `tests/por_mv_tb.sv`，检查上电顺序、迟滞、失效复位和中断延时 |

### 第三版结果与限制

以下为社区模型原理图级结果。门限和电流目标沿用方案建议。`report.py` 对这些目标和功能测试结果作检查，释放延时仅报告范围。

| 测量 | TT、27 °C、1.2/3.3 V | 全部相关测试范围 | 参考目标 |
|---|---:|---:|---:|
| Core 独立上升检测 | 0.948 V | 0.9119～0.9741 V | 0.90～1.00 V |
| Core 独立下降检测 | 0.854 V | 0.8393～0.8842 V | 0.80～0.90 V |
| IO 独立上升检测 | 2.680 V | 2.6046～2.7380 V | 2.60～2.80 V |
| IO 独立下降检测 | 2.489 V | 2.4474～2.5736 V | 2.40～2.60 V |
| 两路稳态电流之和 | 3.806 µA | 3.163～4.635 µA | ≤ 5 µA |
| 合并有效至复位释放 | 约 9.81 µs（快上电） | 8.29～13.18 µs | 标称 10 µs |

完整电路在 6 µs 欠压斜坡下的输出复位点为 Core 0.8099～0.8605 V、IO 2.4041～2.5719 V。快速上电可能出现内部标志短暂翻转。`*_at_flag_V` 是首次采样到标志为高时的电压，不能用来推算稳态门限。两路共用 PNP 偏置，实际电源顺序也会影响检测点。`precision` 中的电流取第一次欠压前 1 µs，包含定时器充电尾段。其 `*_off_nA` 为快速断电后约 2～3 µs 的反向峰值，和 `standby` 的稳态读数分开使用。

行为模型的 `core_mv` 和 `io_mv` 是 16 位无符号毫伏输入，`rst_n` 是逻辑输出。模型按典型门限和固定惯性延时工作，任一路跌破下降门限即取消释放。失电和未知输入按逻辑复位处理。模型未覆盖短脉冲的模拟响应、反灌、PVT 和跨域电气特性。

电阻电容仍为理想元件，最大电阻达 46 MΩ，需评估可实现面积、漏电和匹配。IO 欠压复位点距建议下限最少仅约 4 mV。社区 ngspice 忽略部分 PNP 和 OD33 参数（例如 `gap1`、`gap2`、`bex`、`aigs`），需用正式模型复核温漂。尚无失配统计、无源角、器件应力、版图和后仿真签核。

## 第二版 · MOS 阈值检测对照

`analog/por.sp` 提供双电源顶层，端口顺序为 Core、IO、公共地、低有效复位。输出由 Core 供电，测试负载为 50 fF。

```spice
.include 'analog/por.sp'
Xpor vdd12 vdd33 0 rst_n ics55_por_dual
```

| Core 检测 | IO 检测 | rst_n |
|---|---|---|
| 通过 | 通过 | 延时后升至 Core 电平 |
| 通过 | 未通过 | 拉低 |
| 未通过且 Core 仍能驱动 | 任意 | 拉低 |
| Core 无电 | 任意 | 无有效逻辑电平保证 |

`rst_n` 供 Core 域使用。各时钟域接入时需处理复位释放同步。未提供独立的 3.3 V 复位输出。两路电源均需共地。

## 电路

- `por_core_detect` 通过分压、NMOS 和电阻正反馈检测 1.2 V 电源。
- `por_io_detect` 使用 `nmod3p3_lp` 和 `pmod3p3_lp` 检测 3.3 V 电源，反馈和输出下拉均留在 IO 域。
- `io_ok` 只驱动 OD33 NMOS `Xcross` 的栅极。漏极由 Core 域电阻上拉，Core 反相器恢复逻辑极性。IO 无电时 `io_bad` 被上拉。Core 域 NAND 合并两路状态，`inhibit` 可直接通过 `Xclamp` 下拉输出。
- `por_release` 在两路都通过后经 1 MΩ 和 1 pF 充电。任一路失效时清除定时电容，输出 NOR 同时异步复位。延迟按 RC 及反相器翻转点决定。极短跌落可能无法完全放电。

## 仿真

本机执行 `python3 dual.py`。其他环境可设置 `COMMUNITY` 指向含 `model/ngspice/ICsprout_55LLULP1225_V1p1_hsp.lib` 的社区模型目录，设置 `NGSPICE` 指向 ngspice 可执行文件。本机使用 ngspice 44.2 和 hsa 兼容模式。模型不随项目分发。

`build/dual/results.csv` 汇总 360 组边界组合和 6 组典型条件。边界取 TT、FF、SS、FNSP、SNFP 五个 MOS 角，−40、27、125 °C，Core 1.08/1.32 V，IO 2.97/3.63 V。两路各自的 ±10% 是探索范围，需按正式可靠性要求确认。典型条件为 TT、27 °C、1.2/3.3 V。每个组合测试 Core 先上、IO 先上和同时上电，线性上电时间取 0.1 或 100 µs，先上电的一路到顶后等待 4 µs 再启动另一路。

每组依次测试 IO 降至 1.2 V、IO 断电、Core 降至 0.45 V 和 Core 断电，每次均单独恢复。欠压下降时间为 6 µs，断电下降时间为 100 ns，恢复均为 100 ns。使用二阶 Gear 积分，断电斜坡每 1 ns 设置 PWL 点。

从 Core ≥ 0.4 V 起，以瞬时 Core 的 50% 判断复位边沿。检查 5 次释放与 4 次复位的窗口、每次释放时两路检测均通过且合并信号已连续有效至少 100 ns、平台末段高低电平。Core 完全断电后另查输出残压。每个目录保留 `test.cir`、`log`、`edges.txt` 和 `wave.dat`。边沿记录为时间（µs）、Core 和 IO 电压。波形列依次为时间（秒）、Core、IO、core_ok、io_ok、good、rst_n、Core 和 IO 电源电流（安培，供电时为负）。

CSV 中 `*_trip_V` 为首次本地检测信号上升过半时的对应电源电压，`*_assert_V` 为该路欠压时复位输出下降过半的电源电压，`*_uA` 为首次欠压前 1 µs 的平均电流。快上电时动态响应影响测量，请用慢上电结果估计门限。

保留单电源实例 `Xpor vdd12 0 rst_n ics55_por`。执行 `python3 verify.py` 可跑独立的 90 组单电源回归，结果为 `build/results.csv`。

## 适用边界

功能检查没有规定门限精度或功耗上限。MOS 阈值随工艺和温度变化，必须结合下游电路的最低工作电压确定是否需要基准电压与比较器。当前电阻、电容为理想器件。ngspice 忽略 OD33 模型的 aigs、wjtsswgd、jtsswdw 等参数，另有 BSIM 参数告警。需用正式 PDK 和支持的仿真器复核。未验证掉电反灌电流、器件端电压可靠性、失配、无源工艺角、噪声、短毛刺和版图寄生，不能据此签核流片。
