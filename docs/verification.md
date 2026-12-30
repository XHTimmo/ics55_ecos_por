# 验证与复建记录

## 环境和顺序

数字测试使用 GNU Make、Python 3.10+、Icarus Verilog、Yosys。物理环境使用 Python 3.12、KLayout 0.30.14、KLayout-PEX 0.11.1、NetworkX 3.7、Xschem 3.4.4、ngspice 44.2。另需可用的社区 `model/ngspice`、`tech/klayout`、`tech/kpex`、`pv/klayout` 和 Xschem 符号。`make timing` 需要 PDK 的 9T SVT Liberty、Yosys 0.68 和 OpenSTA。本机旧版 Yosys 0.49 在完整 9T Liberty 映射时异常退出，通用综合仍可使用它。配置见 `local.mk.example`。

在新目录内按顺序执行。不要并发运行会重写相同构建产物的任务。

```sh
make test
make schematic
make pex
make cosim-pex
make pvt
make mc
make timing
make replay gate-replay REPLAY_DIR=build/physical
```

使用归档时运行 `make evidence integration replay gate-replay mapped-replay`。`make evidence` 在修改源码前检查存档版本、逐文件哈希及关键报告。`make integration` 重建硬宏后比较 GDS、CDL、SPICE、LEF、Liberty、端口及归档 PEX 拓扑。`make collect` 仅用于维护者从完整运行重新冻结快照，会写入 `internal/`，发布前须先审阅 `reports/` 与构建目录的一致性。

## 模拟与失配

- 第四版是分段电阻原型。社区三端 MOM PCell 和提取规则支持的层组合不包括 M2～M6。P1 用 M1～M3 重算指长。P2 将两路比较器输入对和镜像管设为 5 × 5 µm，IO、Core 前馈电容指长分别为 19、25.5 µm。硬宏含 250 段 P+ POLY、12 个三端 MOM、2 只垂直 PNP 和 41 只 MOS。P2 不继承第四版的门限测试结论。
- `mismatch.py` 只对两路检测电路做 TT、27 °C 局部抽样。社区模型的全局随机参数会造成实例共用随机数，所以脚本在 `build/` 副本中为每个实例注入可重放的独立标准正态参数，保留模型内尺寸系数。按实例路径、样本号固定种子，每批重复首个样本。`all` 同时启用 MOS、电阻和 PNP 失配。`mos`、`res`、`pnp` 各 16 组用于排查来源，不能与 100 组主样本合并计数。MOM 为 mr=1，工艺文档要求失配拟合使用 mr=2，因此本轮不启用 MOM 失配。
- `reports/p1_mismatch.csv` 和 `reports/p2_mismatch.csv` 使用种子 1～100，`reports/holdout.csv` 使用 1001～1100。`reports/v4_mismatch.csv` 是早期对照。物理失配相关性、梯度、器件空间分布和晶圆批次未标定。此分析不是代工厂统计角或良率签核。
- `pvt.py` 用 P2 原理图重复 22 组早期电源激励，包含两路各自欠压、完全掉电、恢复和不同上电顺序。BJT 固定 TT。`wave.py` 的 18 组测试采用另一套 10 µs 斜坡、两次独立欠压和 50 fF 负载。三个顺序分别为同时启动、IO 先启动和 Core 先启动，先上电时两路起始时刻相差 11 µs。`reports/trajectories.csv` 记录释放时刻、输出过半时的供电及 42～45 µs 电流。两套测试均不保证短毛刺免疫。
- 原厂电压相关电容模型在当前 ngspice 中有初始积分器数值问题。仿真在本地副本使用 1 pF 内部积分器并同比补偿增益，见 `map_rc.py` 和 `RC.md`。日志保留未识别的 PNP、OD33 参数和 BSIM 告警。需用工艺方支持的仿真器复核。

## 物理和后仿真

`layout.py` 以 1 nm 数据库单位构建扁平 GDS。`macro.py` 检查引脚在实际 MET4 导体内。`pv.sh` 使用社区块级规则。OD33 属于 2.5 V 器件的 3.3 V 过驱模型，LVS 使用 `IO=TGOX_25` 提取 `nmod3p3_lp`、`pmod3p3_lp`。未清除规则标记。629 条块级 DRC 与 28 条天线规则执行完成，标记均为零。未带封环，跳过 50 条芯片级规则。ERC 有 2 条 POWER 无 GROUND 路径、2 条 nTap 接地和 2 条 nWell 未接电源提示。涉及采样分支、PNP 基区和快速跌落保持节点，尚未获得工艺方豁免。

`pex.py` 在私有构建副本中增加三端器件映射，将 NSD 和 PSD 的虚拟层分开。MOM 的 LF 已以米输出，不再乘额外的长度比例。`323/12` MOM 标记在 MET1～MET3 使用 KPEX tie 模式，防止器件电容和金属指间电容重复计入。保留外部耦合。KPEX 未对部分井、PNP 集电极和 MOM 衬底引脚生成独立电阻节点，仍按原网络连接。提取器的内部命名与器件合并检查不能代替正常 LVS。

`connectivity.py` 折叠互连电阻后检查端口、尺寸、器件和连通图。`reduce.py` 以 1 ps TICER 阈值降阶，保留五套完整网表。`typ`、`cbest`、`cworst`、`rcbest`、`rcworst` 的后仿真均使用降阶网表，未做全频导纳误差签核。归档轨迹的 `wave.dat` 为秒、Core、IO、rst、Core 和 IO 源电流，`events.csv` 为微秒及两路电压。测试文件保留原始路径，复建应使用生成脚本，`dut.inc` 涉及本地模型，不随包分发。

## 数字验收

`rtl/por_sync.v` 使用异步置复位和双触发器释放。`make timing` 把它映射到两个 DFFRNQX1_9TSVT。因 Icarus 不支持原厂 `specify` 延迟信号，映射回放使用从 Liberty 生成的零延迟功能模型。16 个 NLDM 角分析理想 50 MHz 时钟下两触发器之间的路径，未包含顶层布线、时钟树、复位恢复移除检查或亚稳态签核。`replay.py` 从模拟波形的五个复位边沿生成皮秒激励，在三个实现上分别检查异步拉低和两拍释放。这是模拟到数字的单向回放。
