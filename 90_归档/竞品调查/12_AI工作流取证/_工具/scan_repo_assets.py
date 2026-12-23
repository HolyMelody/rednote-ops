# -*- coding: utf-8 -*-
"""12_AI工作流取证 · 15 竞品仓库提示词与工作流资产扫描（只读）。

输出 02_竞品仓库资产\repo_assets.json：
  - 每仓：head commit、提交作者（git log %an|%ae）、文件计数、资产清单
  - 资产类型：SKILL主控 / 系统提示词 / Agent配置 / 规范参考 / 提示词模板 /
              版式模板JSON / 工作流源码 / 配置词表 / MCP相关 / 站点前端 / README
  - 每条：路径、行数、SHA256 前10位、标题/首行、关键片段（前 180 字）
排除：node_modules / .git / __pycache__ / 字体ttf / 效果图与样张图 / 输出产物目录。
"""
import os, json, hashlib, subprocess, datetime, re

ROOT = r"D:\RedNoteOps\30_数据\竞品仓库镜像"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "02_竞品仓库资产", "repo_assets.json")

EXCLUDE_DIRS = {"node_modules", ".git", "__pycache__", "PPT输出", "输出项目",
                "输入资料", "_dl", "效果图", "样张图", "assets", "fonts"}
# assets 目录内仅保留 json 模板/配置，剔除字体与图片
KEEP_EXT = {".md", ".json", ".yaml", ".yml", ".py", ".js", ".ts", ".html", ".css", ".txt"}

SYS_PROMPT_FILES = {"AGENTS.md", "CLAUDE.md", "CODEX.md", "GEMINI.md",
                    "CODEBUDDY.md", "memory.md"}


def sha10(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()[:10]


def classify(rel, fn):
    low = "/" + rel.replace("\\", "/")
    if fn == "SKILL.md":
        return "SKILL主控"
    if fn in SYS_PROMPT_FILES:
        return "系统提示词"
    if "/agents/" in low and fn.endswith((".yaml", ".yml")):
        return "Agent配置"
    if "/references/" in low and fn.endswith(".md"):
        return "规范参考"
    if "/templates/" in low:
        return "提示词模板" if fn.endswith(".md") else "版式模板JSON"
    if "/scenes/" in low or ("/assets/" in low and fn.endswith(".json")):
        return "版式模板JSON"
    if "/scripts/" in low and fn.endswith(".py"):
        return "工作流源码"
    if "/src/" in low and fn.endswith((".py", ".ts", ".js")):
        return "工作流源码"
    if fn in ("config.example.json", "fonts.json", "rules.json") or "/config/" in low:
        return "配置词表"
    if fn == "README.md":
        return "README"
    if fn.endswith(".html") or "/my-site/" in low:
        return "站点前端"
    return None


def excerpt(p, n=180):
    try:
        txt = open(p, encoding="utf-8", errors="ignore").read()
    except Exception:
        return ""
    lines = [x.strip() for x in txt.splitlines() if x.strip() and not x.strip().startswith("---")]
    head = " / ".join(lines[:2])[:n]
    return head


def authors(repo_path):
    try:
        out = subprocess.run(["git", "-C", repo_path, "log", "--format=%an|%ae", "--all"],
                             capture_output=True, text=True, timeout=20).stdout
        agg = {}
        for line in out.splitlines():
            if "|" in line:
                n, e = line.split("|", 1)
                agg[(n, e)] = agg.get((n, e), 0) + 1
        return [{"name": n, "email": e, "commits": c} for (n, e), c in
                sorted(agg.items(), key=lambda kv: -kv[1])]
    except Exception as e:
        return [{"error": repr(e)}]


def head_commit(repo_path):
    try:
        return subprocess.run(["git", "-C", repo_path, "rev-parse", "HEAD"],
                              capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return "NOT_FOUND"


def detect_mcp(repo_path, rel_files):
    """看依赖清单是否含 MCP SDK；源码里是否出现 mcp server 字样。"""
    notes = []
    dep_files = ["package.json", "pyproject.toml"] + [
        os.path.basename(p) for p in rel_files if p.startswith("requirements")]
    for dep in dep_files:
        dp = os.path.join(repo_path, dep)
        if not os.path.exists(dp):
            continue
        try:
            txt = open(dp, encoding="utf-8", errors="ignore").read().lower()
            if "mcp" in txt or "modelcontextprotocol" in txt:
                hits = [ln.strip() for ln in txt.splitlines()
                        if "mcp" in ln or "modelcontextprotocol" in ln]
                notes.append("%s 依赖: %s" % (dep, "; ".join(hits[:3])))
        except Exception:
            pass
    mcp_hits = []
    for f in rel_files:
        if f.endswith((".py", ".js", ".ts")):
            p = os.path.join(repo_path, f)
            try:
                t = open(p, encoding="utf-8", errors="ignore").read()
                if "mcp" in t.lower() and ("server" in t.lower() or "Server" in t):
                    mcp_hits.append(f)
            except Exception:
                pass
    if mcp_hits:
        notes.append("MCP 相关源码: " + ", ".join(mcp_hits[:5]))
    return notes


def main():
    repos = [d for d in os.listdir(ROOT)
             if os.path.isdir(os.path.join(ROOT, d)) and d != "_meta"]
    report = {"generatedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
              "repo_count": len(repos), "repos": []}
    for repo in sorted(repos):
        rp = os.path.join(ROOT, repo)
        assets, rel_files = [], []
        for dirpath, dirs, files in os.walk(rp):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            for fn in files:
                ext = os.path.splitext(fn)[1].lower()
                if ext not in KEEP_EXT:
                    continue
                p = os.path.join(dirpath, fn)
                rel = os.path.relpath(p, rp)
                rel_files.append(rel)
                typ = classify(rel, fn)
                if not typ:
                    continue
                try:
                    lines = sum(1 for _ in open(p, encoding="utf-8", errors="ignore"))
                except Exception:
                    lines = 0
                assets.append({
                    "type": typ,
                    "path": rel.replace("\\", "/"),
                    "lines": lines,
                    "sha256_10": sha10(p),
                    "excerpt": excerpt(p),
                })
        by_type = {}
        for a in assets:
            by_type[a["type"]] = by_type.get(a["type"], 0) + 1
        report["repos"].append({
            "repo": repo,
            "head": head_commit(rp),
            "authors": authors(rp),
            "mcp_notes": detect_mcp(rp, rel_files),
            "asset_count": len(assets),
            "by_type": by_type,
            "assets": assets,
        })
    json.dump(report, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in report["repos"]:
        print(r["repo"], r["asset_count"], r["by_type"], "authors=",
              [(a["name"], a["commits"]) for a in r["authors"]])
    print("->", OUT)


if __name__ == "__main__":
    main()
