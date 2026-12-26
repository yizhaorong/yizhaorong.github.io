# AGENTS.md — yizhaorong.github.io 维护指南

本文件供 DSH 及后续维护者阅读。修改站点前先读完本文件；新增/删除/重命名文件后请同步更新下方清单。

## 1. 项目定位与部署

- **用途**：GitHub Pages 静态站点，托管个人博客，以及各 App 的隐私政策、使用条款（主要给 App Store Connect / 各渠道填 URL）。
- **线上地址**：`https://yizhaorong.github.io/`
- **远程仓库**：`git@github.com:yizhaorong/yizhaorong.github.io.git`，默认分支 `master`。
- **技术形态**：Hexo 7.3.0 + NexT 7.8.0（Muse 方案）的**构建产物**，当前共 71 个站点文件（加上本文件共 72 个受版本控制的文件）。
- **没有源工程**：仓库中没有 `_config.yml`、`package.json`、`source/`、`themes/`，本机也没有对应 Hexo 源工程。**不要运行 `hexo g` / `hexo clean` / `npm install`**，也不要期待配置能重新生成页面；维护方式是直接编辑本仓库的静态 HTML。
- **注意**：这些 HTML 是生成产物，若以后找回 Hexo 源工程并重新构建，手工修改可能被覆盖；届时优先在源工程中改。

### 线上访问规则

- GitHub Pages 支持省略 `.html`：`/PrintStudio/Privacy.html` 与 `/PrintStudio/Privacy` 均可访问（实测均 200）。
- App Store Connect 建议填带 `.html` 的完整 URL。
- **不要重命名既有目录、文件名或永久链接**；App Store 页面 URL 可能已提交，路径大小写敏感（如 `CandyMatch`、`DSOne`、`TermOfUse.html`）。
- 新增页面/改动推送后，GitHub Pages 需要几十秒重新部署（实测约 40 秒）；用 `curl` 确认返回 200 后再告知用户已生效。

## 2. 关键维护规则

1. **新 App 开新目录**：在仓库根目录新建 `<AppName>/`，不要改动其他 App 的目录。典型文件：
   - `<AppName>/Privacy.html`（英文主版本）
   - `<AppName>/Privacy-zh.html`（简体中文版，可选）
2. **新页面模板**：以 `PrintStudio/Privacy.html` / `PrintStudio/Privacy-zh.html` 为壳模板，它们的品牌、meta、canonical 是正确的：
   - `lang`、`title`、`meta description`、`og:*`、`article:*`、`link rel=canonical` 都要写真实的 `https://yizhaorong.github.io/...`；
   - 不要沿用旧页面的 `http://example.com/...`；
   - 如果按新 App 品牌独立展示，可像 PrintStudio 页一样把页头站点标题、`og:site_name`、侧栏作者、页脚作者改为 App 名，并去掉标题末尾的 `| Hexo`。
