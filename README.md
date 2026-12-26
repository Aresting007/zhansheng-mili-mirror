# 战神米粒之家 · 公开镜像（访客可见层）

这是主站 `https://zhansheng-mili.app.workbuddy.host` 的公开镜像，**只包含访客可见内容**：

- 赛前对照单（`prematch/*.html`）
- 已发布的博客文章
- 战神侃球大数据移动版（`/kanqiu/`，独立 H5，数据为 `data/unifiedProbs.json` + `data/oddsRules.json`）

会员模块（进球模型、比分模型、热度图、数据详情、复盘看板、联赛数据、后台管理）不在本仓库、不打包、不部署。

## 工作方式

GitHub Actions（`.github/workflows/deploy-mirror.yml`）每次运行：

1. 用 sharecode 换主站会话 cookie，从主站下载最新 `prematch/manifest.json` 与各日期对照单 HTML
2. 以主站 Origin 读取云端 `blog_posts` 中 `status=published` 的文章（匿名只读 RLS）
3. 用 sharecode 会话从主站 `/data/` 拉取侃球数据（`unifiedProbs.json` / `oddsRules.json`），失败回退仓库快照
4. 先 `vite.mirror.config.js` 构建主镜像，再 `vite.kanqiu.config.js` 构建侃球 H5 到 `dist-mirror/kanqiu/`（`publicDir` 指向 `site/public-mirror`，不会带上主站的 `public/data`）
5. 部署到 GitHub Pages

定时：每日北京时间 19:30、21:30（UTC 11:30、13:30），也可手动触发。

## 本地预览

```bash
python scripts/export_mirror_data.py --prematch main
cd site && npm install && npm run build
cd site && MIRROR_BASE=/zhansheng-mili-mirror/ npm run build && cd dist-mirror && mv mirror.html index.html && python -m http.server 8891
# 本地预览：http://127.0.0.1:8891/ 与 http://127.0.0.1:8891/kanqiu/
```
