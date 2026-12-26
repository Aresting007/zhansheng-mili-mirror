# -*- coding: utf-8 -*-
"""公开镜像站数据导出（只导「访客可见层」：已发布博客 + 赛前对照单 + 侃球数据快照）

用法：
    python scripts/export_mirror_data.py                # 联网拉云端已发布文章 + 复制对照单
    python scripts/export_mirror_data.py --offline      # 不联网，只复制对照单与本地侃球数据（本地调试用）

产出（默认写到 site/public-mirror/，由 vite.mirror.config.js 作为 publicDir 打进 dist-mirror）：
    blog.json                已发布文章（title/author/created_at/summary/html/views）
    prematch/                manifest.json + 每日对照单 HTML
    data/unifiedProbs.json   侃球统一模型概率（主站 /data/ 拉取，失败回退本地/已有快照）
    data/oddsRules.json      侃球联赛画像与规则（同上）
"""
import argparse
import http.cookiejar
import json
import os
import re
import shutil
import sys
import time
import urllib.request
import urllib.error

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(ROOT, "site")
OUT_DEFAULT = os.path.join(SITE, "public-mirror")

# 云端公开配置（与 site/src/cloud.js 一致：publishableKey 只表明应用身份，权限由服务端 RLS 控制）
CLOUD_BASE = "https://zhansheng-mili.app.workbuddy.host"
CLOUD_KEY = "wbpk_ZXdku7QrZ0TUxMwsSVxubJ_e964zB4g1sepV0WAFGe24MmiD2tLBOtJ"
# 服务端按 Origin 精确匹配，导出时带主站 Origin 读「已发布」文章（RLS 允许 anon 读 published）
MAIN_ORIGIN = "https://zhansheng-mili.app.workbuddy.host"
SHARE_CODE = "3ZXBO65PES"

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"


def plain_summary(html, length=150):
    text = re.sub(r"<[^>]+>", " ", str(html or ""))
    text = text.replace("&nbsp;", " ").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    text = re.sub(r"\s+", " ", text).strip()
    return text[:length] + "..." if len(text) > length else text


def fmt_dt(val):
    if not val:
        return ""
    s = str(val).replace("T", " ")[:16]
    return s


def fetch_published():
    url = CLOUD_BASE + "/.cloud/database/rest/blog_posts?select=*&status=eq.published&order=created_at.desc"
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "x-wb-webapp-access-key": CLOUD_KEY,
        "Origin": MAIN_ORIGIN,
        "Accept": "application/json",
    })
    with urllib.request.urlopen(req, timeout=30) as r:
        rows = json.loads(r.read().decode("utf-8"))
    out = []
    for r in rows:
        html = r.get("content") or ""
        # 正文若引用了 wbcloud:// 私有图片，镜像站无法签名 → 去掉该 img 标签，避免破图
        html = re.sub(r"<img[^>]+src=[\"']wbcloud://[^\"']+[\"'][^>]*>", "", html)
        out.append({
            "id": r.get("id"),
            "title": r.get("title") or "",
            "author": r.get("author") or "管理员",
            "created_at": fmt_dt(r.get("created_at")),
            "summary": r.get("summary") or plain_summary(html),
            "html": html,
            "image_url": r.get("image_url") or "",
            "views": r.get("views") or 0,
        })
    return out


def copy_prematch_local(out_dir):
    src = os.path.join(SITE, "public", "prematch")
    dst = os.path.join(out_dir, "prematch")
    if not os.path.isdir(src):
        return 0
    files = [n for n in os.listdir(src) if n.endswith(".html") or n == "manifest.json"]
    if not files:
        return 0
    os.makedirs(dst, exist_ok=True)
    for name in files:
        shutil.copy2(os.path.join(src, name), os.path.join(dst, name))
    return len(files)


# 侃球 H5 依赖的数据文件（体积小，公开只读）
KANQIU_FILES = ("unifiedProbs.json", "oddsRules.json")


def main_opener():
    """用 sharecode 换主站会话 cookie，返回可访问主站静态数据与对照单的 opener。"""
    jar = http.cookiejar.CookieJar()
    opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    entry = f"{CLOUD_BASE}/?sharecode={SHARE_CODE}"
    opener.open(urllib.request.Request(entry, headers={"User-Agent": UA}), timeout=30).read()
    return opener


