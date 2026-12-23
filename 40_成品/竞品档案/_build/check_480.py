# -*- coding: utf-8 -*-
"""窄屏实测：480 宽下逐视图量 scrollWidth / clientWidth，并列出右溢出元素。

用法:
    python check_480.py "D:\\RedNoteOps\\40_成品\\竞品档案\\竞品档案.html" [宽=480]

判据（缺一不可）:
    1. 每个视图 页面 scrollWidth == clientWidth（body 与 documentElement 的最大值）
    2. iframe 内文档同样相等（含 <template>+srcdoc 挂载的两章）
    3. 没有元素右边缘越出 clientWidth
不通过就打印越界元素，按 10.4 的两条做法修（宽表竖排 / 注入窄屏样式）。
"""
import json, os, re, subprocess, sys, tempfile, shutil

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]
ROUTES = ["ov", "pml", "qz", "yxh", "live", "gh", "xz"]

# 坑：Edge 159 的 --headless=new 不认 --virtual-time-budget，dump 会在定时器跑完前就打印，
# 而且进程不退出；--headless=old 才把虚拟时间走到位。所以这里固定用 old + 独立 user-data-dir
# （共用默认 profile 时会挂住或直接报 Multiple targets）。
EDGE_ARGS = ["--headless=old", "--disable-gpu", "--no-first-run",
             "--no-default-browser-check", "--allow-file-access-from-files"]


PROBE = """
<script>
(function(){
  var routes=%s, res=[], i=0;
  window.onerror=function(m,s,l){ document.title='MERR#'+m+' @'+l; };
  function inScroller(el, doc){
    /* 被 overflow:auto/scroll 的祖先裁掉 = 能滚到，不算丢内容；只有 overflow:hidden 才算出事 */
    var p = el.parentElement, win = doc.defaultView;
    while (p && p !== doc.documentElement) {
      var ox = win.getComputedStyle(p).overflowX;
      if (ox === 'auto' || ox === 'scroll') return true;
      p = p.parentElement;
    }
    return false;
  }
  function meas(doc){
    var de=doc.documentElement, b=doc.body;
    var cw=de.clientWidth, sw=Math.max(de.scrollWidth, b?b.scrollWidth:0);
    var worst=0, tag='';
    var els=doc.querySelectorAll('body *');
    for(var k=0;k<els.length;k++){
      var r=els[k].getBoundingClientRect();
      if(r.width>0&&r.right>cw+1&&!inScroller(els[k], doc)){
        if(r.right-cw>worst){ worst=Math.round(r.right-cw);
          tag=els[k].tagName.toLowerCase()+(els[k].className?'.'+String(els[k].className).split(' ')[0]:''); }
      }
    }
    return {sw:sw,cw:cw,ov:worst,tag:tag};
  }
  function step(){
    if(i>=routes.length){ document.title='M480#'+JSON.stringify(res); return; }
    var r=routes[i++]; location.hash='#'+r;
    setTimeout(function(){
      var o={r:r}, f;
      o.doc=meas(document);
      f=document.querySelector('#v-'+r+' iframe');
      if(f){ try{ o.ifr=meas(f.contentDocument); }catch(e){ o.ifr={err:1}; } }
      res.push(o); step();
    }, 1200);
  }
  /* 不等 load：页里有 2000 张懒加载图和 3 个 iframe，load 可能永远等不到 */
  setTimeout(step, 1000);
})();
</script>
""" % json.dumps(ROUTES)


def find_edge():
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    raise SystemExit("找不到 msedge.exe")


def run_edge(extra, timeout=120):
    """跑一次 headless，超时后强行收掉（old headless dump 完不退进程是已知行为）。"""
    tmp = os.path.join(tempfile.gettempdir(), "rn-ops-480")
    ud = os.path.join(tmp, "ud")
    shutil.rmtree(ud, ignore_errors=True)
    cmd = [find_edge()] + EDGE_ARGS + ["--user-data-dir=" + ud] + extra
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    try:
        out, _ = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        p.kill()
        out, _ = p.communicate()
    return (out or b"").decode("utf-8", "replace")


def main():
    src = sys.argv[1]
    width = sys.argv[2] if len(sys.argv) > 2 else "480"
    html = open(src, encoding="utf-8").read()
    # 注意：<template> 里塞着别人的整份 HTML，也带 </body>；必须注入到最后一个 </body> 之前，
    # 否则脚本会落进 template 内容里（inert），永远不执行。
    idx = html.rfind("</body>")
    if idx < 0:
        raise SystemExit("html 里没有 </body>，放弃注入")
    probe_html = html[:idx] + PROBE + "\n" + html[idx:]

    tmp = os.path.join(tempfile.gettempdir(), "rn-ops-480")
    os.makedirs(tmp, exist_ok=True)
    page = os.path.join(tmp, "probe.html")
    open(page, "w", encoding="utf-8").write(probe_html)
    url = "file:///" + page.replace("\\", "/")

    dom = run_edge(["--window-size=%s,900" % width, "--virtual-time-budget=40000",
                    "--dump-dom", url])
    m = re.search(r"M480#(\[.*?\])</title>", dom, re.S)
    if not m:
        print("没读到测量结果。DOM 前 400 字：\n" + dom[:400])
        raise SystemExit(1)
    res = json.loads(m.group(1))

    ok = True
    for o in res:
        d, f = o["doc"], o.get("ifr")
        bad = []
        if d["sw"] != d["cw"]:
            bad.append("页面 %d/%d" % (d["sw"], d["cw"]))
        if d["ov"]:
            bad.append("越界 %dpx %s" % (d["ov"], d["tag"]))
        if f and not f.get("err"):
            if f["sw"] != f["cw"]:
                bad.append("iframe %d/%d" % (f["sw"], f["cw"]))
            if f["ov"]:
                bad.append("iframe 越界 %dpx %s" % (f["ov"], f["tag"]))
        flag = "PASS" if not bad else "FAIL"
        if bad:
            ok = False
        print("#%-5s %s  page %d/%d%s" % (o["r"], flag, d["sw"], d["cw"],
                                          ("  <- " + "; ".join(bad)) if bad else ""))
    print("\n总判定:", "PASS（480 宽无横向溢出）" if ok else "FAIL（见上表）")

    # 截图必须用没注入探针的原件：探针会把 hash 停在最后一个路由（#xz）
    shot_src = os.path.join(tmp, "shot.html")
    shutil.copyfile(src, shot_src)
    shot_url = "file:///" + shot_src.replace("\\", "/")
    shot = os.path.join(tmp, "live@%s.png" % width)
    run_edge(["--window-size=%s,2600" % width, "--virtual-time-budget=15000",
              "--screenshot=" + shot, shot_url + "#live"], timeout=90)
    print("截图:", shot, "存在" if os.path.exists(shot) else "缺失")
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
