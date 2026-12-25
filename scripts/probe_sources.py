# -*- coding: utf-8 -*-
"""数据源连通性探测（供 GitHub Actions 首轮验证用，只读、不改任何数据文件）

用法：
    python scripts/probe_sources.py

输出每个源的 状态码 / 耗时 / 响应字节数 / 是否像有效数据，并写 probe_sources_result.json。
退出码：0 表示至少竞彩网关可用；1 表示全部关键源不可用。
"""
import json
import time
import urllib.request
import urllib.error
import os

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"

SOURCES = [
    ("竞彩网关-赛程/赔率", "https://webapi.sporttery.cn/gateway/uniform/football/getMatchCalculatorV1.qry?poolCode=hhad,had&channel=c"),
    ("竞彩网关-赛果", "https://webapi.sporttery.cn/gateway/uniform/football/getMatchResultV1.qry?matchPage=1&pageSize=5&pageNo=1&isFix=0&matchBeginDate=&matchEndDate=&leagueId=&pageFlag=1&pcOrWap=1"),
    ("500-竞彩比分页", "https://trade.500.com/jczq/"),
    ("ESPN-英超积分榜", "https://site.web.api.espn.com/apis/v2/sports/soccer/eng.1/standings"),
    ("FPL-bootstrap", "https://fantasy.premierleague.com/api/bootstrap-static/"),
    ("football-data", "https://www.football-data.co.uk/mmz4281/2526/E0.csv"),
]


def probe(name, url):
    t0 = time.time()
    rec = {"name": name, "url": url, "ok": False, "status": None, "bytes": 0, "ms": 0, "note": ""}
    try:
        req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
        with urllib.request.urlopen(req, timeout=25) as r:
            body = r.read()
            rec["status"] = r.status
            rec["bytes"] = len(body)
            rec["ok"] = r.status == 200 and len(body) > 200
            head = body[:200].decode("utf-8", "ignore")
            rec["note"] = head[:120].replace("\n", " ")
    except urllib.error.HTTPError as e:
        rec["status"] = e.code
        rec["note"] = "HTTPError"
    except Exception as e:
        rec["note"] = type(e).__name__ + ": " + str(e)[:100]
    rec["ms"] = int((time.time() - t0) * 1000)
    return rec


def main():
    rows = [probe(n, u) for n, u in SOURCES]
    for r in rows:
        print(("OK  " if r["ok"] else "FAIL"), r["name"], "status=", r["status"], "bytes=", r["bytes"], "ms=", r["ms"], r["note"][:80])
    out = {"probedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "rows": rows}
    with open("probe_sources_result.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    # 关键源：竞彩网关
    key_ok = any(r["ok"] and "竞彩网关" in r["name"] for r in rows)
    print("KEY_OK=", key_ok)
    raise SystemExit(0 if key_ok else 1)


if __name__ == "__main__":
    main()