3. **页面壳结构**：保留 `PrintStudio` / `DSOne` 页里的完整结构——`<head>` 中的 `/css/main.css`、`/lib/font-awesome/css/all.min.css`、`hexo-configurations` 脚本、noscript 样式；页头（Home / Archives）；侧栏 TOC；页脚；7 个主题脚本（`anime.min.js`、`velocity*.js`、`utils.js`、`motion.js`、`schemes/muse.js`、`next-boot.js`）。
4. **TOC 与锚点**：`post-toc-wrap` 里每个 `href="#..."` 必须能在正文找到对应 `id="..."`；正文标题 id 可用英文 ASCII（PrintStudio 中英文页共用同一套 id），中英文两页结构保持镜像对应。
5. **双语政策**：英文页与中文页互相提供语言切换链接；两页内容、日期同步更新。PrintStudio 日期写作 `December 25, 2026` / `2026年12月25日`。
6. **隐私政策内容真实性**：内容必须对应 App 实际行为。修改 PrintStudio 前检查独立 App 仓库中的 `App/PrivacyInfo.xcprivacy`、`App/Info.plist`、`App/ProjectStore.swift`、`App/ExportService.swift`、`App/SettingsView.swift`、`App/OnboardingView.swift` 是否变化。**不要把其他 App 的第三方 SDK（Firebase/AdMob）条款复制到 PrintStudio**。
7. **既有页面**：除非用户明确要求，不要顺手改旧 App 政策、旧页面默认 meta（`example.com`、`John Doe`、`Hexo`）或删除未使用资源。
8. **新隐私页默认不加入首页/导航/归档**：与既有 App 政策页惯例一致，仅作为独立 URL 提供给 App Store；只有用户要求时才加导航或文章入口。
9. **隐私页联系邮箱**：对外用 `yizhaorong@gmail.com`（`template/TermofUse.html` 例外，属于 ZAN GAMES LLC 模板，邮箱为 `zangames8899@gmail.com`）。
10. **根目录运营文件不可随意动**：`app-ads.txt`、`robots.txt`、`googled71e3b9859e99d7a.html` 必须留在根目录且内容/文件名不变，否则影响 AdMob 或 Google 验证。
11. **提交与发布**：
    - 提交前先 `git status` / `git diff --stat`，确认只包含预期文件；
    - 提交到 `master` 并 `git push origin master`；
    - 推送后 curl 线上 URL 校验（例如 `https://yizhaorong.github.io/<AppName>/Privacy.html`），确认 200 且标题/日期正确。

## 3. 页面与根目录入口（18 个文件）

路径相对仓库根目录；URL 均为 `https://yizhaorong.github.io/...`。

| 文件 | 路由 / URL | 作用与注意 |
|---|---|---|
| `index.html` | `/` | 站点首页（Hexo 生成）。包含导航 Home/Archives、侧栏（作者 John Doe、2 posts），并渲染 2 篇文章全文：《常用命令》和《Privacy Policy》。修改文章内容时需同步这里。 |
| `2024/11/18/cmd/index.html` | `/2024/11/18/cmd/` | 博客文章《常用命令》，永久链接页。开发命令/代码片段笔记（含 git、FFmpeg、WindVane 等）。 |
| `2024/11/14/candymatch/index.html` | `/2024/11/14/candymatch/` | 博客文章《Privacy Policy》，CandyMatch（مسح الحلوى）英文隐私政策的旧版文章（9 节，无 SDK 章节）。首页/归档链接到此。文内含失效旧链接 `/2024/10/29/candymatch/`。 |
| `archives/index.html` | `/archives/` | 归档总页，列出 2 篇文章（2024-11-18 常用命令、2024-11-14 Privacy Policy）。 |
| `archives/2024/index.html` | `/archives/2024/` | 2024 年归档页（Hexo 生成，仅含上述 2 篇）。 |
| `archives/2024/11/index.html` | `/archives/2024/11/` | 2024 年 11 月归档页（同上）。 |
| `CandyMatch/Privacy.html` | `/CandyMatch/Privacy.html` | CandyMatch（مسح الحلوى）独立英文隐私政策页。与博客文章版内容不同：独立页含 “Integration of the Following SDK Services”（Firebase、AdMob）章节；未挂导航。meta 仍是 example.com 默认值。注意其 AdMob 链接疑似写错（见第 5 节）。 |
| `DSOne/Privacy.html` | `/DSOne/Privacy.html` | DSInOne（NAS All-in-one 应用）中文隐私政策页。涉及 NAS 地址/账号密码仅本地存储等说明；包含 Firebase、AdMob 隐私链接。未挂导航，meta 为默认值。 |
| `DSOne/TermOfUse.html` | `/DSOne/TermOfUse.html` | DSInOne 中文使用条款页（免费+广告、服务可用性、云端服务边界等）。未挂导航，meta 为默认值。 |
| `gaomercam/Privacy.html` | `/gaomercam/Privacy.html` | gaomercam-قمر 英文隐私政策页。未挂导航，meta 为默认值；文内有失效旧链接 `/2024/10/29/cgaomercam/`。 |
| `template/TermofUse.html` | `/template/TermofUse.html` | 英文通用使用条款模板（主体 ZAN GAMES LLC，地址 BEIJING，联系邮箱 zangames8899@gmail.com）。未挂导航，meta 为默认值。 |
| `PrintStudio/Privacy.html` | `/PrintStudio/Privacy.html` | **PrintStudio 英文隐私政策（当前正式主 URL，App Store Connect 填这个）**。品牌/metadata/canonical 正确；12 个 h2 章节；语言切换互链；最后更新/生效日期 2026-12-25。 |
| `PrintStudio/Privacy-zh.html` | `/PrintStudio/Privacy-zh.html` | PrintStudio 简体中文隐私政策（`lang="zh-CN"`），与英文版逐段镜像，日期 2026年12月25日，语言切换互链。 |
| `articles/vision.html` | `/articles/vision.html` | 技术长文《Vision方案调研》（苹果 Vision Framework 调研），含 15 张配图，正文以 `./images/<文件名>` 相对引用 `articles/images/`。有 TOC；未挂导航/归档；meta 默认值。 |
| `vision方案调研/index.html` | `/vision方案调研/`（URL 会被编码） | 同主题的另一版/草稿页面（内容较简略），未挂导航；正文图片写成绝对路径 `/image-20241126172930223.png`，目前 404（见第 5 节）。 |
| `googled71e3b9859e99d7a.html` | `/googled71e3b9859e99d7a.html` | Google Search Console 站点验证文件，仅一行 `google-site-verification: googled71e3b9859e99d7a.html`。不是 Hexo 页面，不要改。 |
| `app-ads.txt` | `/app-ads.txt` | AdMob app-ads.txt，内容 `google.com, pub-2979082957116467, DIRECT, f08c47fec0942fa0`。必须留在域名根目录。 |
| `robots.txt` | `/robots.txt` | 给 AdMob 爬虫的 robots 规则：`User-agent: Google-adstxt` / `Disallow:`（允许抓取）。不是拦截全站。 |

