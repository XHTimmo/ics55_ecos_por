# SoC 集成

| 顺序 | 端口 | 方向 | 连接 |
|---|---|---|---|
| 1 | `c` | 电源 | 1.2 V Core |
| 2 | `io` | 电源 | 3.3 V IO |
| 3 | `g` | 地 | 共同参考地 |
| 4 | `rst` | 输出 | Core 域低有效异步复位 |

`rst` 低表示复位。Core 未供电时无数字电平保证。不要将输出直接连接到 3.3 V 接收端，或依赖它控制仍然上电的其他域。每个目标时钟域分别使用 `rtl/por_sync.v`，上电后需两个有效时钟沿才能解除同步复位。时钟停止时仍可异步拉低。该结构未给出亚稳态 MTBF 保证。综合及布局阶段请保持两级寄存器，检查同步器位置、复位树、恢复移除时间、最大转换时间和扇出。

```verilog
wire por_n;
ics55_por_rc u_por (.c(vdd12), .io(vdd33), .g(vss), .rst(por_n));
por_sync u_cpu_reset (.clk(cpu_clk), .por_n(por_n), .reset_n(cpu_reset_n));
```

逻辑仿真用 `models/ics55_por_rc_mv.sv` 与 `models/ics55_por_precision_mv.sv`，以 16 位毫伏采样值驱动 `core_mv`、`io_mv`。P2 近似模型按标称门限和 9.81 µs 惯性延时运行，失效取消待释放事件。它不模拟断电电气状态、寄生、脉宽滤波或随机失配。物理综合使用 `rtl/ics55_por_rc.v` 黑盒与 `rtl/por_top.v` 示例。

## 模拟仿真与版图

加载对应 MOS、BJT、RES、MOM 角后，按下列顺序实例化。`internal/macro/core.spice` 已展开全部子电路实例，勿重复包含旧版顶层。原厂环境请核对三端 P+ 电阻的 `dw` 定义及 MOM 模型兼容性。

```spice
.include 'internal/macro/core.spice'
Xpor vdd12 vdd33 0 reset_n ics55_por_rc
Cload reset_n 0 50f
```

- 主视图位于 `internal/macro/`，包括 `core.gds`、`core.cdl`、`core.spice`、`ics55_por_rc.lef`、`ics55_por_rc.lib` 和 `ports.json`。GDS 与 LEF 同原点。JSON 坐标为 nm。四个引脚位于左侧 MET4，`c`、`io` 与 `g` 需独立接到芯片电源网络。保留 MET1～MET5 布线阻挡和引脚通道。
- `ics55_por_rc.lib` 只描述宏面积、供电关系和接口方向，无模拟传播时序和功耗查找表。模拟宏的独立异步输出不应按普通同步数据输入推导时序。标称 50 MHz 仅用于同步器演示。
- 再现 Xschem 时，将 `analog/xschem` 和社区 `ics55_pr` 加入搜索路径，打开 `analog/xschem/ics55_por_rc.sch`。修改需同步更新 `analog/rc_source.sp`、`views.py` 及生成器并重新核验。`python3 schematic.py --write` 会重写生成的原理图和符号。
