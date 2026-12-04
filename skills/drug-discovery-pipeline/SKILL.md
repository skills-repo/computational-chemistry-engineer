---
name: drug-discovery-pipeline
description: >-
  端到端药物发现管线编排（生成→对接→亲和力）与 ADMET 候选剖析：串接 GenMol/DiffDock/Boltz2 类服务，
  保留逐步预算、计数对账与缺失输入交接；用 ADMET/类药性证据分级判断候选能否推进。
  触发词："药物发现"、"苗头化合物"、"先导优化"、"虚拟筛选管线"、"ADMET"、"类药性"、"hERG"、"预算门禁"。
source:
  type: derived
  repo: nvidia-bionemo/bionemo-agent-toolkit
  path: verified-plugins/nvidia-bionemo/skills/drug-discovery-pipeline/SKILL.md
  version: 1.0.0
  updated: 2026-12-04
  upstream: https://github.com/nvidia-bionemo/bionemo-agent-toolkit/blob/aabf9cff22ab/verified-plugins/nvidia-bionemo/skills/drug-discovery-pipeline/SKILL.md
  derives_from: "NVIDIA BioNeMo drug-discovery-pipeline 的三段编排、预算/计数对账与缺失输入交接，加 MIMS-ToolUniverse ADMET 证据分级；本地化重写"
metadata:
  author: skills-repo
  category: 计算化学
  difficulty: 进阶
  version: 1.0.0
---

# 药物发现管线编排

> 把"发现新分子"拆成生成→对接→打分三段，每段独立记账，缺输入就停，过滤不足不靠偷偷多生成来补。

## 何时使用

- 从头（de novo）生成类药分子并针对靶点筛选
- 从已知骨架出发做先导优化（生成类似物→对接→打分）
- 编排候选库虚拟筛选，按对接置信度与亲和力排序
- 对候选做 ADMET / 类药性剖析，决定是否推进到湿实验
- 用户只要"计划"、不要真调用外部服务时，产出不含凭据的交付物

## 三段管线

```
Step 1 生成     →  Step 2 对接       →  Step 3 亲和力
GenMol 类服务      DiffDock 类服务       Boltz2 类服务
(产出分子)         (对靶点位姿)          (结合亲和力排序)
```

## 开始前先确认（用已有答案，不重复问）

1. **靶蛋白**：结合靶点的 PDB 文件或序列
2. **起点**：从头（无骨架）还是骨架修饰（已知核心）
3. **打分口径**：类药性（QED）还是脂溶性（LogP）
4. **API 模式**：托管调用还是本地 Docker

## 硬规则

- **缺失输入即停**：缺受体 → 阻断对接；缺靶序列 → 阻断 Boltz2 载荷。先完成前序准备并明确指出缺什么，
  **不得编造靶点或暗示已有**。
- **计数分开记账**：requested / returned / valid / unique / docked / affinity-scored 分别记录，不可混算。
- **过滤不足不补量**：用户给的生成数、对接上限、亲和力上限就是硬上限；valid/unique 数量不足不构成追加生成的授权。
- **先去重再截断**：de novo 无种子时不要加 seed-SMILES 阻断，也不要替换成 seeded MolMIM 流程；
  有效性过滤与 canonical SMILES 去重要在选取对接 shortlist **之前**显式完成——plan-only 交付也一样。
- **脱敏与凭据**：托管调用会把分子/靶点与 bearer 凭据发往服务端；机密数据用本地 NIM 容器。
  plan-only 任务不读凭据、不调用服务，只产出交付物。

## ADMET 证据分级（MIMS-ToolUniverse 判据）

| 层级 | 来源 | 用法 |
|------|------|------|
| T2 | 实验数据（PubChemTox / ChEMBL 临床） | 优先，可定论 |
| T3 | 计算预测（ADMET-AI / SwissADME） | 仅筛查，不作终判 |

- **先查后算**：绝不假设 SMILES / CID / LD50；任何 ADMETAI / PubChemTox 调用前先查 PubChem 确定化合物身份。
- **毒性 FAIL 即项目级阻断**：hERG / AMES / DILI 任一 FAIL，视为 program-limiting，直到湿实验数据反驳。
- **各性质独立评估**：吸收好不能抵消肝毒性；不要用一项优势掩盖另一项缺陷。

## 常见坑

- 把 plan-only 请求当成真调用，读取或泄露凭据。
- 过滤后 valid/unique 不够就偷偷多生成 → 破坏用户预算。
- 把 T3 预测当实验结论，直接下"安全"判断。
- 缺失靶点却用占位符继续跑 → 整条管线建立在虚构输入上。

## 边界

本技能是**编排层**：单服务用法见各专门技能；静态过滤见 [skills/cheminformatics-rdkit](../cheminformatics-rdkit/SKILL.md)，
位姿验证见 [skills/molecular-docking-vina](../molecular-docking-vina/SKILL.md)，动力学稳定性见 [skills/molecular-dynamics-simulation](../molecular-dynamics-simulation/SKILL.md)。