## 4. 静态资源全量清单（53 个文件）

### 4.1 `articles/images/` — Vision 长文配图（16 个）

除标注外，均被 `articles/vision.html` 通过 `./images/...` 引用。

| 文件 | 作用 / 状态 |
|---|---|
| `articles/images/WWDC19-222-cat.png` | Vision 文章开头示例图（WWDC19 猫图） |
| `articles/images/catAndDogDetectors.png` | 猫狗检测器示例 |
| `articles/images/faceDetection.png` | 人脸检测示例 |
| `articles/images/faceLandmarks.png` | 人脸特征点示例 |
| `articles/images/humanDetector.png` | 人体检测示例 |
| `articles/images/objectTrack.png` | 对象跟踪示例 |
| `articles/images/performance.png` | 性能数据图 |
| `articles/images/qrcode.png` | 二维码/条形码检测示例 |
| `articles/images/rectangleDetection.png` | 矩形检测示例 |
| `articles/images/structGraph.png` | Vision 结构图 |
| `articles/images/textDetection.png` | 文本检测示例 |
| `articles/images/vision_flow.png` | Vision 流程图 |
| `articles/images/image-20241217173211850.png` | 文章内截图 1 |
| `articles/images/image-20241217173506368.png` | 文章内截图 2 |
| `articles/images/image-20241217173754964.png` | 文章内截图 3 |
| `articles/images/image-20241217164508139.png` | **未被任何页面引用**（冗余/候选截图） |

### 4.2 `css/` — 样式与旧资源（3 个）

| 文件 | 作用 / 状态 |
|---|---|
| `css/main.css` | 当前 NexT Muse 主题主样式，被除 Google 验证文件外的全部 HTML 页面以 `/css/main.css` 加载。改它会影响全站。 |
| `css/style.css` | 旧主题遗留 CSS，**未被任何页面引用**（仅出现在未使用的 jQuery 文件中）。不要误改当样式入口。 |
| `css/images/banner.jpg` | 旧主题横幅图，**未使用**。 |

### 4.3 `fancybox/` — 可选图片灯箱（2 个）

