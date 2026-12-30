# P3D 快速恢复后的重新计时

推荐 `p3dR5` 作为后续原理图实验基线。它在 65 组主测试中均产生预期复位边沿，并在两路供电分别恢复到顶后至少保持 5 µs。仅 35 组同时满足下降门限。5 µs 为本轮研发筛查值。1、3 µs 跌落下仍有复位过早或过晚的风险。

## 现象和电路改动

[10 ns 最大步长对照](../reports/p3/p3d_fine.csv) 采用 SS、−40 ℃、Core 1.08 V、IO 2.97 V 的 6、7、8 号工况，分别使用 TT、FF、SS 无源角。Core 在 1 µs 内降至 0.45 V，谷底保持 2 µs，随后 100 ns 恢复。P3C-IO 的 `inhibit` 在谷底仅约 0.45 V，原 SVT 清零管未能清空定时电容。恢复斜坡开始时 `timer` 还有 0.695～0.703 V，复位随供电恢复立即释放。

直接把清零管替换成相同尺寸的 LVT 后，高温快角出现高电平检查失败，故保留原 SVT 路径。`p3dPar05` 和 `p3dPar1` 分别并联 0.5/0.3 和 1/0.3 µm 的 LVT 管，与原管共用 `inhibit`。`p3dAux` 用 IO 供电的反相器从 `core_ok` 生成 `core_bad`，再用 OD33 NMOS 将 `timer` 拉向地。三个新增 MOS 均为 0.5/0.5 µm。Core 前馈电容 Cc 的指长由 17.340 调至 15.810 µm。原有 SVT 清零管和快速支路仍然有效。`p3dR5` 在此基础上将 Rifast 从约 400 kΩ 增至约 500 kΩ。

辅助路径依赖 IO 供电，并未引入独立锁存。选择这种实现是因为本轮观察到 `core_ok` 在低压期间已正确拉低，薄弱点在定时节点放电。两路同时掉电、IO 先失效、反向灌电及器件过压仍需专项验证。

## 对照与选择

| 方案 | 原22组功能及门限 | 主矩阵功能及恢复 /65 | 含门限 /65 | 谷底0.5 µs恢复 /6 | 谷底0.25 µs恢复 /6 | 幅度扫描恢复 /24 |
|---|---|---|---|---|---|---|
| [P3C-IO](../reports/p3/p3cIO.csv) | 22 | 62 | 35 | 3 | 3 | 23 |
| [Par05](../reports/p3/p3dPar05.csv) | 22 | 65 | 36 | 6 | 5 | 未测 |
| [Par1](../reports/p3/p3dPar1.csv) | 22 | 65 | 36 | 6 | 6 | 23 |
| [Aux](../reports/p3/p3dAux.csv) | 22 | 65 | 35 | 6 | 6 | 23 |
| [R5](../reports/p3/p3dR5.csv) | 22 | 65 | 35 | 6 | 6 | 24 |

- [主矩阵](../reports/p3/p3d_compare.csv) 和 [R5 主矩阵](../reports/p3/p3d_r5_compare.csv) 使用 [P3C](p3c.md) 相同的 65 组 50 fF 测试。R5 的 Core、IO 最短恢复保持分别为 7.068、8.062 µs。6、10、100 µs 跌落合计 35/35 满足全部检查。1、3 µs 跌落合计 0/30 同时满足两路门限。原 22 组中 R5 的下降范围为 Core 0.8099～0.8886 V、IO 2.4060～2.5877 V。原回归首行 TT 电流和 3.7267 µA。
- [0.5 µs](../reports/p3/p3d_short0.5.csv) 和 [0.25 µs](../reports/p3/p3d_short0.25.csv) 谷底测试使用工况 0、5、6、7、8、14 和 1 µs 跌落。P3C-IO 在 0.25 µs 测试的三个低温慢角各出现四个 Core 边沿。Par05 在工况 7 仅保持 4.406 µs。R5 在 [0.5 µs](../reports/p3/p3d_r5_short0.5.csv) 和 [0.25 µs](../reports/p3/p3d_r5_short0.25.csv) 均通过恢复检查。
- [幅度扫描](../reports/p3/p3d_depth.csv) 取相同 6 个工况，跌落时间 1、3 µs，跌落幅度为原来的 65% 和 85%。在工况 7 的 1 µs、85% 跌落测试中，Aux 在 IO 开始跌落后 2.443 µs 才复位，超过 2 µs 的功能窗口。[R5](../reports/p3/p3d_r5_depth.csv) 将该值提前至 0.864 µs，触发电压仍仅为 1.671 V。此组兼用于调参，不能当作独立良率数据。
- [R5 细步长复核](../reports/p3/p3d_r5_fine.csv) 中三个慢角的 `timer` 残压约为 8 µV，Core 恢复后分别保持 10.253、8.160、12.625 µs。门限仍然越界。

## 判定与复现

每次测试分别对 IO 和 Core 施加欠压，间隔内恢复额定供电。`functional_status` 要求总计五个预期边沿，下降边沿在谷底保持时间过半前出现，后半段输出保持低电平。`recovery_status` 还要求每次事件只有一降一升，首次采样到的释放时间相对该路恢复斜坡结束至少 5 µs。`*_timer_V` 是恢复斜坡起点的电压。`overall_status` 延用 P3C 的功能与门限判定，`threshold_and_recovery_status` 同时要求通过恢复检查。默认最大步长 100 ns，短谷底和幅度测试 50 ns，细步长测试 10 ns。采样边沿不代表亚纳秒精度或无窄脉冲保证。

```sh
python3 -m unittest discover -s tests -p 'test_p3.py'
python3 optimize.py baseline
python3 optimize.py validate p3cIO p3dAux p3dPar1 p3dPar05 p3dR5
for stage in compare fine short0.5 short0.25 depth; do
    python3 p3d.py "$stage"
    python3 p3d.py "$stage" --r5
done
```

`build/p3/` 保存本地仿真网表和原始波形，`reports/p3/` 保存 CSV。参数和电路变更由 `optimize.py` 在仿真副本上生成。P2 的源码清单、原理图、版图和交付快照保持原样。尚未对候选进行失配、版图、DRC、LVS、PEX 或可靠性签核。下一轮应优先检查 1～3 µs 斜坡下的双路检测延迟和 IO 快速支路误触发，并以实际数字最低工作电压校核复位时刻。
