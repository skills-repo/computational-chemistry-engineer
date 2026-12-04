# AGENTS.md — Agent 使用指引

## 加载顺序（渐进式）

1. 先读根 `SKILL.md`：判断任务属于"方法论决策"还是"具体落地动作"。
2. 方法论决策 → 按路由表读对应 `references/*.md`（筛选级联 / 模拟效度 / 管线治理）。
3. 具体落地动作 → 读对应 `skills/<name>/SKILL.md`。
4. 需要确定性检查 → 调 `scripts/`，用 `assets/` 模板生成输入 JSON。

## 目录约定（superpower 架构）

- `SKILL.md`：L1 路由层，只做索引，不写方法论，≤150 行。
- `references/`：L2 深层 playbook，含决策树/阈值/坑/检查清单，按需加载。
- `skills/`：L3 可单独安装的细粒度能力，每个含 `source` 字段（derived）。
- `scripts/`：L4 确定性门禁，均支持 `--help` / `--json` / `--strict` / `--selfcheck`。
- `assets/`：L5 记录与预算模板。

## 领域硬规则

1. **身份先行**：任何描述符/对接/ADMET 计算前先确定化合物身份（canonical SMILES / PubChem CID），不猜。
2. **便宜优先**：结构过滤在前、昂贵计算在后；每阶段 input=pass+fail，下一阶段 input=上阶段 pass。
3. **验证前置**：对接设置必须重对接 RMSD < 2 Å；MD 必须报告收敛证据，否则不信任结果。
4. **结论不越界**：单轨迹不给自由能、T3 预测不当实验结论、对接打分不等于活性。
5. **预算硬线**：六类计数不越上限、过滤不足不偷偷补量、plan-only 不读凭据/不调用服务。
6. **缺失输入即停**：缺受体/靶序列就停在前序阶段并交接，不用占位符编造。

## 交叉引用相对深度

从 `skills/<name>/SKILL.md` 回链 `references/` 必须写 `../../references/x.md`，
不能写 `references/x.md`（会从子技能目录解析到不存在的路径）。

## 边界

通用数值仿真见 `skills-repo/scientific-computing-engineer`，通用 ML 建模见
`skills-repo/machine-learning-engineer`。本库不替用户拍板湿实验或临床决策。