| 文件 | 作用 / 状态 |
|---|---|
| `fancybox/jquery.fancybox.min.css` | Fancybox 样式，NexT 可选功能资源，当前页面未加载。 |
| `fancybox/jquery.fancybox.min.js` | Fancybox 脚本，当前未加载。 |

### 4.4 `images/` — 站点图标与占位图（14 个）

| 文件 | 作用 / 状态 |
|---|---|
| `images/apple-touch-icon-next.png` | iOS 桌面图标，所有页面 `<link rel="apple-touch-icon">` 引用。 |
| `images/favicon-16x16-next.png` | 16×16 favicon，所有页面引用。 |
| `images/favicon-32x32-next.png` | 32×32 favicon，所有页面引用。 |
| `images/logo.svg` | Safari mask-icon 站点 logo，所有页面 `<link rel="mask-icon">` 引用。 |
| `images/avatar.gif` | 默认作者头像，仅作为首页和两篇文章页的 `<meta itemprop="image">` 占位引用。 |
| `images/algolia_logo.svg` | 仅被未启用的 `js/algolia-search.js` 引用，当前无页面使用。 |
| `images/cc-by.svg` | Creative Commons BY 许可图标，未使用（主题版权许可功能未启用）。 |
| `images/cc-by-nc.svg` | CC BY-NC 图标，未使用。 |
| `images/cc-by-nc-nd.svg` | CC BY-NC-ND 图标，未使用。 |
| `images/cc-by-nc-sa.svg` | CC BY-NC-SA 图标，未使用。 |
| `images/cc-by-nd.svg` | CC BY-ND 图标，未使用。 |
| `images/cc-by-sa.svg` | CC BY-SA 图标，未使用。 |
| `images/cc-zero.svg` | CC0 图标，未使用。 |
| `images/image-20241126172930223.png` | Vision 页面大图（约 638KB，内容与 `vision方案调研/` 下同名文件一致）。目前 `vision方案调研/index.html` 错引用成 `/image-...png` 导致 404；文件本身在这里。 |

### 4.5 `js/` — 主题脚本与遗留脚本（10 个）

所有正文页面（Home/文章/各独立页）都加载：`motion.js`、`next-boot.js`、`schemes/muse.js`、`utils.js`（另有 `lib/` 下 3 个脚本，共 7 个 `<script src>`）。页面中**没有** jQuery 脚本标签。

| 文件 | 作用 / 状态 |
|---|---|
| `js/utils.js` | NexT 工具函数（滚动进度、侧栏 TOC、标签页、表格包装等），所有页面加载。 |
| `js/motion.js` | NexT 动画/过渡控制（Velocity 序列等），所有页面加载。 |
| `js/next-boot.js` | NexT 启动引导（事件、刷新、motion 初始化），所有页面加载。 |
| `js/schemes/muse.js` | 当前使用的 Muse 方案脚本（侧栏展开/收起、TOC 指示等），所有页面加载。 |
| `js/schemes/pisces.js` | 备用 Pisces 方案脚本，当前方案为 Muse，未加载。 |
| `js/bookmark.js` | 可选阅读进度/书签功能，未启用、未加载。 |
| `js/algolia-search.js` | Algolia 搜索功能脚本，未启用、未加载。 |
| `js/local-search.js` | 本地搜索功能脚本，未启用、未加载。 |
| `js/script.js` | 旧主题搜索/分享/图片灯箱交互脚本（依赖 jQuery），未加载。 |
| `js/jquery-3.6.4.min.js` | 遗留 jQuery 3.6.4 库，未加载。 |

### 4.6 `lib/` — 主题依赖库（7 个）

