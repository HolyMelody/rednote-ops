# -*- coding: utf-8 -*-
"""公共路径、状态读写与日志模块（竞品日报流水线内部使用）。"""
import datetime
import json
import pathlib
import shutil
import time

BASE = pathlib.Path(r"D:\RedNoteOps\20_系统\竞品情报")
DATA = BASE / "data"
LOGS = BASE / "logs"
STATE = BASE / "state"
SNAP_DIR = pathlib.Path(r"D:\RedNoteOps\90_归档\竞品调查\06_站点快照")

INPUTS = {
    "wechat": pathlib.Path(r"D:\RedNoteOps\90_归档\竞品调查\03_公众号抓取\articles.json"),
    "xhs": pathlib.Path(r"D:\RedNoteOps\90_归档\竞品调查\04_小红书\notes.json"),
    "jobs": pathlib.Path(r"D:\RedNoteOps\90_归档\竞品调查\05_招聘\jobs.json"),
}

NOTIFY_PS1 = r"C:\Users\xyh\.rn-ops\notify.ps1"

SEEN_FILE = STATE / "seen.json"
JOB_BASELINE = STATE / "job-baseline.json"
TODAY_FILE = DATA / "today.json"
PENDING_TXT = DATA / "pending.txt"
PENDING_JSON = DATA / "pending.json"
INBOX_FILE = DATA / "inbox.json"

SITE_TARGETS = [
    {"key": "liuliangfeng.com", "url": "https://liuliangfeng.com"},
    {"key": "data.liuliangfeng.com", "url": "https://data.liuliangfeng.com"},
]


def ensure_dirs():
    for d in (DATA, LOGS, STATE, SNAP_DIR):
        d.mkdir(parents=True, exist_ok=True)


def today_str():
    return datetime.date.today().isoformat()


def now_iso():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def log_line(message, name=None):
    """追加一行带时间戳的日志；name 缺省落到当日运行日志。"""
    ensure_dirs()
    stamp = now_iso()
    fname = name or f"run-{today_str()}.log"
    path = LOGS / fname
    with path.open("a", encoding="utf-8") as f:
        f.write(f"[{stamp}] {message}\n")


def _repair_corrupt(path: pathlib.Path, label: str, default):
    """状态文件损坏：备份后重建为空状态，并在日志写明。"""
    backup = path.with_name(f"{path.stem}.corrupt-{int(time.time())}{path.suffix}")
    try:
        shutil.copy2(path, backup)
    except OSError:
        backup = None
    save_json(path, default)
    log_line(f"{label} 状态文件损坏，已备份至 {backup} 并重建为空状态", name="state-repair.log")


def load_json(path: pathlib.Path, default):
    """读取 JSON；文件缺失返回 default；损坏自愈（备份重建）。"""
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError):
        _repair_corrupt(path, path.name, default)
        return default


def save_json(path: pathlib.Path, payload):
    ensure_dirs()
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    tmp.replace(path)


def load_seen():
    data = load_json(SEEN_FILE, {"seen": {}})
    if not isinstance(data, dict) or not isinstance(data.get("seen"), dict):
        _repair_corrupt(SEEN_FILE, "seen")
        return {"seen": {}}
    return data


def save_seen(seen: dict):
    save_json(SEEN_FILE, seen)


def load_job_baseline():
    data = load_json(JOB_BASELINE, {"ids": []})
    if not isinstance(data, dict) or not isinstance(data.get("ids"), list):
        _repair_corrupt(JOB_BASELINE, "job-baseline")
        return {"ids": []}
    return data


def save_job_baseline(ids):
    save_json(JOB_BASELINE, {"ids": sorted(str(i) for i in ids)})
