#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
outputs（产物台账）幂等写入脚本。

口径：
- 幂等键：output_id（台账自身展示编号，O-0001 递增）；查到记录则更新，查不到才新建。
- 外键一律存业务 ID 文本：topic_id / content_id / 资料来源清单（SRC-xxx 分号分隔）/
  对标竞品清单（BCH-xxx 分号分隔）；不使用 link 字段做唯一真相。
- 状态对齐《运转手册》§7.4：选题中 → 资料齐 → 待判定 → 已判定 → 已成稿 → 待发布 → 已发布 → 已售；
  fail 打回时状态回退，退回层写明闸门 A/B/C/D。
- 不写 formula / lookup / 系统字段：本周新增、停滞超3天由表内公式自动计算。

用法：
    python3 upsert_outputs.py --record sample_O-0001.json
    cat record.json | python3 upsert_outputs.py --record -
    python3 upsert_outputs.py --record sample_O-0001.json --dry-run

环境变量（均可覆盖）：
    LARK_CLI     lark-cli 可执行路径
    BASE_TOKEN   多维表格 app_token
    TABLE_ID     outputs 表 table_id
"""

import argparse
import json
import os
import subprocess
import sys

DEFAULT_CLI = "/home/user/vm/resource-loader/bin/lark-cli"
DEFAULT_BASE = "XtMxbyouKaoKRgskxLHcptwrnbf"
DEFAULT_TABLE = "tbl7HdpbAUhaDa3p"

# 公式字段，禁止作为普通 CellValue 写入
READONLY_FIELDS = {"本周新增", "停滞超3天"}

# 单选字段（值为单元素数组）
SELECT_FIELDS = {"产物类型", "判定结果", "状态", "是否进下一轮选题"}


def cli():
    return os.environ.get("LARK_CLI", DEFAULT_CLI)


def run_cli(args, dry_run=False):
    """执行 lark-cli，返回解析后的 JSON；dry-run 时只打印请求。"""
    cmd = [cli()] + args
    if dry_run:
        print("[dry-run]", " ".join(cmd))
        return {"ok": True, "data": {}}
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    if proc.returncode != 0:
        raise SystemExit(f"CLI 调用失败：{' '.join(cmd)}\n{proc.stderr.strip() or proc.stdout.strip()}")
    try:
        payload = json.loads(proc.stdout)
    except json.JSONDecodeError:
        raise SystemExit(f"CLI 返回非 JSON：{proc.stdout[:500]}")
    if not payload.get("ok"):
        raise SystemExit(f"CLI 返回错误：{json.dumps(payload.get('error', {}), ensure_ascii=False)}")
    return payload


def find_record_id(output_id, dry_run=False):
    """按 output_id 精确查重，返回 record_id；查不到返回 None。"""
    flt = json.dumps(
        {"logic": "and", "conditions": [["output_id", "==", output_id]]},
        ensure_ascii=False,
    )
    payload = run_cli(
        [
            "base", "+record-list",
            "--base-token", os.environ.get("BASE_TOKEN", DEFAULT_BASE),
            "--table-id", os.environ.get("TABLE_ID", DEFAULT_TABLE),
            "--filter-json", flt,
            "--format", "json",
            "--limit", "10",
        ],
        dry_run,
    )
    data = payload.get("data", {})
    fields = data.get("fields") or []
    rows = data.get("data") or []
    record_ids = data.get("record_id_list") or []
    if "output_id" not in fields or not rows:
        return None
    col = fields.index("output_id")
    for idx, row in enumerate(rows):
        if row[col] == output_id and idx < len(record_ids):
            return record_ids[idx]
    return None


def normalize(record):
    """清空值不落库；单选规整为单元素数组；剔除只读公式字段。"""
    out = {}
    for key, value in record.items():
        if key in READONLY_FIELDS:
            continue
        if value is None or value == "" or value == []:
            continue
        if key in SELECT_FIELDS:
            if isinstance(value, list):
                value = value[0] if value else None
            if value is None:
                continue
            value = [value]
        out[key] = value
    return out


def upsert(record, dry_run=False):
    record = normalize(record)
    output_id = record.get("output_id")
    if not output_id:
        raise SystemExit("缺少必填字段 output_id")

    table_id = os.environ.get("TABLE_ID", DEFAULT_TABLE)
    base_token = os.environ.get("BASE_TOKEN", DEFAULT_BASE)
    record_id = find_record_id(output_id, dry_run)

    args = [
        "base", "+record-upsert",
        "--base-token", base_token,
        "--table-id", table_id,
    ]
    if record_id:
        args += ["--record-id", record_id]
        action = "update"
    else:
        action = "create"
    args += ["--json", json.dumps(record, ensure_ascii=False)]

    run_cli(args, dry_run)
    if not record_id and not dry_run:
        record_id = find_record_id(output_id)
    result = {
        "action": action,
        "output_id": output_id,
        "record_id": record_id,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return result


def main():
    ap = argparse.ArgumentParser(description="outputs 台账幂等写入")
    ap.add_argument("--record", required=True, help="记录 JSON 文件路径；- 表示从 stdin 读取")
    ap.add_argument("--dry-run", action="store_true", help="只打印请求，不写表")
    args = ap.parse_args()

    if args.record == "-":
        record = json.load(sys.stdin)
    else:
        with open(args.record, encoding="utf-8") as fh:
            record = json.load(fh)

    upsert(record, dry_run=args.dry_run)


if __name__ == "__main__":
    main()