| 文件 | 作用 / 状态 |
|---|---|
| `lib/anime.min.js` | Anime.js 动画库，所有页面加载（与 `motion.js`/`muse.js` 配合）。 |
| `lib/velocity/velocity.min.js` | Velocity 动画库，所有页面加载。 |
| `lib/velocity/velocity.ui.min.js` | Velocity UI 过渡效果，所有页面加载。 |
| `lib/font-awesome/css/all.min.css` | Font Awesome 图标样式，所有页面加载；通过 `../webfonts/` 引用字体。 |
| `lib/font-awesome/webfonts/fa-brands-400.woff2` | Font Awesome 品牌图标字体（仓库仅提供 woff2；CSS 中其他格式不存在，浏览器会使用 woff2）。 |
| `lib/font-awesome/webfonts/fa-regular-400.woff2` | Font Awesome regular 图标字体。 |
| `lib/font-awesome/webfonts/fa-solid-900.woff2` | Font Awesome solid 图标字体。 |

### 4.7 `vision方案调研/` 图片（1 个）

| 文件 | 作用 / 状态 |
|---|---|
| `vision方案调研/image-20241126172930223.png` | `vision方案调研/index.html` 配图的同目录副本，与 `images/image-20241126172930223.png` SHA-256 完全相同；因页面写错路径，目前两个文件都未被正确引用。 |

### 4.8 本文件

| 文件 | 作用 |
|---|---|
| `AGENTS.md` | 本维护指南。DSH 会在打开此仓库作为工作目录时自动读取（项目根目录以 `.git` 识别）。不属于站点页面。 |

## 5. 已知遗留问题（截至 2026-12-26，均未在本轮修复）

1. **404 图片**：`vision方案调研/index.html` 写的是 `<img src="/image-20241126172930223.png">`，线上 404。修复可改为 `src="/images/image-20241126172930223.png"` 或相对路径 `image-20241126172930223.png`；同时可考虑删掉重复副本。
2. **失效旧链接（线上 404）**：
   - `index.html`、`2024/11/14/candymatch/index.html`：`https://yizhaorong.github.io/2024/10/29/candymatch/`
     （当前文章实际地址为 `/2024/11/14/candymatch/`，独立页为 `/CandyMatch/Privacy.html`）
   - `gaomercam/Privacy.html`：`https://yizhaorong.github.io/2024/10/29/cgaomercam/`（正确目标需确认）
3. **疑似写错的隐私链接**：`CandyMatch/Privacy.html` 中 “AdMob Privacy Policy” 指向 `https://idealab.alibaba-inc.com/ideaTalk`（阿里内部/无关页面）；应确认后改为 Google 官方 AdMob 隐私说明链接。
4. **旧页面默认元信息**：除 `PrintStudio/` 两页外，其他页面仍是 `http://example.com/...` 的 canonical/`og:url`、`John Doe` 作者、`Hexo` 站点名，中文页 `DSOne` 仍是 `lang="en"`。可以后续统一修，但改动会影响全站 SEO/展示，需用户确认。
5. **内容重复/版本分叉**：
   - CandyMatch 政策有博客文章版（`2024/11/14/candymatch/index.html`，无 SDK 章节）与独立页版（`CandyMatch/Privacy.html`，含 SDK 章节），内容不一致；改之前先确认用户要改哪一份、是否需要同步。
   - Vision 调研有长文版（`articles/vision.html`，图文完整）与草稿版（`vision方案调研/index.html`，无图有效引用、较简略），内容不一致。
6. **未使用资源**：`css/style.css`、`css/images/banner.jpg`、`fancybox/`、`js/script.js`、`js/jquery-3.6.4.min.js`、`js/algolia-search.js`、`js/local-search.js`、`js/bookmark.js`、`js/schemes/pisces.js`、`images/algolia_logo.svg`、7 个 CC 图标、`articles/images/image-20241217164508139.png` 等。删除不影响当前页面，但未经用户同意不要清理。
7. **缺少**：`404.html`、`sitemap.xml`、`CNAME`、`.nojekyll`。当前不阻断访问，按需再加。
8. **没有 `README.md` 或源工程**；修改 HTML 时注意保持与模板一致的标签闭合和编码（UTF-8）。

## 6. 常见维护任务

### 新增一个 App 的隐私政策

