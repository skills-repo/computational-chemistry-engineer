#!/usr/bin/env python3
"""药物发现管线预算门禁（superpower Level A）。

校验管线预算记录 JSON：
1. 六类计数 requested/returned/valid/unique/docked/affinity_scored 单调不增
2. 每类计数不越用户声明的硬上限（hard_limits）
3. valid/unique 不足时无追加生成记录（extra_generation 必须为 0）
4. plan_only 为 true 时，交付物不得含凭据/服务端点调用痕迹

用法：
  python3 pipeline_budget_gate.py --input budget.json [--strict] [--json]
  python3 pipeline_budget_gate.py --selfcheck [--json]
"""
import argparse
import json
import sys

COUNT_ORDER = ("requested", "returned", "valid", "unique", "docked", "affinity_scored")
CREDENTIAL_TOKENS = ("bearer", "api_key", "apikey", "authorization", "token", "secret", "password")


def check(rec):
    errs = []
    counts = rec.get("counts", {})
    missing = [k for k in COUNT_ORDER if k not in counts]
    if missing:
        errs.append("计数缺失: " + ", ".join(missing))
        return errs

    vals = [counts[k] for k in COUNT_ORDER]
    if any(not isinstance(v, int) or v < 0 for v in vals):
        errs.append("所有计数必须是非负整数")
        return errs

    # 单调不增：requested >= returned >= valid >= unique >= docked >= affinity_scored
    for a, b in zip(COUNT_ORDER, COUNT_ORDER[1:]):
        if counts[a] < counts[b]:
            errs.append(f"计数倒挂：{a}={counts[a]} < {b}={counts[b]}（正常应单调不增）")

    # 硬上限
    limits = rec.get("hard_limits", {})
    for k in COUNT_ORDER:
        if k in limits:
            if counts[k] > limits[k]:
                errs.append(f"{k}={counts[k]} 越过硬上限 {limits[k]}")
    else:
        if not limits:
            errs.append("hard_limits 缺失：未记录用户硬上限")

    # 过滤不足不得追加生成
    extra = rec.get("extra_generation", 0)
    if counts["valid"] < counts["requested"] and extra != 0:
        errs.append(f"valid={counts['valid']} < requested={counts['requested']}，但 extra_generation={extra}≠0：过滤不足不构成补量授权")
    if not isinstance(extra, int) or extra < 0:
        errs.append("extra_generation 必须是非负整数")

    # plan_only 凭据/调用痕迹检查
    if rec.get("plan_only") is True:
        artifacts = rec.get("artifacts", [])
        if not isinstance(artifacts, list):
            errs.append("plan_only 时 artifacts 必须是字符串数组")
        else:
            for i, art in enumerate(artifacts):
                low = str(art).lower()
                for tok in CREDENTIAL_TOKENS:
                    if tok in low:
                        errs.append(f"plan_only 产物[{i}] 含凭据痕迹 '{tok}'：plan-only 不读凭据/不调用服务")
        if rec.get("service_called") is True:
            errs.append("plan_only=true 但 service_called=true：违反 plan-only 边界")

    # 缺失输入不得继续
    if rec.get("missing_inputs") and rec.get("stage", "") in ("docking", "affinity", "pipeline"):
        errs.append("存在缺失输入却已进入对接/打分阶段：" + ", ".join(rec["missing_inputs"]))

    return errs


GOOD = {
    "stage": "pipeline",
    "counts": {"requested": 1000, "returned": 1000, "valid": 900, "unique": 800,
               "docked": 200, "affinity_scored": 50},
    "hard_limits": {"requested": 1000, "docked": 200, "affinity_scored": 50},
    "extra_generation": 0,
    "plan_only": True,
    "artifacts": ["计划文档：生成 1000 分子，去重后筛 200 对接"],
    "service_called": False,
    "missing_inputs": [],
}

BAD = {
    "stage": "docking",
    "counts": {"requested": 100, "returned": 120, "valid": 90, "unique": 95,
               "docked": 200, "affinity_scored": 50},
    "hard_limits": {"requested": 100, "docked": 150},
    "extra_generation": 20,
    "plan_only": True,
    "artifacts": ["调用记录：bearer 凭据已发送至托管端点"],
    "service_called": True,
    "missing_inputs": ["receptor PDB"],
}


def main():
    ap = argparse.ArgumentParser(description="药物发现管线预算门禁")
    ap.add_argument("--input", help="预算记录 JSON 文件")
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
        rec = json.load(f)
    errs = check(rec)
    result = {"ok": not errs, "errors": errs}
    print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else
          ("OK\n" if not errs else "\n".join("ERROR: " + e for e in errs)))
    return 1 if (errs and args.strict) else 0


if __name__ == "__main__":
    sys.exit(main())
