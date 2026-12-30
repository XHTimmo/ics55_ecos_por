# ICS55 双电源 POR / BOR

**[P3E 和 P3D-R5 硬宏工程评审包](docs/ip.md)** 已完成独立原理图、GDS、LEF、Liberty、五角 PEX 和数字回放。两版均未通过签核。P3E 快速跌落后仿 15/20 组满足门限及恢复要求，失配回放 10/100 和 12/100 组通过。P3D-R5 失配回放 100/100 和 97/100 组通过，快速跌落后仿 0/20 组满足全部要求。`make ip-test` 运行无 PDK 测试。各版同名，视图必须成套使用。

## 0.1.0-p2 历史工程预览版

下文及 `VERSION`、`source.files`、`internal/` 指向原 P2。当前工作树与冻结的 P2 源码指纹不同，原始 `make evidence` 校验需使用与快照一致的 P2 版本。P3E 使用独立的 `ip.files` 和 `make ip-signoff`。

`ics55_por_rc` 监测 1.2 V Core 与 3.3 V IO。两路均有效后延时释放低有效复位，任一路欠压时异步拉低。模拟硬宏无需时钟，`rtl/por_sync.v` 为各目标时钟域提供可选的两级同步释放。

**适用于 SoC 集成评估，尚未完成流片签核。** 356 × 264 µm 无 PAD 宏通过社区块级 DRC、天线与 LVS，保留 6 条 ERC 提示。P2 有 5/22 组快速欠压测试的复位点越界，独立失配抽样中 1/100 组超出建议范围。板级时序和数字最低工作电压需由集成方核定。

![P2 典型后仿波形与门限抽样](reports/summary.svg)

## 许可证

本项目公开发布的原创内容采用 [Apache License 2.0](LICENSE)（`Apache-2.0`）。第三方依赖和内部验证包的使用范围见 [NOTICE.md](NOTICE.md)。

## 快速开始

在工程根目录执行 `make test`，仅需 Python 3.10+、GNU Make、Icarus Verilog 和 Yosys。测试涵盖行为模型、16 组电源域集成序列、128 组同步释放及停钟测试、通用综合和综合后回放。`make check-package` 从白名单生成源码包，解包后重跑数字测试。

模拟和版图复建使用社区 ICS55 工具树，配置示例见 `local.mk.example`。本机默认值已指向现有环境。请在独立构建目录或新解包副本中生成新结果，保留 `internal/` 验收快照。

| 命令 | 内容 |
|---|---|
| `make schematic` | Xschem 导出 23 张层次化原理图，核对端序、器件及参数 |
| `make layout` | 从 PCell 重建 GDS、CDL、SPICE、端口 JSON、LEF 与接口 Liberty |
| `make pv` | KLayout 块级 DRC、天线、LVS 与 ERC |
| `make pex` | 先执行物理验证，再提取五角互连，检查完整和降阶网表拓扑 |
| `make cosim` / `make cosim-pex` | 三种上电顺序的模拟前仿 / 完成 `make pex` 后运行全部 18 条前后仿真 |
| `make pvt` / `make mc` | 22 组原理图瞬态抽查 / 两批独立的局部失配筛查 |
| `make timing` | 同步器 9T SVT 映射、16 角寄存器间 STA 与映射后测试 |
| `make evidence` | 核对合并解包后的内部清单、源码指纹和验收结果 |
| `make integration` | 对比重建与归档的 GDS 图形、标签、接口、CDL、SPICE 和提取网表拓扑 |
| `make replay gate-replay mapped-replay` | 在 RTL、通用综合网表、9T 映射网表上回放 18 组模拟边沿 |
| `make package internal-package check-internal` | 生成两个压缩包，验证摘要后在临时目录合并解包并回放 |

`dist/` 下源码包与内部包均带 SHA-256。两个归档解至同一父目录会合并到 `ics55_ecos_por/`。外部模型、规则、标准单元库与商业工具许可证不在包内。源码包包含本项目的 `LICENSE`。原始 P2 内部验收快照对应提交 `33de592`，校验该快照时请使用该提交的源码。内部包包含工艺相关视图和本地日志，限授权环境使用。详细说明见 [交付边界](NOTICE.md)。

## 阅读顺序

1. [P2 规格与测试条件](docs/datasheet.md)
2. [硬宏接口、复位同步和芯片集成](docs/integration.md)
3. [物理验证、失配及后仿真限制](docs/verification.md)
4. [TouchKey 交付标准对照](docs/delivery.md)

[早期原型记录](docs/history.md) 和 [第四版 RC 评估](RC.md) 用于追溯。`make check`、`make rc` 分别属于第三版和第四版原型。P2 的器件配置由 `views.py` 的 `physical()` 在第四版基础上生成，集成时请使用 P2 归档宏。
