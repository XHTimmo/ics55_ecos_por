# TouchKey B7 交付对照

参照相邻项目 `ics55_ecos_touchkey` 的 0.2.0-b7 工程预览交接方式。P2 是独立无 PAD 电源复位宏，无寄存器、IRQ、ADC、CPU、软件驱动或传感器 PAD。数字部分作为可选同步器交付，随 SoC 综合布局；本次无独立数字控制器的 ECC 硬化和混合顶层布线交付。

| 交付项 | POR P2 证据或检查 |
|---|---|
| 无 PDK 默认测试 | `make test`，模型、同步器、顶层综合和集成测试 |
| 源码包和内部包 | 白名单 `source.files`、版本文件、SHA-256、干净目录解包重测、CI 配置 |
| 原理图 | `analog/xschem/ics55_por_rc.sch`，23 张图及配套符号，Xschem 导出检查 |
| 宏接口 | `internal/macro` 的 GDS、CDL、SPICE、LEF、Liberty、端口 JSON |
| 物理验证 | `internal/evidence` 的规则日志、标记库、LVS 数据库与提取 CDL，6 条 ERC 待审 |
| 五角互连 | `internal/pex` 中完整及降阶网表，`reports/connectivity.csv` 与 `reports/reduced.csv` |
| 前后仿真 | `reports/trajectories.csv`，内部包保留 18 条激励和波形 |
| 失配与边界 | `reports/pvt.csv`、`p2_mismatch.csv` 和 `holdout.csv`，含不合格样本 |
| 数字门级验证 | `internal/digital` 的通用综合网表、9T 映射网表和 16 角 STA 记录 |
| 解包集成复核 | `make integration` 检查归档和重建的一致性，`make replay gate-replay mapped-replay` 回放 |

本版复核范围是社区工程预览。正式签核还需要完整芯片环境、工艺方支持的仿真器与规则、明确的电源时序和负载规格、ERC 处置以及更完整的失配与 PVT 验证。
