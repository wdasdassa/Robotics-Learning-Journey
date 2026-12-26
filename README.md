# Robotics Learning Journey

记录我学习机器人学、运动规划和仿真的过程。每篇从一个具体问题出发，写下最初的想法、验证过程、发现的错误和仍未解决的问题。

## 按主题阅读

| 主题 | 关注的问题 |
| --- | --- |
| 机器人学基础 | 怎样描述机械臂的姿态和运动？ |
| [碰撞检测](collision-detection/) | 如何判断一段运动是否安全？ |
| [运动规划](motion-planning/) | 如何找到一条满足约束的路径？ |
| 工程实践 | 如何让实验可以复现，并找出失败的原因？ |

## 学习日志

笔记中会区分资料中的结论、我自己的推导和实际运行结果，并注明资料来源及 AI 协助的部分。

- 2026-12-26 · 汇报方法 · [将单次定稿追加到主组会 PPT，保留历史页面并验证合并结果](skills/lab-meeting-ppt/references/append-chapter.md)
- 2026-12-26 · 汇报方法 · [公式、图中变量和讲稿统一使用 LaTeX](skills/lab-meeting-ppt/references/production-review.md#数学排版与复核)
- 2026-12-26 · 汇报方法 · [让工程示意图对应伪代码，逐项核对实验结果](skills/lab-meeting-ppt/references/production-review.md) · [组会技能与只读检查工具](skills/lab-meeting-ppt/SKILL.md)
- 2026-12-25 · 汇报方法 · [先逐页确认内容和配图，再制作组会 PPT](skills/lab-meeting-ppt/SKILL.md) · Codex 技能 `$lab-meeting-ppt`
- 2026-12-24 · 运动规划 · [焊缝间转场路径短了 20%，为什么我还要先看成功率？](motion-planning/2026-12-24-welding-transition-review.md)
- 2026-12-24 · 运动规划 · [轨迹偏差小于 2 mm，能说明整条机械臂都有足够间隙吗？](motion-planning/2026-12-24-execution-clearance.md) · [能保证不碰撞，就能保证留够 4 mm 吗？](motion-planning/2026-12-24-execution-clearance.md#能保证不碰撞就能保证留够-4-mm-吗)
- 2026-12-24 · 运动规划 · [换成 BIT* 后，能说三阶段代价函数具有通用性吗？](motion-planning/2026-12-24-bit-objective.md)
- 2026-12-24 · 运动规划 · [最多尝试三次，平均规划耗时为什么不能直接乘三？](motion-planning/2026-12-24-retry-time.md) · [执行了第二次，就一定在第二次成功吗？](motion-planning/2026-12-24-retry-time.md#执行了第二次就一定在第二次成功吗) · [四次转场怎么会调用九次规划器？](motion-planning/2026-12-24-retry-time.md#四次转场怎么会调用九次规划器)
- 2026-12-23 · 运动规划 · [最小间隙的下四分位数提高了，能保证每条转场路径都安全吗？](motion-planning/2026-12-23-clearance-distribution.md) · [为什么换规划器也救不了这两个端点？](motion-planning/2026-12-23-clearance-distribution.md#为什么换规划器也救不了这两个端点)
- 2026-12-23 · 运动规划 · [规划失败能算一条特别长的路径吗？](motion-planning/2026-12-23-path-length-boxplot.md) · [离群值上界是 3.3 m，为什么上须只到 2.2 m？](motion-planning/2026-12-23-path-length-boxplot.md#离群值上界是-33-m为什么上须只到-22-m)
- 2026-12-23 · 运动规划 · [单次成功率为 52%，重试三次能得到 90.7% 吗？](motion-planning/2026-12-23-retry-probability.md)
- 2026-12-23 · 运动规划 · [只看成功案例的平均值，会选错规划器吗？](motion-planning/2026-12-23-successful-runs.md)
- 2026-12-23 · 运动规划 · [一条边向目标平移 1 mm，为什么代价接近翻倍？](motion-planning/2026-12-23-edge-evaluation.md)
- 2026-12-23 · 运动规划 · [阶段划分能接上，路径代价也一定连续吗？](motion-planning/2026-12-23-final-phase.md)
- 2026-12-23 · 运动规划 · [斜率接上后，危险区的惩罚还够强吗？](motion-planning/2026-12-23-obstacle-boundary.md#斜率接上后危险区的惩罚还够强吗)
- 2026-12-23 · 运动规划 · [把警戒区代价减去 5，两个边界都能接上吗？](motion-planning/2026-12-23-obstacle-boundary.md) · [把危险区抬高后，两个边界的斜率也能接上吗？](motion-planning/2026-12-23-obstacle-boundary.md#把危险区抬高后两个边界的斜率也能接上吗)
- 2026-12-23 · 运动规划 · [转场绕障时，目标引导权重多大才会改变选路？](motion-planning/2026-12-23-global-guidance.md)
- 2026-12-22 · 运动规划 · [方向代价有跳变，机械臂就会抖动吗？](motion-planning/2026-12-22-direction-cost.md)
- 2026-12-22 · 运动规划 · [把避障权重设为零，规划器就能穿过障碍物吗？](motion-planning/2026-12-22-obstacle-weight.md) · [间隙必须达到 5 mm，调大权重够吗？](motion-planning/2026-12-22-obstacle-weight.md#间隙必须达到-5-mm调大权重够吗)
- 2026-12-22 · 运动规划 · [拆边后总长度没变，阶段代价一定不变吗？](motion-planning/2026-12-22-phase-boundary.md)
- 2026-12-22 · 运动规划 · [同一条边拆成两段，路径代价会变吗？](motion-planning/2026-12-22-edge-cost.md) · [拆成三段后，为什么选路变了？](motion-planning/2026-12-22-edge-cost.md#拆成三段后为什么选路变了)
- 2026-12-22 · 运动规划 · [两条转场路径都无碰撞，为什么我会选更长的一条？](motion-planning/2026-12-22-clearance.md) · [同一条边，谁检查碰撞，谁计算代价？](motion-planning/2026-12-22-clearance.md#同一条边谁检查碰撞谁计算代价)
- 2026-12-22 · 碰撞检测 · [采样间距比障碍物直径小，为什么还会漏检？](collision-detection/2026-12-22-sampling-step.md) · [已知最近距离，能保证走多远？](collision-detection/2026-12-22-sampling-step.md#已知最近距离能保证走多远)
- 2026-12-22 · 运动规划 · [进枪和退枪方向相反，两个安全点的偏移也要反号吗？](motion-planning/2026-12-22-retreat-offset.md)
- 2026-12-22 · 运动规划 · [焊缝端点是实心圆还是空心圆？我怎样核对图 3 的图例](motion-planning/2026-12-22-welding-node-legend.md)

- 2026-12-21 · 运动规划 · [用视觉替换 CAD 选面，哪些规划代码还能用？](motion-planning/2026-12-21-weld-segment-interface.md) · [夹具移动后的代码与路径复用](motion-planning/2026-12-21-weld-segment-interface.md#夹具移动后哪些东西还能继续用)
- 2026-12-21 · 运动规划 · [从 CAD 到焊接轨迹，哪些决定还要人来做？](motion-planning/2026-12-21-welding-planning-data-flow.md)
- 2026-12-21 · 运动规划 · [用了现成的规划器，焊接路径规划的创新在哪里？](motion-planning/2026-12-21-welding-planning-contributions.md)
