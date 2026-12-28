# -*- coding: utf-8 -*-
"""一条命令跑完所有前置检查（运转手册 §5.6 的口径统一入口）。

跑什么：
  1. check_index_refs.py          编号一致性（R1 引用不存在 / R2 已废止 / R4 格式）
  2. check_forbidden_words.py     禁用词（corpus 模式：手册语料里的规则原文引用不算违规）
  3. check_copy_gate.py --selftest 文案闸门自检（三例不同退出码）
  4. check_topic_gate.py --selftest 选题门自检（三档判定）
  5. check_calendar_consistency.py 日历复算校验
  6. check_duibiao_consistency.py 对标池一致性（CSV/JSON/组统计/供给档/交叉表/重跑字节）
  7. 站点（可选，--site）：audit_site_rules.py 审 `_deploy/index.html`

用法：
    python -B -X utf8 20_系统/check_all.py
    python -B -X utf8 20_系统/check_all.py --site
    python -B -X utf8 20_系统/check_all.py --json

退出码：0 全 PASS；1 有 FAIL（逐行给出哪个工具失败、返回码多少）；2 有工具缺失。
"""
import argparse
import io
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = [sys.executable, "-B", "-X", "utf8"]

STEPS = [
    ("编号一致性", ["20_系统/check_index_refs.py"]),
    ("禁用词（语料）", ["20_系统/check_forbidden_words.py"]),
    ("文案闸门自检", ["20_系统/check_copy_gate.py", "--selftest"]),
    ("选题门自检", ["20_系统/check_topic_gate.py", "--selftest"]),
    ("日历复算校验", ["20_系统/check_calendar_consistency.py"]),
    ("对标池一致性", ["20_系统/check_duibiao_consistency.py"]),
]
SITE = ("站点规则审计", ["40_成品/总站/_build/audit_site_rules.py"])


def run(script_parts):
    path = os.path.join(ROOT, script_parts[0])
    if not os.path.exists(path):
        return None, "脚本不存在：%s" % script_parts[0]
    p = subprocess.run(PY + [path] + script_parts[1:], cwd=ROOT,
                       capture_output=True)
    out = (p.stdout + p.stderr).decode("utf-8", "replace")
    return p.returncode, out


def tail(out, n=3):
    lines = [l for l in out.strip().splitlines() if l.strip()]
    return lines[-n:] if lines else ["（无输出）"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--site", action="store_true", help="加跑站点规则审计")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    steps = list(STEPS)
    if args.site:
        steps.append(SITE)

    rows, bad, missing = [], [], []
    for name, cmd in steps:
        rc, out = run(cmd)
        if rc is None:
            missing.append((name, out))
            rows.append({"name": name, "rc": None, "status": "MISSING", "tail": [out]})
            continue
        status = "PASS" if rc == 0 else ("FAIL" if rc == 1 else "ERR(%d)" % rc)
        rows.append({"name": name, "rc": rc, "status": status, "tail": tail(out)})
        if rc != 0:
            bad.append((name, rc))

    if args.json:
        print(json.dumps({"steps": rows, "fail": len(bad), "missing": len(missing)},
                         ensure_ascii=False, indent=2))
    else:
        print("前置检查总表（%d 项）\n" % len(rows))
        for r in rows:
            print("[%s] %-14s rc=%s" % (r["status"], r["name"], r["rc"]))
            for line in r["tail"]:
                print("      %s" % line[:110])
        print()
        if bad:
            print("判定：FAIL —— %s" % "、".join("%s(rc=%d)" % b for b in bad))
        elif missing:
            print("判定：ERR —— 缺 %d 个脚本" % len(missing))
        else:
            print("判定：全 PASS")
    if missing:
        return 2
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
