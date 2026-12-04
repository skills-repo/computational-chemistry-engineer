#!/usr/bin/env python3
"""筛选级联与对接设置的确定性门禁（superpower Level A）。

校验一个筛选记录 JSON：
1. Lipinski（≤1 违反）/ Veber（TPSA≤140, RotB≤10）阈值
2. 重对接 RMSD < 2 Å（对接设置可信的前提）
3. 网格盒每轴 20–30 Å、exhaustiveness 合理
4. 阶段计数单调不增（input≥pass≥下一阶段 input），无静默丢弃

用法：
  python3 screening_gate.py --input record.json [--strict] [--json]
  python3 screening_gate.py --selfcheck [--json]
"""
import argparse
import json
import sys

LIPINSKI_MAX_VIOLATIONS = 1
VEBER_TPSA_MAX = 140.0
VEBER_ROTB_MAX = 10
REDOCK_RMSD_MAX = 2.0
BOX_MIN, BOX_MAX = 20.0, 30.0
COUNT_FIELDS = ("input", "pass", "fail")


def check(record):
    errs = []
    mol = record.get("molecule", {})
    mol_name = mol.get("name") or mol.get("smiles") or "<unknown>"

    # 1. SMILES 解析：必须显式声明 sanitized，禁止静默 None
    if not mol.get("smiles"):
        errs.append("molecule.smiles 缺失：身份未确定，禁止进入下游计算")
    if mol.get("parse_result") == "None" or mol.get("sanitize_ok") is False:
        errs.append(f"{mol_name}: SMILES 解析/sanitize 失败却流入统计（静默 None 坑）")
    if "sanitize_ok" not in mol:
        errs.append("molecule.sanitize_ok 缺失：未记录显式 SanitizeMol 结果")

    # 2. Lipinski / Veber
    violations = mol.get("lipinski_violations")
    if violations is None:
        errs.append("molecule.lipinski_violations 缺失")
    elif not isinstance(violations, int) or violations < 0:
        errs.append("molecule.lipinski_violations 必须是非负整数")
    elif violations > LIPINSKI_MAX_VIOLATIONS:
        errs.append(f"Lipinski 违反 {violations} 项 > {LIPINSKI_MAX_VIOLATIONS}")

    tpsa, rotb = mol.get("tpsa"), mol.get("rotatable_bonds")
    if tpsa is None or tpsa > VEBER_TPSA_MAX:
        errs.append(f"TPSA {tpsa} 缺失或 > {VEBER_TPSA_MAX} Å²")
    if rotb is None or rotb > VEBER_ROTB_MAX:
        errs.append(f"可旋转键 {rotb} 缺失或 > {VEBER_ROTB_MAX}")

    # 3. 对接设置：重对接 RMSD 门禁
    dock = record.get("docking", {})
    if record.get("stage") == "docking" or dock:
        rmsd = dock.get("redock_rmsd")
        if rmsd is None:
            errs.append("docking.redock_rmsd 缺失：对接设置未验证")
        elif rmsd >= REDOCK_RMSD_MAX:
            errs.append(f"重对接 RMSD {rmsd} ≥ {REDOCK_RMSD_MAX} Å：先修准备/网格盒")
        box = dock.get("box_axes", [])
        if not box or len(box) != 3:
            errs.append("docking.box_axes 必须是三维尺寸数组")
        else:
            for i, side in enumerate(box):
                if not (BOX_MIN <= side <= BOX_MAX):
                    errs.append(f"网格盒轴 {i}={side} Å 不在 [{BOX_MIN},{BOX_MAX}]")
        exh = dock.get("exhaustiveness")
        if exh is not None and exh < 8:
            errs.append(f"exhaustiveness {exh} < 8：不可信")

    # 4. 阶段计数对账：input = pass + fail，且 pass ≥ 0
    stages = record.get("stages", [])
    if not stages:
        errs.append("stages 缺失：无法对账")
    prev_pass = None
    for i, st in enumerate(stages):
        for f in COUNT_FIELDS:
            if f not in st:
                errs.append(f"stages[{i}].{f} 缺失")
        if all(f in st for f in COUNT_FIELDS):
            if st["input"] != st["pass"] + st["fail"]:
                errs.append(f"stages[{i}] 计数不平：input {st['input']} != pass {st['pass']} + fail {st['fail']}")
            if st["pass"] < 0 or st["fail"] < 0:
                errs.append(f"stages[{i}] 出现负计数")
            if prev_pass is not None and st["input"] != prev_pass:
                errs.append(f"stages[{i}].input {st['input']} != 上一阶段 pass {prev_pass}：疑似静默丢弃")
            prev_pass = st["pass"]

    return errs


GOOD = {
    "stage": "docking",
    "molecule": {"name": "aspirin", "smiles": "CC(=O)Oc1ccccc1C(=O)O", "sanitize_ok": True,
                 "lipinski_violations": 0, "tpsa": 63.6, "rotatable_bonds": 3},
    "docking": {"redock_rmsd": 1.4, "box_axes": [24, 24, 24], "exhaustiveness": 32},
    "stages": [
        {"name": "lipinski", "input": 100, "pass": 90, "fail": 10},
        {"name": "veber", "input": 90, "pass": 80, "fail": 10},
        {"name": "docking", "input": 80, "pass": 60, "fail": 20},
    ],
}

BAD = {
    "stage": "docking",
    "molecule": {"name": "bad", "smiles": "", "sanitize_ok": False,
                 "lipinski_violations": 3, "tpsa": 180.0, "rotatable_bonds": 15},
    "docking": {"redock_rmsd": 2.6, "box_axes": [12, 40, 24], "exhaustiveness": 4},
    "stages": [
        {"name": "lipinski", "input": 100, "pass": 90, "fail": 5},
        {"name": "veber", "input": 88, "pass": 80, "fail": 8},
    ],
}


def main():
    ap = argparse.ArgumentParser(description="筛选级联与对接设置门禁")
    ap.add_argument("--input", help="筛选记录 JSON 文件")
    ap.add_argument("--selfcheck", action="store_true", help="跑内置好/坏样本验证门禁有效性")
    ap.add_argument("--strict", action="store_true", help="有问题退出 1")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    args = ap.parse_args()

    if args.selfcheck:
        good_errs = check(GOOD)
        bad_errs = check(BAD)
        ok = not good_errs and len(bad_errs) >= 6
        result = {"selfcheck": "PASS" if ok else "FAIL",
                  "good_errors": good_errs, "bad_error_count": len(bad_errs),
                  "bad_errors": bad_errs}
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else
              f"selfcheck={result['selfcheck']} good_errs={len(good_errs)} bad_errs={len(bad_errs)}")
        return 0 if ok else 1

    if not args.input:
        ap.error("需要 --input 或 --selfcheck")

    with open(args.input, encoding="utf-8") as f:
        record = json.load(f)
    errs = check(record)
    result = {"ok": not errs, "errors": errs}
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else
          ("OK\n" if not errs else "\n".join("ERROR: " + e for e in errs)))
    return 1 if (errs and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
