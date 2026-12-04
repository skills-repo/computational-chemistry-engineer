---
name: cheminformatics-rdkit
description: >-
  小分子化学信息学工作流：用 RDKit 做 SMILES 解析、分子描述符计算、类药性过滤（Lipinski/Veber/PAINS）、
  指纹相似度检索与匹配分子对（MMP）分析。把化合物库筛选从"凭经验挑"变成有顺序、有阈值、有版本绑定的可复现管线。
  触发词："RDKit"、"SMILES"、"分子描述符"、"类药性"、"五规则"、"PAINS"、"指纹相似度"、"Tanimoto"、"MMP"。
source:
  type: derived
  repo: awslabs/hcls-agent-skills
  path: skills/cheminformatics/SKILL.md
  version: 1.0.0
  updated: 2026-12-04
  upstream: https://github.com/awslabs/hcls-agent-skills/blob/336e2211c39e/skills/cheminformatics/SKILL.md
  derives_from: "awslabs cheminformatics 的过滤级联顺序、指纹选择表、阈值表与 RDKit 版本坑；本地化重写为中文决策流程并补 SMILES 解析门禁"
metadata:
  author: skills-repo
  category: 计算化学
  difficulty: 进阶
  version: 1.0.0
---

# 化学信息学 / RDKit 工作流

> 把化合物筛选变成"先便宜后昂贵、先结构后性质"的固定级联，避免参数错配与静默失败。

## 何时使用

- 计算一组分子的分子量、LogP、TPSA、HBD/HBA、可旋转键等描述符
- 按 Lipinski / Veber / PAINS 规则过滤化合物库
- 用 Morgan/ECFP 指纹做相似度检索、聚类或骨架分析
- 做匹配分子对（MMP）分析，定位构效关系（SAR）的关键取代基
- 需要把筛选阈值、工具版本写进可复现交接单

## 环境与版本绑定

- 固定 `rdkit==2024.03` 与 `mmpdb==3.1`（上游验证版本），在交接单记录实际版本。
- **指纹 API**：只用 `rdFingerprintGenerator` 模块；`AllChem.GetMorganFingerprintAsBitVect()` 已废弃并将移除。
- **SMILES 解析门禁**：先 `MolFromSmiles(s, sanitize=False)`，再显式 `SanitizeMol()` 放进 try/except。
  默认 `MolFromSmiles` 在部分失败时静默返回 `None`，会把坏结构带进下游统计。

## 过滤级联（便宜在前，昂贵在后）

```
Lipinski（MW/LogP/HBD/HBA） → Veber（TPSA/RotB） → PAINS（仅 HTS 初筛） → 指纹相似度 / MMP
```

| 过滤器 | 规则 | 阈值 | 注意 |
|--------|------|------|------|
| Lipinski MW | ≤ 500 Da | 总违反数 ≤ 1 | 不是二值通过/失败，允许 1 项越界 |
| Lipinski LogP | ≤ 5 | 同上 | — |
| Lipinski HBD / HBA | ≤ 5 / ≤ 10 | 同上 | — |
| Veber TPSA | ≤ 140 Å² | 硬阈值 | — |
| Veber RotB | ≤ 10 | 硬阈值 | — |
| PAINS | A+B+C 目录 | 仅 HTS 初筛用 | 不要套在后期优化化合物上，会误杀 |

## 指纹选择表

| 目标 | 指纹 | 参数 | Tanimoto 阈值 |
|------|------|------|---------------|
| 通用相似度 | Morgan (ECFP4) | radius=2, fpSize=2048 | ≥ 0.7 |
| 高特异匹配 | Morgan (ECFP6) | radius=3, fpSize=4096 | ≥ 0.6 |
| 子结构筛查 | MACCS 166 keys | — | ≥ 0.8 |
| 药效团相似度 | FCFP | radius=2, `GetMorganFeatureAtomInvGen()` | ≥ 0.6 |
| 大规模聚类 | Morgan | radius=2, fpSize=1024 | 速度优先 |

## MMP 分析决策

| 场景 | 工具 | 关键参数 |
|------|------|----------|
| 化合物对的 SAR | mmpdb fragment → index → transform | `--min-pairs 3` |
| 性质预测 | mmpdb predict | 需要带性质数据的索引库 |
| 核心骨架识别 | `rdFMCS.FindMCS()` | `ringMatchesRingOnly=True, completeRingsOnly=True` |
| 大库（>10K） | mmpdb CLI | `--max-variable-size 10` 限制碎片化 |

## 常见坑

- **静默 None**：不做显式 Sanitize 就把 `None` 传给 descriptor 计算，会得到难以定位的异常。
- **阈值当二值**：Lipinski 是"≤1 违反"，不是严格全过；硬套二值会丢掉可用苗头。
- **PAINS 滥用**：PAINS 是 HTS 假阳性过滤器，不是通用毒性判据。
- **跨版本指纹不可比**：radius/fpSize/生成器实现变了，Tanimoto 阈值失去意义，必须重算。

## 边界

本技能只做**计算层面的过滤与统计**，不判断生物学活性真实性、不替代湿实验验证；
正式药物发现管线的编排见 [skills/drug-discovery-pipeline/SKILL.md](../drug-discovery-pipeline/SKILL.md)。
