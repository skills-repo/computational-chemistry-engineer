---
name: molecular-dynamics-simulation
description: >-
  分子动力学（MD）模拟的建立、运行与轨迹分析：用 OpenMM 建体系、选力场、做能量最小化与平衡/生产运行，
  用 MDAnalysis 做 RMSD/RMSF、接触图与自由能面分析。强调体系准备清单、力场/溶剂版本绑定，
  以及"跑完 ≠ 收敛"的验证边界。触发词："分子动力学"、"MD模拟"、"OpenMM"、"力场"、"RMSD"、"RMSF"、"轨迹分析"、"能量最小化"。
source:
  type: derived
  repo: k-dense-ai/scientific-agent-skills
  path: skills/molecular-dynamics/SKILL.md
  version: 1.3
  updated: 2026-12-04
  upstream: https://github.com/k-dense-ai/scientific-agent-skills/blob/4c84072e38c3/skills/molecular-dynamics/SKILL.md
  derives_from: "K-Dense molecular-dynamics 的 OpenMM/MDAnalysis 工作流、体系准备清单与'轨迹不等于自由能'边界；本地化重写为中文决策流程"
metadata:
  author: skills-repo
  category: 计算化学
  difficulty: 专家
  version: 1.0.0
---

# 分子动力学模拟

> 把"跑一段 MD"从随手调包变成体系可追溯、力场有版本、结论不越界的受控实验。

## 何时使用

- 分析突变/配体对蛋白稳定性的影响（RMSD/RMSF、接触图）
- 做构象采样、蛋白-蛋白界面动力学、膜蛋白体系
- 估计结合自由能或构象自由能（需明确方法与采样充分性）
- 需要把力场、溶剂模型、时长与验收条件写成可复现交接单

## 环境与版本绑定

```
uv venv --python 3.12 .venv-md
uv pip install --python .venv-md/bin/python "openmm==8.6.1" "MDAnalysis==2.10.0" matplotlib pandas
# Windows: .venv-md/Scripts/python.exe
```

- 上游验证版本：OpenMM 8.6.1 + MDAnalysis 2.10.0。OpenMM 官网 API 页含开发构建，
  **以已安装的 8.6.1 为可执行参考**；PDBFixer / OpenFF 需单独安装。
- 安装需网络，本地模拟与分析可离线运行。用专用 venv 隔离，避免与系统包混用。

## 体系准备清单（参数化之前逐项确认）

1. 生物组装状态（biological assembly）
2. 交替位置（altlocs）取舍
3. 缺失环 / 缺失残基是否已补（PDBFixer）
4. 末端封端（termini）
5. 质子化状态（pH 假设）
6. 二硫键
7. 配体与辅因子的参数来源
8. 能量最小化后再进入平衡

> 原始 PDB 不要直接参数化；先用 PDBFixer 清洗。

## 运行阶段（每阶段用新的输出前缀，避免覆盖）

```
清洗结构 → 加溶剂/离子 → 选力场（如 amber14-all.xml + amber14/tip3pfb.xml）
→ 能量最小化 → NVT 平衡 → NPT 平衡 → 生产运行 → 轨迹分析
```

- 每个阶段换一个 output prefix，防止后一阶段覆盖前一阶段结果。
- 力场与溶剂模型必须成对记录（如 amber14-all.xml + tip3pfb）；换力场结果不可直接比较。

## 轨迹分析与结论边界

| 分析 | 工具 | 能得出的结论 | 不能得出的结论 |
|------|------|--------------|----------------|
| RMSD / RMSF | MDAnalysis | 相对参考结构的涨落、柔性区域 | 结合自由能 |
| 接触图 / 接触占据 | MDAnalysis | 界面接触频率 | 结合亲和力数值 |
| 自由能面 | 沿 Collective Variable 投影 | 构象分布与势垒趋势 | 未经增强采样的绝对自由能 |

- **单条轨迹不构成收敛证据**：至少要多个副本或足够长的采样，报告方差/误差条。
- **MD 轨迹本身不给出结合自由能或驻留时间**：那需要自由能微扰/伞形采样等专门方法，且采样充分性另行验证。
- 参考平台冒烟检查只用小合成体系，**不证明 GPU 性能或科学收敛**。

## 常见坑

- 直接用原始 PDB → 缺原子/错误质子化导致模拟发散。
- 用小体系冒烟结果外推科学结论。
- 覆盖输出前缀导致阶段结果丢失、无法回溯。
- 把"跑完了"当作"算对了"。

## 边界

与 [skills/cheminformatics-rdkit](../cheminformatics-rdkit/SKILL.md) 的静态描述符互补：本技能处理时间演化的动力学；
与 [skills/molecular-docking-vina](../molecular-docking-vina/SKILL.md) 的静态对接互补：对接给位姿，MD 看稳定性，两者不可互相替代。
