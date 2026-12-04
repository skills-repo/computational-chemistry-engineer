# 计算化学与分子模拟（computational-chemistry-engineer）

计算化学技能库：RDKit 化学信息学、OpenMM/MDAnalysis 分子动力学、AutoDock Vina 分子对接、
生成→对接→亲和力药物发现管线与 ADMET 证据分级。把"跑出结果"变成有版本绑定、有计数对账、
有结论边界的可复现计算流程。

采用 **superpower 架构**：根 `SKILL.md` 只做路由，`references/` 放深层 playbook（按需加载），
`skills/` 是细粒度可安装单元，`scripts/` 是确定性门禁，`assets/` 是模板。

## 安装

```bash
# 整库安装（推荐）：路由层 + 全部 references/scripts/assets
npx skills add skills-repo/computational-chemistry-engineer

# 单技能安装：只要某一个细粒度能力
npx skills add skills-repo/computational-chemistry-engineer@cheminformatics-rdkit
npx skills add skills-repo/computational-chemistry-engineer@molecular-dynamics-simulation
npx skills add skills-repo/computational-chemistry-engineer@molecular-docking-vina
npx skills add skills-repo/computational-chemistry-engineer@drug-discovery-pipeline
```

> 单技能亦可用子路径 URL：`https://github.com/skills-repo/computational-chemistry-engineer/tree/main/skills/<name>`
> （skills CLI 根技能遮蔽下 `@` 语法可能不可用，子路径 URL 已实测有效）。

## 子技能清单

| 子技能 | 类型 | 覆盖 | 上游来源 |
|--------|------|------|----------|
| `cheminformatics-rdkit` | derived | SMILES 解析、描述符、Lipinski/Veber/PAINS、指纹、MMP | awslabs/hcls-agent-skills |
| `molecular-dynamics-simulation` | derived | OpenMM 建体系、力场、最小化、轨迹分析、收敛边界 | k-dense-ai/scientific-agent-skills |
| `molecular-docking-vina` | derived | 受体/配体准备、网格盒、exhaustiveness、重对接门禁 | awslabs/hcls-agent-skills |
| `drug-discovery-pipeline` | derived | 生成→对接→打分编排、计数对账、ADMET 证据分级 | nvidia-bionemo + mims-harvard |

derived 4/4 = 100%（≥75%）。

## 目录结构

```
SKILL.md          L1 路由入口
references/       L2 深层 playbook（筛选级联 / 模拟效度 / 管线治理）
skills/           L3 四个细粒度子技能
scripts/          L4 确定性门禁（筛选记录 / 管线预算）
assets/           L5 记录与预算模板
```

## 脚本用法

```bash
python3 scripts/screening_gate.py --selfcheck
python3 scripts/screening_gate.py --input assets/screening-record.example.json --strict
python3 scripts/pipeline_budget_gate.py --selfcheck
python3 scripts/pipeline_budget_gate.py --input assets/pipeline-budget.example.json --strict --json
```

## 边界

- 通用数值仿真（ODE/PDE、稳定性）见 `skills-repo/scientific-computing-engineer`。
- 通用机器学习建模见 `skills-repo/machine-learning-engineer`。
- 只做计算层面过滤、模拟与编排，不替用户拍板湿实验或临床决策；plan-only 交付不读凭据。

## License

MIT