1. 从 `PrintStudio/Privacy.html`、`PrintStudio/Privacy-zh.html` 复制壳；新建目录 `<AppName>/`。
2. 全局替换并核对：`title`、`meta description`、`og:title`、`og:url`、`og:description`、`og:locale`、`article:*`、`link rel=canonical`、`page-configurations` 的 `lang`、侧栏 TOC 文案与链接、`CONFIG` 里的品牌信息。
3. 写明 `Last Updated` / `Effective Date`、语言切换链接（`/PrintStudio/...` 模板中换成新路径）、联系邮箱 `yizhaorong@gmail.com`。
4. 更新第 3 节页面清单。
5. 本地校验后 commit + push，等待部署并 curl 验证。

### 修改 PrintStudio 隐私政策

1. 对照独立 App 仓库：`App/PrivacyInfo.xcprivacy`、`App/Info.plist`、`App/ProjectStore.swift`、`App/ExportService.swift`、`App/SettingsView.swift`、`App/OnboardingView.swift`。
2. 同时修改 `PrintStudio/Privacy.html` 和 `PrintStudio/Privacy-zh.html`，更新两页日期。
3. 保持核心事实：完全本地运行；无账号/网络/广告/分析/追踪/第三方 SDK；不收集个人数据（App Store 可申报 Data Not Collected）；图片经系统选择器导入并重新编码去掉 Exif/XMP/IPTC 等元数据；数据只存本机沙盒；Clear Exports / Reset All Data 可删本地数据；分享和 AirPrint 由用户主动发起；联系邮箱 `yizhaorong@gmail.com`。
4. 若 App 新增了网络、云同步、第三方 SDK 或权限，必须同步改写两页政策及 App Store 隐私申报，不要继续沿用“不收集/无 SDK”表述。

### 修改博客文章 / 首页 / 归档

- 文章正文在 `2024/<MM>/<DD>/<slug>/index.html`，但首页 `index.html` 也包含两篇文章的全文；改文章要同步首页。
- 归档页列出 2 篇文章及日期；若改标题/日期/新增文章，需要同步 `archives/index.html`、`archives/2024/index.html`、`archives/2024/11/index.html` 以及各页面侧栏的 `2 posts` 计数、文章链接。
- 这类同步是手工模拟 Hexo 输出，容易遗漏；若只是修隐私页/独立页，不要动博客文章体系。

### 修复 Vision 页面图片

- 最直接：把 `vision方案调研/index.html` 的 `src="/image-20241126172930223.png"` 改为 `src="/images/image-20241126172930223.png"`（或 `src="image-20241126172930223.png"`）。
- 确认用户是否保留两份重复图片；不要擅自删除。

## 7. 验证清单

在仓库根目录执行：

```bash
# 本地预览
python3 -m http.server 8000
# 另开终端检查
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/PrintStudio/Privacy.html

# 结构与锚点校验（示例）
python3 - <<'PY'
import re
from pathlib import Path
for f in ['PrintStudio/Privacy.html', 'PrintStudio/Privacy-zh.html']:
    s = Path(f).read_text()
    ids = set(re.findall(r'id="([^"]+)"', s))
    toc = re.findall(r'class="nav-link" href="#([^"]+)"', s)
    assert all(x in ids for x in toc), (f, [x for x in toc if x not in ids])
    print(f, 'OK', len(toc), 'anchors')
PY

# 提交与推送
git status --short
git diff --stat
git add <files>
git commit -m "..."
git push origin master

# 推送后等待 Pages 部署，验证线上 URL
for u in \
  https://yizhaorong.github.io/PrintStudio/Privacy.html \
  https://yizhaorong.github.io/PrintStudio/Privacy-zh.html; do
  curl -s -o /dev/null -w "$u -> %{http_code}\n" "$u"
done
```

检查项：
- HTML 标签闭合、无编码乱码；标题/正文/日期正确；
- 新页面 `canonical`、`og:url` 是真实 `https://yizhaorong.github.io/...`，没有 `example.com`；
- TOC 所有锚点有对应正文 `id`，语言切换链接有效；
- 页面引用的 `/css/main.css`、图标、7 个主题脚本返回 200；
- 线上最终 200，线上正文与本地一致。
