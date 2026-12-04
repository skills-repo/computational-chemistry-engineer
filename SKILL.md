---
name: computational-chemistry-engineer
description: >-
  计算化学与分子模拟技能库：RDKit 描述符与类药性过滤、OpenMM/MDAnalysis 分子动力学与轨迹分析、
  AutoDock Vina 分子对接与重对接验证、生成→对接→亲和力三段药物发现管线与 ADMET 证据分级。
  把"跑出结果"变成有版本绑定、有计数对账、有结论边界的可复现计算流程。
  触发词："计算化学"、"分子模拟"、"RDKit"、"分子动力学"、"分子对接"、"虚拟筛选"、"药物发现"、"ADMET"、"SMILES"、"类药性"。
agent_created: true
metadata:
  version: 1.0.0
  category: 计算化学
  difficulty: 进阶
  architecture: superpower
---

# 计算化学与分子模拟

> 把 AI 助手变成一名计算化学搭档：先确定分子身份与筛选顺序，再选对工具跑出可验证的结果，最后守住结论边界不越界。

本技能采用 **superpower 架构**：`SKILL.md` 只做路由，深层 playbook 放在 `references/` 中
**按需加载**，细粒度能力放在 `skills/` 子技能，确定性任务交给 `scripts/`，可复用模板放在 `assets/`。

本技能聚焦**计算化学与分子模拟**（小分子过滤、动力学、对接、药物发现管线），不覆盖通用数值仿真
（ODE/PDE、稳定性由 `skills-repo/scientific-computing-engineer` 负责）与通用机器学习建模
（由 `skills-repo/machine-learning-engineer` 负责）——三者是邻域而非重叠。

## 何时使用

- 用 RDKit 计算分子描述符、做 Lipinski/Veber/PAINS 过滤或指纹相似度检索
- 解析 SMILES、规范化去重、做匹配分子对（MMP）构效分析
- 用 OpenMM 建立蛋白/配体体系、选力场、跑最小化与生产 MD，用 MDAnalysis 分析轨迹
- 用 AutoDock Vina 做受体/配体准备、网格盒设置、重对接验证与虚拟筛选
- 编排生成→对接→亲和力的药物发现管线，做计数对账与缺失输入交接
- 对候选做 ADMET / 类药性剖析，按证据等级判断是否推进
- 需要在交付前用确定性门禁检查筛选级联、对接设置与管线预算

## 能力索引（超级技能路由）

| 任务 | 读取 / 调用 | 关键词（grep 线索） |
|------|------------|---------------------|
| 化合物库收窄的级联顺序与计数对账 | [references/screening-cascade.md](references/screening-cascade.md) | 筛选级联 便宜优先 Lipinski Veber PAINS shortlist 计数对账 |
| MD 效度、收敛与"跑完≠算对"结论边界 | [references/simulation-validity.md](references/simulation-validity.md) | 分子动力学 收敛 力场 平衡 副本 RMSD 轨迹 结论边界 |
| 药物发现管线的证据分级与凭据/预算边界 | [references/drug-discovery-governance.md](references/drug-discovery-governance.md) | 药物发现 管线 ADMET T2 T3 hERG 预算 凭据 plan-only |
| 描述符/过滤/指纹/MMP 的具体计算调用 | [skills/cheminformatics-rdkit/SKILL.md](skills/cheminformatics-rdkit/SKILL.md) | RDKit SMILES 描述符 五规则 Tanimoto MMP 指纹 |
| 建体系/力场/最小化/轨迹分析的具体调用 | [skills/molecular-dynamics-simulation/SKILL.md](skills/molecular-dynamics-simulation/SKILL.md) | OpenMM MDAnalysis 力场 溶剂 最小化 RMSD RMSF 轨迹 |
| 受体配体准备/网格盒/对接/重对接门禁 | [skills/molecular-docking-vina/SKILL.md](skills/molecular-docking-vina/SKILL.md) | 对接 Vina PDBQT 网格盒 exhaustiveness 重对接 RMSD |
| 生成→对接→打分编排与 ADMET 剖析 | [skills/drug-discovery-pipeline/SKILL.md](skills/drug-discovery-pipeline/SKILL.md) | GenMol DiffDock Boltz2 ADMET 类药性 预算 计数 |

> 路由规则：先判断任务属于"方法论决策"还是"具体落地动作"。做级联顺序、收敛判断、证据分级决策读
> `references/`；要跑具体计算或对接直接调 `skills/`。层间交叉引用用 `../../references/x.md`。

## 内置脚本（确定性、可重复执行）

- [scripts/screening_gate.py](scripts/screening_gate.py) — 筛选级联与对接设置的确定性门禁：校验 SMILES 记录、Lipinski/Veber 阈值、
  重对接 RMSD、盒子尺寸与计数对账；`--selfcheck` 跑内置好/坏样本，`--strict` 有问题退 1。
- [scripts/pipeline_budget_gate.py](scripts/pipeline_budget_gate.py) — 药物发现管线预算门禁：校验六类计数不越用户上限、
  valid/unique 不足未偷偷追加、plan-only 交付不含凭据；`--strict` 可直接做 CI 门禁。

运行示例：

```bash
python3 scripts/screening_gate.py --help
python3 scripts/screening_gate.py --selfcheck --json
python3 scripts/screening_gate.py --input assets/screening-record.example.json --strict
python3 scripts/pipeline_budget_gate.py --input assets/pipeline-budget.example.json --strict --json
```

## 模板资源

- [assets/screening-record.example.json](assets/screening-record.example.json) — 筛选级联记录模板：每阶段计数、阈值、SMILES 与重对接 RMSD。
- [assets/pipeline-budget.example.json](assets/pipeline-budget.example.json) — 管线预算模板：requested/returned/valid/unique/docked/affinity_scored 六类计数与硬上限。

## 核心原则（始终遵循）

1. **身份先行**：任何描述符、对接或 ADMET 计算前先确定化合物身份（canonical SMILES / PubChem CID），不猜。
2. **便宜优先**：结构过滤在前、昂贵结构基计算在后；每步单独计数，不混算、不静默丢弃。
3. **验证前置**：对接设置必须用重对接 RMSD < 2 Å 验证，MD 必须报告收敛证据，否则不信任下游结果。
4. **渐进式加载**：先读路由表与对应 `references/`，再动手；不凭记忆猜工具版本与 API。
5. **结论不越界**：单轨迹不给自由能、T3 预测不当实验结论、对接打分不等于活性；明确声明边界。
6. **明确边界**：本技能只做计算层面的过滤、模拟与编排，不替用户拍板湿实验或临床决策；
   plan-only 交付不读凭据、不碰服务端点。

## 与其他技能协作

- 通用数值仿真（ODE/PDE、稳定性、多组仿真）→ `skills-repo/scientific-computing-engineer`
- 通用机器学习建模（PyTorch、CV、Agent SDK）→ `skills-repo/machine-learning-engineer`
- 批处理和可复现脚本编排 → `skills-repo/productivity-master`
- 结果文档与交接单撰写 → `skills-repo/docs-writer`
