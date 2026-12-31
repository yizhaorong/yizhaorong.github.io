# yizhaorong.github.io

个人 GitHub Pages 静态站点，托管个人博客，以及各 App 的隐私政策、使用条款、支持页与产品介绍页（主要供 App Store Connect 及各渠道填写 URL）。

## 基本信息

| 项目 | 信息 |
|---|---|
| 线上地址 | https://yizhaorong.github.io/ |
| 仓库 | https://github.com/yizhaorong/yizhaorong.github.io |
| 默认分支 | `master` |
| 部署方式 | GitHub Pages 纯静态发布（`.nojekyll`，推送后约 40–70 秒生效） |
| 技术形态 | Hexo 7.3.0 + NexT 7.8.0（Muse 方案）构建产物，仓库内无 Hexo 源工程 |
| 维护指南 | [AGENTS.md](./AGENTS.md)（修改前请先阅读） |
| 校验脚本 | [scripts/check_site.py](./scripts/check_site.py) |
| CI 工作流 | [.github/workflows/site-checks.yml](./.github/workflows/site-checks.yml) |

## PrintStudio 对外链接

| 用途 | 英文 | 简体中文 |
|---|---|---|
| 产品主页（Marketing URL） | https://yizhaorong.github.io/PrintStudio/ | https://yizhaorong.github.io/PrintStudio/index-zh.html |
| 隐私政策 | https://yizhaorong.github.io/PrintStudio/Privacy.html | https://yizhaorong.github.io/PrintStudio/Privacy-zh.html |
| 支持页（Support URL） | https://yizhaorong.github.io/PrintStudio/Support.html | https://yizhaorong.github.io/PrintStudio/Support-zh.html |

PrintStudio 6 个页面均为独立静态模板（内联 CSS、无 Hexo 壳），具备完整 OG/Twitter 元数据、中英文 1200×630 分享封面、3 条 `hreflang`、每页 1 个 JSON-LD、`skip-link`、`<main id="main">`、无障碍与黑白打印样式；产品页含 4 张真实 Release 截图。代表性资源：

- https://yizhaorong.github.io/PrintStudio/og-image.jpg
- https://yizhaorong.github.io/PrintStudio/og-image-zh.jpg
- https://yizhaorong.github.io/PrintStudio/screenshots/printstudio-home.webp
- https://yizhaorong.github.io/favicon.ico
- https://yizhaorong.github.io/sitemap.xml

## 目录概览

| 路径 | 内容 |
|---|---|
| `index.html`、`2024/`、`archives/` | 博客首页、文章与归档（Hexo 构建产物，手工维护） |
| `PrintStudio/` | PrintStudio 中英文产品页、隐私政策、支持页及图标/OG/截图资源 |
| `CandyMatch/`、`DSOne/`、`gaomercam/`、`template/` | 其余 App 的隐私政策与使用条款 |
| `articles/vision.html`、`vision方案调研/` | Vision 方案调研长文与草稿页 |
| `css/`、`js/`、`lib/`、`images/` | Hexo 主题样式、脚本、依赖库与站点图片（影响全站） |
| `404.html`、`sitemap.xml`、`.nojekyll` | 自定义 404、手工维护站点地图、纯静态发布标记 |
| `app-ads.txt`、`robots.txt`、`googled71e3b9859e99d7a.html` | 根目录运营/验证文件，内容不可随意改动 |

完整文件清单、冻结 URL 与内容事实约束见 [AGENTS.md](./AGENTS.md)。

## 本地校验

```bash
# 提交前必跑：HTML/链接/图片/元数据/JSON-LD/冻结页面/结构校验
python3 scripts/check_site.py

# 线上检查冻结政策页、冻结支持页与根目录运营 URL（共 12 个 URL）
python3 scripts/check_site.py --live
```

2026-12-31 已验证结果：

- 静态校验与 `--live` 校验均通过（20 个 HTML 页面、728 个本地引用、26 张图片、sitemap 19 个 URL）。
- Playwright + axe-core（WCAG 2.2 AA）复验 0 问题；skip-link 激活后焦点落在 `MAIN`。
- 320/375/390/414/768/1280 宽度下 sticky header 不遮挡锚点；明暗打印样式均为黑白高对比。
- 线上 PrintStudio 6 个页面、新增图标/OG/截图及核心 URL 均返回 200；不存在路径返回自定义 404。

## 当前工程状态

- 最近一次已上线功能提交：`94bfb5e docs: improve PrintStudio metadata, visuals, and accessibility`（2026-12-31）。
- 本 README 用于汇总工程信息，本身不是站点页面。
- 工作区保留两个未跟踪的空白审计截图（`audit-app-privacy.png`、`audit-version-page.png`），不提交、不纳入站点。
- 外部 uptime 监控、自定义域名/响应安全头需在仓库外配置；PrintStudio App 仓库 `AppStoreSubmission/` 部分文档仍待在该仓库内同步（本仓库未改动只读 App 仓库）。
