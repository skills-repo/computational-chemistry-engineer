---
name: molecular-docking-vina
description: >-
  基于 AutoDock Vina 的分子对接与虚拟筛选：受体/配体准备工具选择、网格盒定位与尺寸、
  exhaustiveness 调参、以及重对接 RMSD 验证门禁。把"跑出位姿"变成先验证设置、再信任打分的受控流程。
  触发词："分子对接"、"docking"、"AutoDock Vina"、"PDBQT"、"网格盒"、"结合亲和力"、"重对接"、"RMSD"、"虚拟筛选"。
source:
  type: derived
  repo: awslabs/hcls-agent-skills
  path: skills/molecular-docking/SKILL.md
  version: 1.0.0
  updated: 2026-12-04
  upstream: https://github.com/awslabs/hcls-agent-skills/blob/336e2211c39e/skills/molecular-docking/SKILL.md
  derives_from: "awslabs molecular-docking 的准备工具决策树、网格盒/exhaustiveness 规则与重对接 RMSD<2Å 门禁；本地化重写为中文决策流程"
metadata:
  author: skills-repo
  category: 计算化学
  difficulty: 进阶
  version: 1.0.0
---

# 分子对接 / AutoDock Vina

> 对接最常见的错误不是打分算法，而是受体/配体准备和网格盒设置错了却没人验证——本技能把验证前置。

## 何时使用

- 用 AutoDock Vina 做结构基虚拟筛选或位姿预测
- 准备受体（去水、加氢、处理 altloc/金属/非标准残基）与配体（3D、电荷、互变异构）
- 定义网格盒的中心与尺寸、选择 exhaustiveness
- 用重对接（redocking）验证对接设置是否可信

## 环境与版本绑定

上游验证版本：`autodock-vina==1.2.5`、`meeko==0.5`、`openbabel==3.1.1`。写入交接单。

## 准备工具决策树

```
受体准备：
├── 快速探索 / 单配体        → obabel（-d 去水、reduce 加氢、-xr 去反应性）
└── 正式虚拟筛选             → prepare_receptor (ADFR) 或 meeko
                               └── 能正确处理 altloc、金属、非标准残基

配体准备：
├── 单配体（SMILES/SDF）     → obabel --gen3d -h
├── 大库（>100 配体）        → meeko（mk_prepare_ligand.py）
└── 立体中心未定义           → 对接前显式枚举所有立体异构体
```

## 网格盒设置

| 步骤 | 规则 |
|------|------|
| 定位 | 有共晶配体 → 以配体质心为中心；无共晶 → 用口袋预测（fpocket / P2Rank / SiteMap） |
| 尺寸 | 配体最长直径 + 每轴 10–15 Å padding；类药分子典型每边 20–30 Å |
| 禁忌 | 盒子太小会截断配体构象、太大稀释打分——两者都让结果不可信 |

## Exhaustiveness 调参

| 场景 | 值 |
|------|-----|
| 快速探索 | 8（Vina 默认） |
| 正式 / 排序 | 32 |
| 大/柔性配体（>8 可旋转键） | 64+ |

## 强制验证门禁（信任结果前必须通过）

**重对接共晶配体 → 与晶体学位姿 RMSD < 2 Å**。若不满足，先修准备流程或网格盒，
再跑筛选；不要在错误设置上堆 exhaustiveness。

> 该门禁是确定性的：[scripts/screening_gate.py](../../scripts/screening_gate.py) 会校验 RMSD、盒子尺寸、版本绑定等字段。

## 常见坑

- 用 obabel 处理含金属/非标准残基的受体做正式筛选 → 静默错误位姿。
- 立体中心未枚举 → 只对接了一个异构体却以为覆盖全部。
- 无共晶配体又不做口袋预测 → 盒子拍脑袋，结果无法复现。
- 跳过重对接直接信打分 → 设置错误被打分掩盖。

## 边界

对接给的是**静态位姿与打分排序**，不等于结合自由能或真实活性；
动力学稳定性用 [skills/molecular-dynamics-simulation](../molecular-dynamics-simulation/SKILL.md)，完整分子生成→对接→亲和力管线见
[skills/drug-discovery-pipeline](../drug-discovery-pipeline/SKILL.md)。