def export_kanqiu_data(out_dir, offline=False):
    """导出侃球数据到 <out>/data/：主站拉最新 → 本地 site/public/data → 保留已有快照。"""
    dst = os.path.join(out_dir, "data")
    os.makedirs(dst, exist_ok=True)
    local_dir = os.path.join(SITE, "public", "data")
    opener = None
    if not offline:
        try:
            opener = main_opener()
        except Exception as e:
            print("[warn] 主站会话建立失败，侃球数据改用本地/快照:", type(e).__name__, str(e)[:160])
    res = {}
    for name in KANQIU_FILES:
        target = os.path.join(dst, name)
        if opener is not None:
            try:
                raw = opener.open(urllib.request.Request(f"{CLOUD_BASE}/data/{name}", headers={"User-Agent": UA}), timeout=60).read()
                json.loads(raw)  # 必须合法 JSON 才覆盖，避免把错误页写进去
                tmp = target + ".tmp"
                with open(tmp, "wb") as f:
                    f.write(raw)
                os.replace(tmp, target)
                res[name] = "main"
                continue
            except Exception as e:
                print(f"[warn] 主站下载 {name} 失败:", type(e).__name__, str(e)[:160])
        local = os.path.join(local_dir, name)
        if os.path.isfile(local):
            shutil.copy2(local, target)
            res[name] = "local"
        elif os.path.isfile(target):
            res[name] = "keep existing"
        else:
            res[name] = "missing"
            print(f"[error] {name} 无来源可用（主站下载失败，本地与快照均无）")
    return res


def fetch_prematch_main(out_dir):
    """从主站下载公开对照单：先用 sharecode 换会话 cookie，再取 manifest 与各日期 HTML。"""
    dst = os.path.join(out_dir, "prematch")
    os.makedirs(dst, exist_ok=True)
    opener = main_opener()
    base = f"{CLOUD_BASE}/prematch/"
    raw = opener.open(urllib.request.Request(base + "manifest.json", headers={"User-Agent": UA}), timeout=30).read()
    manifest = json.loads(raw.decode("utf-8"))
    with open(os.path.join(dst, "manifest.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(manifest, ensure_ascii=False, indent=1))

    n = 1
    for d in manifest.get("dates", []):
        html = opener.open(urllib.request.Request(base + f"{d}.html", headers={"User-Agent": UA}), timeout=60).read()
        with open(os.path.join(dst, f"{d}.html"), "wb") as f:
            f.write(html)
        n += 1
    try:
        idx = opener.open(urllib.request.Request(base + "index.html", headers={"User-Agent": UA}), timeout=30).read()
        with open(os.path.join(dst, "index.html"), "wb") as f:
            f.write(idx)
        n += 1
    except Exception:
        pass
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=OUT_DEFAULT)
    ap.add_argument("--prematch", choices=["auto", "local", "main"], default="auto")
    ap.add_argument("--offline", action="store_true", help="不联网，只复制本地对照单")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    n_pm = 0
    if args.prematch in ("auto", "local"):
        n_pm = copy_prematch_local(args.out)
    if args.prematch == "main" or (args.prematch == "auto" and n_pm == 0):
        try:
            n_pm = fetch_prematch_main(args.out)
            print("prematch from main:", n_pm)
        except Exception as e:
            print("[warn] 从主站下载对照单失败:", type(e).__name__, str(e)[:200])
            n_pm = 0
    else:
        print("prematch local files:", n_pm)

    # 侃球 H5 数据：不阻断构建，失败时保留已有快照
    try:
        res = export_kanqiu_data(args.out, offline=args.offline)
        print("kanqiu data:", res)
    except Exception as e:
        print("[warn] 导出侃球数据异常:", type(e).__name__, str(e)[:200])

    if args.offline:
        print("offline: 跳过博客导出")
        return 0

    blog_path = os.path.join(args.out, "blog.json")
    try:
        posts = fetch_published()
    except Exception as e:
        print("[warn] 拉取已发布文章失败:", type(e).__name__, str(e)[:200])
        if os.path.exists(blog_path):
            print("  保留仓库中已有的 blog.json，继续构建")
            return 0
        print("[error] 且本地没有 blog.json，无法继续")
        return 1
    with open(os.path.join(args.out, "blog.json"), "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=1)
    print("blog.json posts:", len(posts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
