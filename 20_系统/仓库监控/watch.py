#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""xhs-monitor —— 每日全量监控 GitHub 账号 yinsheng508-byte 的公开变更，有变化才推飞书。

监控面：仓库新增/消失、每个仓库每个分支的 HEAD、tag、release（含资产名）、README 改动、
        仓库描述与主语言变化。用了 git ls-remote 取引用（不耗 API 配额），只在发现变化时
        才调 REST API 取提交信息与 release 明细，所以没变化的一天只花 1 次 API 配额。

用法：
    python3 watch.py              # 正常巡检（cron 用这个）
    python3 watch.py --dry-run    # 只打印将要发的消息，不发、不写 state
    python3 watch.py --baseline   # 强制重建基线（会覆盖 state 并发一条接管消息）
    python3 watch.py --status     # 打印 state 摘要
    python3 watch.py --selftest   # 只验通知通道，发一条测试消息

失败语义：任何一步失败 → 不写 state、不更新仓库快照，写 fail.json 计连续失败，
         发一条 FAILED 通知（不许静默）；下一次成功会自动补齐这段缺口。
"""
import json
import os
import sys
import time
import fcntl
import subprocess
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

ACCOUNT = "yinsheng508-byte"
BASE = "/data/xhs-monitor"
STATE = os.path.join(BASE, "state.json")
FAIL = os.path.join(BASE, "fail.json")
RUNS = os.path.join(BASE, "runs")
LOGDIR = os.path.join(BASE, "log")
LOG = os.path.join(LOGDIR, "run.log")
LOCK = os.path.join(BASE, ".lock")
HOOKCFG = os.path.expanduser("~/.rn-ops/webhook.json")
API = "https://api.github.com"
TZ = timezone(timedelta(hours=8))
UA = "xhs-monitor/1.0 (+debian-laptop daily delta)"
PER_PAGE_COMMITS = 20
MAX_BRANCH_CALLS = 6      # 单仓库单轮最多查几个变化分支的提交明细
MSG_LIMIT = 1500
REF_TIMEOUT = 60          # 单仓库 ls-remote 上限（秒），防止坏网络把一轮拖成半小时
RUN_BUDGET = 420          # 整轮时间预算（秒），超了直接判失败，宁可明天补也不挂死


# ---------------------------------------------------------------- 基础工具
def now():
    return datetime.now(TZ)


def ts():
    return now().strftime("%Y-%m-%d %H:%M:%S")


def log(msg):
    line = "%s %s" % (now().strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    try:
        os.makedirs(LOGDIR, exist_ok=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default
    except Exception as e:
        log("WARN 读取 %s 失败：%s（按空处理）" % (path, e))
        return default


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def local_time(iso):
    """GitHub 的 ISO8601 → 本地 +08 的 'MM-DD HH:MM'。"""
    if not iso:
        return "?"
    try:
        s = iso.replace("Z", "+00:00")
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(TZ).strftime("%m-%d %H:%M")
    except Exception:
        return iso


# ---------------------------------------------------------------- HTTP
class ApiError(Exception):
    pass


class RateLimited(ApiError):
    pass


class SkipRun(ApiError):
    """配额不够，主动跳过这一轮（不取数、不写 state，但要说一声）。"""
    pass


def api(url, tries=3):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": UA,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    last = ""
    for i in range(tries):
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                raw = r.read().decode("utf-8", "replace")
                return json.loads(raw), dict(r.headers)
        except urllib.error.HTTPError as e:
            body = ""
            try:
                body = e.read()[:400].decode("utf-8", "replace")
            except Exception:
                pass
            remain = (e.headers or {}).get("X-RateLimit-Remaining")
            if e.code in (403, 429) and ("rate limit" in body.lower() or remain == "0"):
                raise RateLimited("HTTP%d 配额耗尽 %s" % (e.code, body[:140]))
            if e.code == 404:
                raise ApiError("HTTP404 %s" % url)
            last = "HTTP%d %s" % (e.code, body[:160])
        except Exception as e:
            last = "%s: %s" % (type(e).__name__, e)
        if i < tries - 1:
            time.sleep([3, 8, 20][min(i, 2)])
    raise ApiError("%s -> %s" % (url, last))


def notify(text, level="info", dry=False):
    """发飞书。level: info/ok/alert。webhook 只从本地 ~/.rn-ops/webhook.json 读。"""
    cfg = load_json(HOOKCFG)
    if not cfg or not cfg.get("hook"):
        log("ERROR 通知配置缺失 %s" % HOOKCFG)
        return False
    kw = cfg.get("keyword") or "RedNote"
    mark = {"ok": "✅", "alert": "⚠️"}.get(level, "•")
    body = "%s %s %s" % (mark, kw, text) if not text.startswith(kw) else "%s %s" % (mark, text)
    payload = {"msg_type": "text", "content": {"text": body}}
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    if dry:
        print("[DRY-RUN 不发送] " + body)
        return True
    req = urllib.request.Request(
        cfg["hook"], data=data, headers={"Content-Type": "application/json; charset=utf-8"}
    )
    for i in range(3):
        try:
            with urllib.request.urlopen(req, timeout=20) as r:
                resp = json.loads(r.read().decode("utf-8", "replace"))
            if resp.get("code") == 0 or resp.get("StatusCode") == 0:
                log("NOTIFY ok %s" % body.splitlines()[0][:80])
                return True
            log("ERROR 通知被拒：%s" % json.dumps(resp, ensure_ascii=False)[:200])
        except Exception as e:
            log("ERROR 通知发送失败（第%d次）：%s" % (i + 1, e))
        time.sleep(3)
    return False


# ---------------------------------------------------------------- 数据源
def list_repos():
    out, page = [], 1
    while True:
        url = "%s/users/%s/repos?per_page=100&type=owner&sort=pushed&page=%d" % (API, ACCOUNT, page)
        data, _ = api(url)
        if not data:
            break
        out.extend(data)
        if len(data) < 100:
            break
        page += 1
    return {r["name"]: r for r in out}


def git_refs(repo, tries=2):
    url = "https://github.com/%s/%s" % (ACCOUNT, repo)
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="/bin/true")
    last = ""
    for i in range(tries):
        try:
            p = subprocess.run(
                ["git", "-c", "http.lowSpeedLimit=1000", "-c", "http.lowSpeedTime=15",
                 "ls-remote", "--heads", "--tags", "--", url],
                capture_output=True, text=True, timeout=REF_TIMEOUT, env=env,
            )
            if p.returncode != 0:
                last = (p.stderr or "").strip()[:200]
                raise RuntimeError(last or "rc=%d" % p.returncode)
            heads, tags = {}, {}
            for line in p.stdout.splitlines():
                if "\t" not in line:
                    continue
                sha, ref = line.split("\t", 1)
                if ref.endswith("^{}"):
                    continue
                if ref.startswith("refs/heads/"):
                    heads[ref[11:]] = sha
                elif ref.startswith("refs/tags/"):
                    tags[ref[10:]] = sha
            return heads, tags
        except Exception as e:
            last = str(e)
            if i < tries - 1:
                time.sleep(5)
    raise ApiError("ls-remote %s -> %s" % (repo, last))


def commit_brief(c):
    """API 返回的单条 commit → (sha7, message首行, 作者, 本地时间)。"""
    msg = ((c.get("commit") or {}).get("message") or "").strip().splitlines()
    first = msg[0] if msg else "(无提交说明)"
    if len(msg) > 1 and first == "":
        first = msg[1]
    author = (c.get("author") or {}).get("login") or \
             ((c.get("commit") or {}).get("author") or {}).get("name") or "?"
    when = ((c.get("commit") or {}).get("author") or {}).get("date") or \
           ((c.get("commit") or {}).get("committer") or {}).get("date")
    return c.get("sha", "")[:7], first[:120], author, local_time(when)


def new_commits(repo, branch, old_sha):
    url = "%s/repos/%s/%s/commits?sha=%s&per_page=%d" % (
        API, ACCOUNT, repo, urllib.parse.quote(branch, safe=""), PER_PAGE_COMMITS)
    data, _ = api(url)
    out, seen_old = [], False
    for c in data:
        if c.get("sha") == old_sha:
            seen_old = True
            break
        out.append(commit_brief(c))
    truncated = (not seen_old) and len(data) >= PER_PAGE_COMMITS
    return out, truncated


def repo_releases(repo):
    url = "%s/repos/%s/%s/releases?per_page=10" % (API, ACCOUNT, repo)
    data, _ = api(url)
    out = {}
    for r in data:
        out[r.get("tag_name")] = {
            "name": r.get("name"),
            "published_at": r.get("published_at"),
            "assets": [a.get("name") for a in (r.get("assets") or [])],
        }
    return out


def readme_touched(repo, sha):
    """看这条提交动了哪些文件，判断是否碰了 README。"""
    url = "%s/repos/%s/%s/commits/%s" % (API, ACCOUNT, repo, sha)
    data, _ = api(url)
    names = []
    for f in data.get("files") or []:
        p = f.get("filename") or ""
        if p.split("/")[-1].lower().startswith("readme"):
            names.append(p)
    return names


# ---------------------------------------------------------------- 巡检主体
def snapshot_repo(meta, heads, tags, old=None):
    old = old or {}
    snap = {
        "description": meta.get("description"),
        "language": meta.get("language"),
        "fork": bool(meta.get("fork")),
        "default_branch": meta.get("default_branch") or "main",
        "pushed_at": meta.get("pushed_at"),
        "created_at": meta.get("created_at"),
        "heads": heads,
        "tags": tags,
        "releases": old.get("releases") or {},
        "has_releases": old.get("has_releases", False),
        "first_seen": old.get("first_seen") or ts(),
    }
    return snap


def run(dry=False, baseline=False):
    started = now()
    state = load_json(STATE, {}) or {}
    fail = load_json(FAIL, {}) or {}
    prev_repos = state.get("repos") or {}
    first_time = not prev_repos
    reports = []          # 每条是发给人的一行
    detail = {"started_at": ts(), "account": ACCOUNT, "repos": {}, "changes": []}
    repo_errors = {}

    # 1. 配额预检（rate_limit 本身不耗配额）
    try:
        rl, _ = api("%s/rate_limit" % API)
        core = (rl.get("resources") or {}).get("core") or {}
        remaining, reset = core.get("remaining"), core.get("reset")
        log("配额 remaining=%s reset=%s" % (remaining, local_time(datetime.fromtimestamp(reset, timezone.utc).isoformat() if reset else None)))
        if remaining is not None and remaining < 8 and not first_time and not baseline:
            left = max(0, (reset or 0) - int(time.time()))
            raise SkipRun("API 配额只剩 %s 次（%d 分钟后恢复），本轮刻意不取数，避免取到一半" % (remaining, left // 60 + 1))
    except (SkipRun, RateLimited):
        raise
    except ApiError as e:
        log("WARN rate_limit 预检失败（继续）：%s" % e)

    # 2. 仓库清单
    repos = list_repos()
    log("仓库清单 %d 个" % len(repos))

    # 3. 逐仓库取引用（失败的仓库隔 20 秒补一次；整轮有时间预算）
    refs = {}
    for name in sorted(repos):
        if (now() - started).total_seconds() > RUN_BUDGET:
            raise ApiError("本轮已跑 %d 秒仍未取完引用，判定失败（网络异常），不做半截更新"
                           % (now() - started).total_seconds())
        try:
            heads, tags = git_refs(name)
            refs[name] = (heads, tags)
        except ApiError as e:
            repo_errors[name] = str(e)
            log("ERROR %s 取引用失败：%s" % (name, e))
    if repo_errors and refs:
        log("WARN %d 个仓库取引用失败，20 秒后补取一次：%s" % (len(repo_errors), ",".join(sorted(repo_errors))))
        time.sleep(20)
        for name in sorted(list(repo_errors)):
            try:
                refs[name] = git_refs(name)
                repo_errors.pop(name, None)
                log("补取成功 %s" % name)
            except ApiError as e:
                log("ERROR %s 补取仍失败：%s" % (name, e))
    if not refs:
        raise ApiError("全部仓库取引用失败，首例：%s" % next(iter(repo_errors.values())))

    # 4. 比对
    new_repos = [n for n in sorted(repos) if n not in prev_repos]
    gone_repos = [n for n in sorted(prev_repos) if n not in repos]

    for name in sorted(refs):
        heads, tags = refs[name]
        old = prev_repos.get(name) or {}
        meta = repos[name]
        snap = snapshot_repo(meta, heads, tags, old)
        entry = {"heads": heads, "tags": tags}

        if name in new_repos:
            reports.append("新仓库 %s（%s）：%s" % (
                name, meta.get("language") or "无主语言",
                (meta.get("description") or "无描述").strip()[:80]))
            detail["changes"].append({"repo": name, "type": "new_repo",
                                      "language": meta.get("language"),
                                      "description": meta.get("description")})
            try:
                rel = repo_releases(name)
                snap["releases"] = rel
                snap["has_releases"] = bool(rel)
                for tag in sorted(rel):
                    assets = rel[tag].get("assets") or []
                    reports.append("%s 已有 release %s（%s）" % (
                        name, tag, ("资产 " + ", ".join(assets[:3])) if assets else "无资产"))
            except ApiError as e:
                log("WARN %s 取 release 失败（新仓库，忽略）：%s" % (name, e))
            snap["checked_at"] = ts()
            prev_repos[name] = snap
            detail["repos"][name] = entry
            continue

        # 4.1 元信息变化
        if (old.get("description") or "") != (meta.get("description") or ""):
            reports.append("%s 描述改为：%s" % (name, (meta.get("description") or "（清空）")[:80]))
            detail["changes"].append({"repo": name, "type": "description",
                                      "old": old.get("description"), "new": meta.get("description")})
        if (old.get("language") or "") != (meta.get("language") or ""):
            reports.append("%s 主语言 %s → %s" % (name, old.get("language") or "无", meta.get("language") or "无"))
            detail["changes"].append({"repo": name, "type": "language",
                                      "old": old.get("language"), "new": meta.get("language")})
        if old.get("default_branch") and old["default_branch"] != snap["default_branch"]:
            reports.append("%s 默认分支 %s → %s" % (name, old["default_branch"], snap["default_branch"]))
            detail["changes"].append({"repo": name, "type": "default_branch",
                                      "old": old.get("default_branch"), "new": snap["default_branch"]})

        # 4.2 分支 HEAD 变化
        old_heads = old.get("heads") or {}
        changed_branches = [(b, s, old_heads.get(b)) for b, s in sorted(heads.items())
                            if old_heads.get(b) != s]
        new_branches = [b for b, _, o in changed_branches if o is None]
        for b in new_branches:
            reports.append("%s 新分支 %s @%s" % (name, b, heads[b][:7]))

        commit_reports = 0
        for b, sha, old_sha in changed_branches:
            if b in new_branches:
                continue
            if commit_reports >= MAX_BRANCH_CALLS:
                reports.append("%s 还有更多分支变化未展开（单轮上限 %d）" % (name, MAX_BRANCH_CALLS))
                break
            commit_reports += 1
            try:
                commits, truncated = new_commits(name, b, old_sha)
            except ApiError as e:
                repo_errors[name] = str(e)
                log("ERROR %s/%s 取提交失败：%s" % (name, b, e))
                break
            for sha7, msg, author, when in commits[:5]:
                tagtxt = ("[%s] " % b) if b != snap["default_branch"] else ""
                reports.append("%s %s新提交 %s %s（%s，%s）" % (name, tagtxt, sha7, msg, author, when))
            if len(commits) > 5:
                reports.append("%s %s另有 %d 条新提交未逐条列出" % (name, ("[%s] " % b) if b != snap["default_branch"] else "", len(commits) - 5))
            if truncated:
                reports.append("%s %s新提交超过 %d 条，仅列最近一批" % (name, ("[%s] " % b) if b != snap["default_branch"] else "", PER_PAGE_COMMITS))
            detail["changes"].append({"repo": name, "type": "commits", "branch": b,
                                      "from": old_sha, "to": sha,
                                      "commits": [{"sha": s, "message": m, "author": a, "date": w}
                                                  for s, m, a, w in commits]})
            # README 是否被这批提交碰过（只对默认分支、只花 1 次配额）
            if b == snap["default_branch"] and commits and not dry:
                try:
                    hit = readme_touched(name, sha)
                    if hit:
                        reports.append("%s README 有改动：%s" % (name, ", ".join(hit[:3])))
                        detail["changes"].append({"repo": name, "type": "readme", "files": hit})
                except ApiError as e:
                    log("WARN %s README 检查失败（不影响计数）：%s" % (name, e))

        # 4.3 tag / release
        old_tags = old.get("tags") or {}
        new_tags = sorted(set(tags) - set(old_tags))
        gone_tags = sorted(set(old_tags) - set(tags))
        for t in new_tags:
            reports.append("%s 新 tag %s @%s" % (name, t, tags[t][:7]))
        for t in gone_tags:
            reports.append("%s tag 消失 %s" % (name, t))

        need_release = (new_tags or old.get("has_releases"))
        if need_release:
            try:
                rel = repo_releases(name)
                snap["releases"] = rel
                snap["has_releases"] = bool(rel)
                old_rel = old.get("releases") or {}
                for tag in sorted(set(rel) - set(old_rel)):
                    assets = rel[tag].get("assets") or []
                    reports.append("%s 新 release %s%s（%s）" % (
                        name, tag,
                        ("：资产 " + ", ".join(assets[:4])) if assets else "：无资产",
                        local_time(rel[tag].get("published_at"))))
                    detail["changes"].append({"repo": name, "type": "release", "tag": tag,
                                              "assets": assets,
                                              "published_at": rel[tag].get("published_at")})
            except ApiError as e:
                repo_errors[name] = str(e)
                log("ERROR %s 取 release 失败：%s" % (name, e))

        if name in repo_errors:
            # 这个仓库本轮数据不全，保留旧快照，下一轮重新比对
            snap = old or snap
        detail["repos"][name] = entry
        snap["checked_at"] = ts()
        if name in prev_repos or name in new_repos:
            prev_repos[name] = snap

    for name in gone_repos:
        reports.append("仓库不可见（删除或转私有）：%s" % name)
        detail["changes"].append({"repo": name, "type": "gone"})
        prev_repos.pop(name, None)

    # 5. 有仓库出错 → 整轮算失败，不写 state
    if repo_errors:
        raise ApiError("%d 个仓库本轮取数失败，例：%s" % (len(repo_errors), list(repo_errors.items())[0]))

    # 6. 落盘
    is_baseline = first_time or baseline
    if not dry:
        new_state = {
            "version": 1,
            "account": ACCOUNT,
            "baseline_at": state.get("baseline_at") or ts(),
            "last_run": ts(),
            "last_ok": ts(),
            "repos": prev_repos,
        }
        save_json(STATE, new_state)
        save_json(FAIL, {"consecutive": 0, "last_error": None, "last_fail_at": (fail or {}).get("last_fail_at")})

        rdir = os.path.join(RUNS, now().strftime("%Y-%m"))
        os.makedirs(rdir, exist_ok=True)
        out = os.path.join(rdir, now().strftime("%d-%H%M%S") + ("-baseline" if is_baseline else "-delta") + ".json")
        detail.update({"finished_at": ts(), "baseline": is_baseline,
                       "repos_total": len(prev_repos), "change_count": len(detail["changes"])})
        save_json(out, detail)
        save_json(os.path.join(RUNS, "last.json"), detail)
        log("快照写入 %s" % out)

    # 7. 发通知
    n_head = sum(len(v.get("heads") or {}) for v in prev_repos.values())
    n_tag = sum(len(v.get("tags") or {}) for v in prev_repos.values())
    catchup = "（补报：上一轮失败的通知当时没发出去）" if (fail or {}).get("notify_failed") else ""
    if is_baseline:
        notify("账号 %s 监控已接管：%d 个仓库、%d 条分支、%d 个 tag 记入基线；"
               "每日 09:00 巡检，有变化才汇报。" % (ACCOUNT, len(prev_repos), n_head, n_tag),
               level="ok", dry=dry)
    elif reports:
        head = "账号 %s 今日 %d 项变化%s" % (ACCOUNT, len(reports), catchup)
        lines = [head] + ["· " + r for r in reports]
        text = "\n".join(lines)
        if len(text) > MSG_LIMIT:
            text = text[:MSG_LIMIT] + "\n…（已截断，全量见 251:/data/xhs-monitor/runs/）"
        notify(text, level="info", dry=dry)
    else:
        log("无变化，不发消息")
        if (fail or {}).get("consecutive"):
            notify("账号 %s 监控已恢复（此前连续失败 %d 次），今日无变化。%s"
                   % (ACCOUNT, fail.get("consecutive"), catchup), level="ok", dry=dry)

    log("完成：变化 %d 项，耗时 %.1fs" % (len(reports), (now() - started).total_seconds()))
    return 0


# ---------------------------------------------------------------- 入口
def main():
    args = set(sys.argv[1:])
    dry = "--dry-run" in args
    baseline = "--baseline" in args

    if "--help" in args or "-h" in args:
        print(__doc__)
        return 0

    if "--status" in args:
        st = load_json(STATE, {}) or {}
        fl = load_json(FAIL, {}) or {}
        repos = st.get("repos") or {}
        print("账号      : %s" % st.get("account", ACCOUNT))
        print("基线时间  : %s" % st.get("baseline_at", "-"))
        print("上次成功  : %s" % st.get("last_ok", "-"))
        print("仓库数    : %d" % len(repos))
        for n in sorted(repos):
            r = repos[n]
            print("  %-32s %-10s heads=%d tags=%d releases=%d checked=%s" % (
                n, r.get("language") or "-", len(r.get("heads") or {}),
                len(r.get("tags") or {}), len(r.get("releases") or {}), r.get("checked_at", "-")))
        print("连续失败  : %s %s" % (fl.get("consecutive", 0), fl.get("last_error") or ""))
        return 0

    if "--selftest" in args:
        ok = notify("监控通道自检：%s 这条是测试消息。" % now().strftime("%F %T"), level="ok", dry=dry)
        return 0 if ok else 1

    os.makedirs(BASE, exist_ok=True)
    lockf = open(LOCK, "w")
    try:
        fcntl.flock(lockf, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        log("上一轮还在跑，本轮退出")
        return 0

    try:
        return run(dry=dry, baseline=baseline)
    except SkipRun as e:
        skipped, err = True, str(e)
    except RateLimited as e:
        skipped, err = False, "配额/频率受限：%s" % e
    except ApiError as e:
        skipped, err = False, "取数失败：%s" % e
    except Exception as e:
        skipped, err = False, "未预期错误：%s: %s" % (type(e).__name__, e)
    finally:
        pass

    # 失败：不写 state，只记失败，并通知
    fail = load_json(FAIL, {}) or {}
    consecutive = int(fail.get("consecutive") or 0) + 1
    if not dry:
        try:
            save_json(FAIL, {"consecutive": consecutive, "last_error": err, "last_fail_at": ts()})
        except Exception:
            pass
    log("FAILED(%d) %s" % (consecutive, err))
    if skipped:
        text = ("跳过（连续第 %d 轮没取到数）：账号 %s 本轮未取数，state 未更新，下一轮自动补齐。原因：%s"
                % (consecutive, ACCOUNT, err[:200]))
        sent = notify(text, level="alert", dry=dry)
    else:
        sent = notify("FAILED（连续 %d 次）：账号 %s 本轮监控未完成。原因：%s。"
                      "state 未更新，下一轮自动补齐这段缺口。" % (consecutive, ACCOUNT, err[:220]),
                      level="alert", dry=dry)
    if not sent and not dry:
        # 连通知都发不出去（例如整条网络断了）：记下来，等下一次成功时补报，绝不静默
        try:
            save_json(FAIL, {"consecutive": consecutive, "last_error": err,
                             "last_fail_at": ts(), "notify_failed": True})
        except Exception:
            pass
        log("WARN 本轮 FAILED 通知未送达，已记 notify_failed 待下轮补报")
    return 1


if __name__ == "__main__":
    sys.exit(main())
