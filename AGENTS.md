# AGENTS.md — yizhaorong.github.io 维护指南

本文件供 DSH 及后续维护者阅读。修改站点前先读完本文件；新增、删除或重命名文件后，请同步更新本文件的清单/计数，并在提交前运行 `python3 scripts/check_site.py`（需要检查线上时加 `--live`）。

## 0. 核心原则（最高优先级）：已经发出去的链接不能换

- **已对外发布的 URL 一经发出即永久固定，不得更换、重命名、移动或删除。** 包括但不限于 App Store Connect / Google Play / 各渠道提交过的隐私政策、使用条款、支持页 URL，以及已公开的博客文章永久链接、产品页、根目录运营文件（`app-ads.txt`、`robots.txt` 等）和已收录的站点链接。
- **更新内容只能原地修改，保持文件路径、URL 与 canonical 不变。** URL 路径大小写敏感；历史目录名/文件名即使与当前 App 品牌不一致也不得更改（例如 App 已改名 Sultan's Match，独立页仍固定为 `/CandyMatch/Privacy.html`）。
- **确需迁移时，必须先保留旧 URL 可访问**（旧地址继续可用或跳转到新地址），并先在 App Store Connect 等所有对外渠道更新，确认后再决定是否下线旧页；迁移前必须获得用户明确确认，不得自行更换链接。
- 新增页面或改动前先检查该链接是否已对外公开；不确定时按“已发布、不可更换”处理。`scripts/check_site.py` 中的 `FROZEN_POLICY_PAGES` 与 `FROZEN_SUPPORT_PAGES` 是这一原则的自动守护；对已发布链接，清单只增不减。**仅当用户明确确认某 App 从未上线、页面从未对外发布时，才可按用户指示移除对应页面与冻结条目**（2026-12-31 已按用户确认移除 DSOne、gaomercam、template 四个未上线页面）。

## 1. 项目定位与部署

- **用途**：GitHub Pages 静态站点，托管个人博客，以及各 App 的隐私政策、使用条款、支持页与产品介绍页（主要给 App Store Connect / 各渠道填 URL）。
- **线上地址**：`https://yizhaorong.github.io/`
- **远程仓库**：`git@github.com:yizhaorong/yizhaorong.github.io.git`，默认分支 `master`。
- **技术形态**：Hexo 7.3.0 + NexT 7.8.0（Muse 方案）的**构建产物**。仓库当前共 **71 个文件**（含本文件、`README.md`、`.gitignore`、`scripts/check_site.py`、`.github/workflows/site-checks.yml`；其中站点文件 66 个：15 个内容 HTML 页 + `404.html` + Google 验证页 + 44 个静态资源 + 5 个根目录配置/运营文件）。
- **没有源工程**：仓库中没有 `_config.yml`、`package.json`、`source/`、`themes/`，本机也没有对应 Hexo 源工程。**不要运行 `hexo g` / `hexo clean` / `npm install`**，也不要期待配置能重新生成页面；维护方式是直接编辑本仓库的静态 HTML，并手工保持首页/归档/侧栏/清单同步。
- **纯静态发布**：根目录有 `.nojekyll`，GitHub Pages 不会再用 Jekyll 处理仓库（`AGENTS.md` 等原样托管，不再生成 `AGENTS.html`）。另有自定义 `404.html` 和手工维护的 `sitemap.xml`。
- **注意**：这些 HTML 是生成产物，若以后找回 Hexo 源工程并重新构建，手工修改可能被覆盖；届时优先在源工程中改。

### 线上访问规则

- GitHub Pages 支持省略 `.html`：`/PrintStudio/Privacy.html` 与 `/PrintStudio/Privacy` 均可访问（实测均 200）。
- App Store Connect 建议填带 `.html` 的完整 URL。
- **不要重命名既有目录、文件名或永久链接**；App Store 页面 URL 可能已提交，路径大小写敏感（如 `CandyMatch`、`PrintStudio`、`Privacy-zh.html`）。3 个 App 政策页已固定写入 `scripts/check_site.py` 的 `FROZEN_POLICY_PAGES` 清单，2 个 App 支持页（PrintStudio 中英文）写入 `FROZEN_SUPPORT_PAGES`，禁止删除/改名/改 canonical；新增且会对外发布的 App 政策页或支持页必须追加到对应清单。仅经用户确认从未上线的 App 页面不属于冻结范围。
- 新增页面/改动推送后，GitHub Pages 需要几十秒重新部署（实测约 40–70 秒）；用 `curl` 确认返回 200/404 后再告知用户已生效。

## 2. 关键维护规则

1. **新 App 开新目录**：在仓库根目录新建 `<AppName>/`，不要改动其他 App 的目录。典型文件：
   - `<AppName>/Privacy.html`（英文主版本）
   - `<AppName>/Privacy-zh.html`（简体中文版，可选）
   - `<AppName>/Support.html` / `<AppName>/Support-zh.html`（App Store Connect 必填支持 URL，可选但推荐）
   - `<AppName>/index.html` / `<AppName>/index-zh.html`（产品介绍页，可选；目录首页 canonical 以 `/` 结尾）
2. **新页面模板**：独立 App 页面（隐私政策、支持页、产品主页）优先以 `PrintStudio/Privacy.html`、`PrintStudio/Support.html`、`PrintStudio/index.html` 的独立静态模板为参考（内联 CSS、无 Hexo 脚本/侧栏/博客页头页脚）；旧 Hexo 页面与通用错误页以 `404.html` 或既有旧页面为参考。它们已具备正确的结构或元信息：
   - 必须写真实的 `https://yizhaorong.github.io/...`，不得使用 `http://example.com`、`John Doe`、`Hexo` 占位站点名；
   - 每个正式 HTML 页面（含 `404.html`）都应有且仅有一个非空 `<title>`、`meta name=description`、`og:title`、`og:description`、`og:type`、`og:url`、`og:site_name`、`og:locale`、`twitter:card`、`link rel=canonical`；
   - `canonical` 与 `og:url` 必须完全一致，使用 `https://yizhaorong.github.io`；
   - `lang` 只使用 `zh-CN`（`og:locale=zh_CN`）或 `en`（`og:locale=en_US`）；`CONFIG.page.lang` 同步；
   - PrintStudio 6 个独立页的模板还要求：`twitter:card=summary_large_image`、完整的 `og:image`/`twitter:image`（绝对 URL、1200×630 JPEG，中英文各一张 `og-image.jpg` / `og-image-zh.jpg`）、`og:locale:alternate`（英文页 `zh_CN`，中文页 `en_US`）、`og:image:alt`、`twitter:title/description/image:alt`；3 条 `rel=alternate hreflang`（`en`、`zh-CN`、`x-default`）并与 `sitemap.xml` 的 `xhtml:link` 一致；图标相对路径 `./favicon-16x16.png`、`./favicon-32x32.png`、`./apple-touch-icon.png`（根目录另有 `/favicon.ico`）；每个页面恰好 1 个 JSON-LD（产品页 `SoftwareApplication`，支持/隐私页 `WebPage`），不得声明未证实的 `offers`、`aggregateRating`、`downloadUrl`、`installUrl` 或 `FAQPage`；
   - `404.html` 额外带 `<meta name="robots" content="noindex">`，canonical 为 `https://yizhaorong.github.io/404.html`，不加入 `sitemap.xml`。
3. **品牌与路由规范**：
   - 博客页面（首页、文章、归档、Vision 两页）品牌为 `Yizhaorong`；
   - 独立 App 政策页使用各自 App 品牌：CandyMatch 独立页使用当前实际 App 名称 `Sultan's Match`（阿语 `تحدّي السلطان`，URL 目录仍为 `CandyMatch`）、`PrintStudio`；博客文章页品牌仍为 `Yizhaorong`；
   - 标题一般为“页面名 | 品牌”；不要出现默认 `| Hexo` / `site-title` 为 `Hexo`；
   - Hexo 生成的路由（首页 `/`、文章 `/2024/.../`、归档 `/archives/.../`）以及独立 App 目录首页（如 `/PrintStudio/`）canonical 以 `/` 结尾；独立静态页面统一用带 `.html` 的路径；中文目录路径在 URL/canonical/sitemap 中使用 percent-encoding（如 `/vision%E6%96%B9%E6%A1%88%E8%B0%83%E7%A0%94/`）。
4. **页面壳结构**：博客文章页与旧 Hexo 生成页保留其完整结构——`<head>` 中的 `/css/main.css`、`/lib/font-awesome/css/all.min.css`、`hexo-configurations` 脚本、noscript 样式；页头（Home / Archives）；侧栏 TOC；页脚；7 个主题脚本（`anime.min.js`、`velocity*.js`、`utils.js`、`motion.js`、`schemes/muse.js`、`next-boot.js`）。**例外**：`PrintStudio/` 下的 6 个页面（`Privacy.html`、`Privacy-zh.html`、`Support.html`、`Support-zh.html`、`index.html`、`index-zh.html`）与 `CandyMatch/Privacy.html` 已改为独立静态模板（内联 CSS、无 Hexo 脚本/侧栏/博客页头页脚、单一 H1；PrintStudio 支持页保留 10 个章节锚点、产品页保留原有锚点并新增 `Screenshots` 真实截图区；CandyMatch 独立页含 15 个章节锚点与 `WebPage` JSON-LD），后续修改保持独立模板，不再套回 Hexo 壳。不要再引入 jQuery/Fancybox/旧 `css/style.css`。
5. **TOC 与锚点**：`post-toc-wrap` 里每个 `href="#..."` 必须能在正文找到对应 `id="..."`；正文标题 id 可用英文 ASCII（PrintStudio 中英文页共用同一套 id，中英文两页结构保持镜像对应；CandyMatch 独立页与博客文章/首页共用同一套政策章节 id，当前为 `In-short` + 14 个编号章节共 15 个 h2 锚点）。`scripts/check_site.py` 会检查页内锚点和所有本地链接。
6. **双语政策与支持页**：英文页与中文页互相提供语言切换链接；两页内容、结构、日期同步更新。PrintStudio 页面日期写作 `December 31, 2026` / `2026年12月31日` 这类明确格式。
7. **隐私政策内容真实性**：内容必须对应 App 实际行为。修改 PrintStudio 前检查独立 App 仓库中的 `App/PrivacyInfo.xcprivacy`、`App/Info.plist`、`App/ProjectStore.swift`、`App/ExportService.swift`、`App/FirebaseIntegration.swift`、`App/SettingsView.swift`、`App/OnboardingView.swift`、`App/AppModel.swift`、`App/AdvancedViews.swift`（`CameraPicker`）是否变化。PrintStudio 自 2026-12-29 起使用 Firebase Analytics 与 Crashlytics，不再适用“没有任何第三方 SDK/不收集数据”的旧表述；自 2026-12-31（政策 v2.0）起两项数据收集**默认关闭**，仅在首次引导或“设置 > 隐私”中明确选择开启后初始化/采集，数据为去标识化且不关联身份，可在设置中随时撤回同意并删除未发送崩溃报告。仍不要把其他 App 的 AdMob 或广告追踪条款复制过来。另需如实披露：`App/AppModel.swift` 所有照片选择器单次上限均为 **50 张**；`CameraPicker` 在无相机设备上回退到系统相册选择器并可能请求照片图库权限（`Info.plist` 有 `NSPhotoLibraryUsageDescription`）；AirPrint 使用本地网络发现/发送打印任务（`NSLocalNetworkUsageDescription` 与 `NSBonjourServices`）；Release 构建不包含 `Try demo`（相关按钮/代码在 `#if DEBUG` 内），站点不得再宣称该功能。
   - **CandyMatch / Sultan's Match**：修改前核对只读 App 仓库（`/Volumes/SSD/workspace/candymatch`）的 `native/engine/android/app/build.gradle`、`AndroidManifest.xml`、`MainActivity.kt`、`GoogleMobileAdsConsentManager`、`assets/script/utils/analytics.ts` 与 Remote Config 默认配置。实际行为：App 名称 `Sultan's Match` / `تحدّي السلطان`；无账号、无注册、无云同步、无服务器，进度/金币/爱心/设置存本机（Android `allowBackup=true` 可能进入设备云备份）；Android 权限只有 `INTERNET`、`ACCESS_NETWORK_STATE`、`ACCESS_WIFI_STATE`、`VIBRATE`，无内购、相机、麦克风、联系人、精确位置、照片/文件权限；Google AdMob 展示 Banner/插屏/激励视频/开屏广告，启动时调用 UMP 请求同意，`canRequestAds()` 为 false 时不初始化 AdMob SDK（核心游戏可玩，部分依赖广告的可选奖励不可用），App 内**没有**已接入 UI 的隐私选项/关闭广告个性化设置入口；Firebase Analytics、Crashlytics、Remote Config 默认启用且 App 内无关闭开关，事件只含等级/步数/分数/金币/爱心/广告展示等技术游戏事件，不含姓名/邮箱/联系方式/照片/精确位置；政策版本 v2.0、日期 `December 31, 2026`、联系邮箱 `yizhaorong@gmail.com`。不得恢复旧模板的 `مسح الحلوى` 品牌、Facebook/Google Plus/LinkedIn 登录、邮箱/电话收集、营销邮件、通用 Cookie 等错误表述；不得声称 App 内有隐私选项表单或 iOS/ATT 条款。
8. **法律文本不要擅自合并/修改**：CandyMatch 的博客文章版（`2024/11/14/candymatch/index.html`）、首页全文与独立页版（`CandyMatch/Privacy.html`）已于 2026-12-31 按用户确认同步为同一份 Sultan's Match 政策（独立页为独立静态模板，博客/首页保留 Hexo 壳）；后续修改仍须三处同步并先确认用户意图。Vision 有长文版与草稿版，未合并，改之前确认用户要改哪一份、是否需要同步，不要自行合并。其他 App 的既有法律条款也不要顺手改写。
9. **新隐私页默认不加入首页/导航/归档**：与既有 App 政策页惯例一致，仅作为独立 URL 提供给 App Store；只有用户要求时才加导航或文章入口。
10. **隐私页联系邮箱**：对外默认用 `yizhaorong@gmail.com`；PrintStudio 页面按用户确认（2026-12-29）统一使用 `yizhaorong@163.com`。
11. **根目录运营文件不可随意动**：
    - `app-ads.txt` 内容必须精确为 `google.com, pub-2979082957116467, DIRECT, f08c47fec0942fa0`（末尾单个换行）；
    - `robots.txt` 保持 `User-agent: Google-adstxt` / `Disallow:`（给 AdMob 用），不要随意加全站拦截；目前故意不写 `Sitemap:` 行；
    - `googled71e3b9859e99d7a.html` 是 Google Search Console 验证文件，文件名和内容不能动；
    - `.nojekyll` 不能删；`404.html` 与 `sitemap.xml` 也不能随意删。
12. **图片规范**：正文图片优先优化为 WebP（社交封面用 JPEG），必须保留动画图语义。所有 `<img>` 都需要非空 `alt`、`width`、`height`、`decoding="async"`；除首图外加 `loading="lazy"`。CSS 中已用 `.post-body img { height: auto; }` 保证等比缩放。`articles/images/objectTrack.webp` 是 55 帧动画（720×421，约 900 KB，`loop=0`，保留原帧时长），不要压成静态图或删帧。PrintStudio 产品页真实截图位于 `PrintStudio/screenshots/`（880×1912 WebP，来自独立 App 仓库 `AppStoreSubmission/screenshots/iphone-6.9/`，仅复制/转码，不改 App 仓库），`alt`/`figcaption` 必须逐张对照截图实际画面与 App 真实 Release 功能，不得写未显示的空间（如 Try demo、份数控件）或错误页数；OG 图为 1200×630 JPEG，中英文各一张，页头声明尺寸必须与实际文件一致。
13. **新增/修改页面后的同步动作**：
    - 若新增内容 HTML 页，把它加入 `sitemap.xml`（不要加入 404 和 Google 验证页）；
    - 若新增 App 政策/条款页，同时把 `<AppName>/Privacy.html` 等加入 `scripts/check_site.py` 的 `FROZEN_POLICY_PAGES`（已发布条目不得移除；仅用户确认从未上线的页面可按指示移除）；
    - 若新增 App Store 对外支持页，同时把 `<AppName>/Support.html` 等加入 `scripts/check_site.py` 的 `FROZEN_SUPPORT_PAGES`（同上）；
    - 更新本文件第 3、4 节清单和文件计数；
    - 运行 `python3 scripts/check_site.py`，通过后再提交；需要检查线上运行 `python3 scripts/check_site.py --live`。
14. **提交与发布**：
    - 提交前先 `git status` / `git diff --stat`，确认只包含预期文件；
    - 提交到 `master` 并 `git push origin master`；
    - 推送后等待约 40–70 秒，用 curl 校验线上 URL（返回 200；不存在的路径返回 404 且返回自定义 404 页面）。
15. **App 政策链接冻结与保护（最高优先级）**：
    - `FROZEN_POLICY_PAGES` 中的 3 个页面是已对外提交的永久 URL：`CandyMatch/Privacy.html`、`PrintStudio/Privacy.html`、`PrintStudio/Privacy-zh.html`；不要改名、移动、删除或修改它们的 canonical；
    - `FROZEN_SUPPORT_PAGES` 中的 2 个页面是 App Store Connect 支持 URL：`PrintStudio/Support.html`、`PrintStudio/Support-zh.html`；同样禁止改名、移动、删除或修改 canonical；
    - 更新隐私政策只修改正文和日期，不改文件名/URL；如果确实需要迁移 URL，先保留旧页面可访问，并在 App Store Connect 等渠道更新后再决定是否下线旧页；
    - push 后 GitHub Actions 会自动跑静态校验；`python3 scripts/check_site.py --live` 会检查 3 个冻结政策页 + 2 个冻结支持页 + `app-ads.txt` / `robots.txt` / `sitemap.xml` 线上可达（共 8 个 URL）；
    - 建议同时在外部 uptime 监控（如 UptimeRobot/Better Stack）添加这 5 个 App URL（3 个政策 + 2 个支持，HTTP 200 + 标题/关键词检查）。GitHub Actions 的定时任务在仓库长期无活动时可能被暂停，外部监控更可靠。

## 3. 页面与根目录入口（26 个文件）

路径相对仓库根目录；URL 均为 `https://yizhaorong.github.io/...`。其中 16 个 HTML 为站点页面（15 个内容页 + 404），另有 1 个 Google 验证 HTML、5 个根目录配置/运营文件（`app-ads.txt`、`robots.txt`、`sitemap.xml`、`.nojekyll`、`favicon.ico`）、`.gitignore`、`AGENTS.md`、`README.md` 与 `scripts/check_site.py`，共 26 个文件。

| 文件 | 路由 / URL | 作用与注意 |
|---|---|---|
| `index.html` | `/` | 站点首页（Hexo 生成）。品牌 `Yizhaorong`；包含导航 Home/Archives、侧栏、2 篇文章全文：《常用命令》和《Privacy Policy》（Sultan's Match 政策 v2.0，与博客文章页和 `CandyMatch/Privacy.html` 同步）。修改文章内容时需同步这里。 |
| `2024/11/18/cmd/index.html` | `/2024/11/18/cmd/` | 博客文章《常用命令》，永久链接页。开发命令/代码片段笔记（含 git、FFmpeg、WindVane 等）。 |
| `2024/11/14/candymatch/index.html` | `/2024/11/14/candymatch/` | 博客文章《Privacy Policy》（页面标题/品牌为 `Yizhaorong`），正文为 Sultan's Match 英文隐私政策 v2.0（2026-12-31，15 个 h2 锚点，侧栏 TOC 同步），与首页全文及 `CandyMatch/Privacy.html` 同步；保留 Hexo 壳与 `2 posts` 侧栏。首页/归档链接到此。 |
| `archives/index.html` | `/archives/` | 归档总页，列出 2 篇文章（2024-11-18 常用命令、2024-11-14 Privacy Policy）。 |
| `archives/2024/index.html` | `/archives/2024/` | 2024 年归档页（Hexo 生成，仅含上述 2 篇）。 |
| `archives/2024/11/index.html` | `/archives/2024/11/` | 2024 年 11 月归档页（同上）。 |
| `CandyMatch/Privacy.html` | `/CandyMatch/Privacy.html` | **冻结的 Sultan's Match（原目录名 CandyMatch）英文隐私政策独立页**。v2.0，最后更新/生效日期 2026-12-31，独立静态模板（内联 CSS、无 Hexo 壳/侧栏/博客导航、单一 H1、15 个章节锚点、`WebPage` JSON-LD、`skip-link`、唯一 `<main id="main">`、`aria-current="page"`、深色模式与黑白打印样式）；页头为应用品牌（不链接站点首页）+ 当前页/联系锚点导航，无站点 `Home` 按钮；含 15 项双栏页内目录、返回顶部与联系邮箱页脚；如实披露无账号/无服务器/本地存档、Google AdMob + UMP 同意流程、Firebase Analytics/Crashlytics/Remote Config、Android 权限与不收集的数据、联系邮箱 `yizhaorong@gmail.com`；与博客文章版/首页全文同步。canonical 固定 `https://yizhaorong.github.io/CandyMatch/Privacy.html`，不得改动。 |
| `PrintStudio/index.html` | `/PrintStudio/` | PrintStudio 英文产品主页（可作为 App Store Connect 的 Marketing URL，可选）。独立静态模板（内联 CSS、无 Hexo 壳/博客导航），单一 H1；含应用图标、真实截图展示区（`Screenshots` 锚点，4 张 `./screenshots/*.webp`）、功能卡片、隐私设计、支持（无需账号/无打印机指引，不宣称 Release 不存在的 Try demo）与上架信息；保留锚点 `What-You-Can-Do`、`Privacy-by-Design`、`Support`、`Availability`；canonical/`og:url` 使用目录尾斜杠 URL；含完整 OG/Twitter（`summary_large_image`）、hreflang 与 `SoftwareApplication` JSON-LD。 |
| `PrintStudio/index-zh.html` | `/PrintStudio/index-zh.html` | PrintStudio 简体中文产品主页（`lang="zh-CN"`），独立静态模板，与英文版逐节镜像，保留相同锚点与 `Screenshots` 截图区，语言切换互链；中文 UI 名称与 App 本地化一致（如“新建打印项目”“多联排版”“保存 PDF”）；canonical 使用带 `.html` 的 URL；含完整 OG/Twitter、hreflang 与 `SoftwareApplication` JSON-LD。 |
| `PrintStudio/Privacy.html` | `/PrintStudio/Privacy.html` | **PrintStudio 英文隐私政策（当前正式主 URL，App Store Connect 填这个）**。政策版本 2.0，独立静态法律页模板（内联 CSS、无 Hexo 壳），保留旧章节锚点并新增控制者/本网站/版本历史等锚点；Firebase Analytics 与 Crashlytics 默认关闭、明确 opt-in、去标识化不关联身份、14 个月/90 天保留、删除请求、控制者 Yizhaorong、法律依据、国际传输与 GitHub Pages 日志说明；如实披露无相机回退系统相册选择器及可能请求照片图库/本地网络权限；语言切换互链；最后更新/生效日期 2026-12-31；联系邮箱 `yizhaorong@163.com`；OG/Twitter/hreflang 与 `WebPage` JSON-LD 完整。 |
| `PrintStudio/Privacy-zh.html` | `/PrintStudio/Privacy-zh.html` | PrintStudio 简体中文隐私政策（`lang="zh-CN"`），与英文版独立静态模板逐节镜像、锚点对应；版本 2.0，日期 2026年12月31日，联系邮箱 `yizhaorong@163.com`，已同步默认关闭/opt-in/去标识化、保留与删除、隐私权利、网站日志、相机回退与本地网络权限及语言切换互链；含完整 OG/Twitter/hreflang 与 `WebPage` JSON-LD。 |
| `PrintStudio/Support.html` | `/PrintStudio/Support.html` | **PrintStudio 英文支持页（App Store Connect 的 Support URL 填这个）**。独立静态模板（内联 CSS、无 Hexo 壳/博客导航），单一 H1；保留 10 个 h2 章节与锚点（`Contact-Support`、`Getting-Started`、`Exact-Size-Printing`、`Importing-Photos-Files-and-Camera`、`Camera-and-Photo-Permissions`、`Exports-Sharing-and-Printing`、`Managing-Your-Data`、`Privacy`、`Troubleshooting`、`App-Information`）、顶部联系支持说明与 TOC；含无需账号/离线可用/无打印机指引、单次最多 50 张照片、相机回退与本地网络权限说明、数据删除说明、应用信息（1.0.0、Yizhaorong、无账号/订阅/IAP、支持邮箱 `yizhaorong@163.com`）；隐私文案为“Firebase 默认关闭、可 opt-in”；不宣称 Release 不存在的 Try demo。已加入 `FROZEN_SUPPORT_PAGES`。 |
| `PrintStudio/Support-zh.html` | `/PrintStudio/Support-zh.html` | PrintStudio 简体中文支持页（App Store Connect 中文 Support URL），独立静态模板，与英文版镜像、章节 id 与锚点一一对应；内容同步“默认关闭、可 opt-in”、单次最多 50 张、相机回退与本地网络权限、中文 UI 名称（“新建打印项目”“清除导出文件”等）、数据删除与应用信息。已加入 `FROZEN_SUPPORT_PAGES`。 |
| `articles/vision.html` | `/articles/vision.html` | 技术长文《Vision方案调研》（苹果 Vision Framework 调研），含 15 张配图，正文以 `./images/<文件名>` 相对引用 `articles/images/`；图片已转 WebP 并补全 `alt/width/height/loading/decoding`；社交封面为单独的 `vision-og.jpg`。有 TOC；未挂导航/归档。 |
| `vision方案调研/index.html` | `/vision方案调研/`（URL 会被编码） | 同主题的另一版/草稿页面（内容较简略），未挂导航；正文图片已修复为 `/images/image-20241126172930223.webp`。 |
| `404.html` | 任意不存在路径（GitHub Pages 返回 404 状态） | 自定义 404 页（主题一致、简体中文 + 英文提示、返回首页/归档按钮）；`noindex`，canonical 为 `/404.html`，不加入 sitemap；不要挂到导航。 |
| `googled71e3b9859e99d7a.html` | `/googled71e3b9859e99d7a.html` | Google Search Console 站点验证文件，仅一行 `google-site-verification: googled71e3b9859e99d7a.html`。不是 Hexo 页面，不要改。 |
| `app-ads.txt` | `/app-ads.txt` | AdMob app-ads.txt，内容 `google.com, pub-2979082957116467, DIRECT, f08c47fec0942fa0`（单个末尾换行）。必须留在域名根目录。 |
| `robots.txt` | `/robots.txt` | 给 AdMob 爬虫的 robots 规则：`User-agent: Google-adstxt` / `Disallow:`（允许抓取）。不是拦截全站；结尾换行。 |
| `sitemap.xml` | `/sitemap.xml` | 手工维护的站点地图，当前包含全部 15 个内容页 canonical URL（含 `/PrintStudio/` 目录首页）；PrintStudio 6 个 URL 带 `xhtml:link` hreflang（`en`、`zh-CN`、`x-default`），与页面 head 一致；不含 `404.html`、Google 验证页、AGENTS/脚本等。新增内容页时必须同步。 |
| `favicon.ico` | `/favicon.ico` | 根目录默认站点图标（ICO，16×16 + 32×32 两帧，由 `images/favicon-32x32-next.png` 生成），供浏览器默认请求及非 PrintStudio 页面兜底。 |
| `.nojekyll` | —（GitHub Pages 内部标记文件，不作为页面） | 空文件，禁用 Jekyll 处理，确保纯静态原样发布。 |
| `.gitignore` | — | 忽略 `.DS_Store`、`Thumbs.db`，避免 macOS 杂项进入仓库。 |
| `AGENTS.md` | `/AGENTS.md`（DSH 自动读取） | 本维护指南，不属于站点页面；`.nojekyll` 后不再生成 `AGENTS.html`。 |
| `README.md` | `/README.md` | 工程信息总览：线上地址、PrintStudio 对外链接、目录概览、本地校验与当前工程状态；不属于站点页面，改动仓库结构时同步更新本文件与 `AGENTS.md` 计数。 |
| `scripts/check_site.py` | `/scripts/check_site.py`（仅作维护脚本） | 仅用 Python 标准库的站点校验脚本，含 `FROZEN_POLICY_PAGES`（3 个政策页）与 `FROZEN_SUPPORT_PAGES`（2 个支持页）冻结清单、PrintStudio 6 页与 CandyMatch 政策（独立页/博客文章/首页同步与旧错误表述守护）、`sitemap.xml` 全量校验与 `--live` 线上检查；用法与检查项见第 4.7 节、第 7 节。 |

## 4. 静态资源全量清单（44 个站点资源 + 1 个维护脚本 + 1 个 CI 工作流）

### 4.1 `articles/images/` — Vision 长文配图（16 个：15 WebP + 1 JPEG 封面）

除 `vision-og.jpg` 外，均被 `articles/vision.html` 通过 `./images/...` 引用。原 15 张正文图由约 19.3 MB 优化为约 1.72 MB（另有 45 KB 社交封面）；均已在 HTML 中写明 `width`/`height`（下表尺寸即当前属性值）。

| 文件 | 尺寸 / 体积 | 作用 / 状态 |
|---|---|---|
| `articles/images/WWDC19-222-cat.webp` | 1600×276，46.6K | 开头 WWDC 图片相似度示例图（首图，未加 lazy） |
| `articles/images/catAndDogDetectors.webp` | 1600×905，103.0K | 猫狗检测器示例 |
| `articles/images/faceDetection.webp` | 1224×676，37.5K | 人脸检测示例 |
| `articles/images/faceLandmarks.webp` | 1600×893，67.3K | 人脸特征点示例 |
| `articles/images/humanDetector.webp` | 1600×902，56.9K | 人体检测示例 |
| `articles/images/objectTrack.webp` | 720×421，约 900K | **动画图**：55 帧，`loop=0`，保留原帧时长；不要转静态或改坏帧时长 |
| `articles/images/performance.webp` | 1600×956，48.3K | 性能数据图（无损 WebP） |
| `articles/images/qrcode.webp` | 1302×722，21.7K | 二维码/条形码检测示例 |
| `articles/images/rectangleDetection.webp` | 1272×696，84.4K | 矩形检测示例 |
| `articles/images/structGraph.webp` | 1600×735，89.4K | Vision 结构图（无损 WebP） |
| `articles/images/textDetection.webp` | 1350×732，31.5K | 文本检测示例 |
| `articles/images/vision_flow.webp` | 1600×2402，75.8K | Vision 流程图（无损 WebP） |
| `articles/images/image-20241217173211850.webp` | 1600×960，61.4K | 文章内效果截图（人脸） |
| `articles/images/image-20241217173506368.webp` | 1600×866，63.4K | 文章内效果截图（人体） |
| `articles/images/image-20241217173754964.webp` | 1600×986，71.2K | 文章内效果截图（图片重点） |
| `articles/images/vision-og.jpg` | 1200×207，45.3K | 文章唯一社交分享封面（`og:image` / `twitter:image`） |

### 4.2 `css/` — 样式（1 个）

| 文件 | 作用 / 状态 |
|---|---|
| `css/main.css` | 当前 NexT Muse 主题主样式，被除 Google 验证文件外的全部 HTML 页面以 `/css/main.css` 加载。改它会影响全站。已在全局图片规则后追加 `.post-body img { height: auto; }`，避免带 `width/height` 属性的图片被拉伸。 |

### 4.3 `images/` — 站点图标与配图（6 个）

| 文件 | 作用 / 状态 |
|---|---|
| `images/apple-touch-icon-next.png` | iOS 桌面图标，所有页面 `<link rel="apple-touch-icon">` 引用。 |
| `images/favicon-16x16-next.png` | 16×16 favicon，所有页面引用。 |
| `images/favicon-32x32-next.png` | 32×32 favicon，所有页面引用。 |
| `images/logo.svg` | Safari mask-icon 站点 logo，所有页面 `<link rel="mask-icon">` 引用。 |
| `images/avatar.gif` | 默认作者头像，仅作为首页和两篇文章页的 `<meta itemprop="image">` 占位引用。 |
| `images/image-20241126172930223.webp` | Vision 草稿页配图（1474×972，46.8K，原 638KB PNG 已压缩）；同时作为该页 `og:image` / `twitter:image`，不要删。 |

### 4.4 `js/` — 主题脚本（4 个）

所有正文页面（Home/文章/各独立页）都加载：`motion.js`、`next-boot.js`、`schemes/muse.js`、`utils.js`（另有 `lib/` 下 3 个脚本，页面共 7 个 `<script src>`）。页面中**没有** jQuery 脚本标签。

| 文件 | 作用 / 状态 |
|---|---|
| `js/utils.js` | NexT 工具函数（滚动进度、侧栏 TOC、标签页、表格包装等），所有页面加载。 |
| `js/motion.js` | NexT 动画/过渡控制（Velocity 序列等），所有页面加载。 |
| `js/next-boot.js` | NexT 启动引导（事件、刷新、motion 初始化），所有页面加载。 |
| `js/schemes/muse.js` | 当前使用的 Muse 方案脚本（侧栏展开/收起、TOC 指示等），所有页面加载。 |

### 4.5 `lib/` — 主题依赖库（7 个）

| 文件 | 作用 / 状态 |
|---|---|
| `lib/anime.min.js` | Anime.js 动画库，所有页面加载（与 `motion.js`/`muse.js` 配合）。 |
| `lib/velocity/velocity.min.js` | Velocity 动画库，所有页面加载。 |
| `lib/velocity/velocity.ui.min.js` | Velocity UI 过渡效果，所有页面加载。 |
| `lib/font-awesome/css/all.min.css` | Font Awesome 图标样式，所有页面加载；通过 `../webfonts/` 引用字体。 |
| `lib/font-awesome/webfonts/fa-brands-400.woff2` | Font Awesome 品牌图标字体（仓库仅提供 woff2；CSS 中其他格式不存在，浏览器会使用 woff2）。 |
| `lib/font-awesome/webfonts/fa-regular-400.woff2` | Font Awesome regular 图标字体。 |
| `lib/font-awesome/webfonts/fa-solid-900.woff2` | Font Awesome solid 图标字体。 |

### 4.6 其他目录

- `vision方案调研/` 现在只有 `index.html`（重复图片副本已删除）。
- `PrintStudio/` 除 6 个 HTML 外，另有 9 个站点资源：
  - `printstudio-icon.png`（256×256，约 43 KB，由 AppIcon 1024px 缩放而来），被中英文产品主页以 `/PrintStudio/printstudio-icon.png` 引用，`<img>` 已带 `alt`、`width/height`、`decoding="async"`；
  - `favicon-16x16.png`（602 B）、`favicon-32x32.png`（1411 B）、`apple-touch-icon.png`（180×180，约 16 KB），被 6 个 PrintStudio 页面以相对路径 `./...` 引用；
  - `og-image.jpg`（1200×630，约 94 KB，英文社交封面）与 `og-image-zh.jpg`（1200×630，约 91 KB，中文社交封面），被对应页面 `og:image`/`twitter:image` 使用；
  - `screenshots/printstudio-home.webp`（880×1912，约 61 KB）、`printstudio-workspace.webp`（880×1912，约 118 KB）、`printstudio-templates.webp`（880×1912，约 47 KB）、`printstudio-export.webp`（880×1912，约 67 KB），如实展示 Release 版界面（无 Try demo），被中英文产品主页 `Screenshots` 区引用；源文件仅取自只读 App 仓库 `AppStoreSubmission/screenshots/iphone-6.9/`。
- 根目录另有 `favicon.ico`（16×16 + 32×32 两帧，约 1.5 KB），供浏览器默认请求兜底；它计入第 3 节根目录入口。
- 已删除的遗留/未使用资源：`css/style.css`、`css/images/banner.jpg`、`fancybox/` 两文件、旧 JS（`js/script.js`、`js/jquery-3.6.4.min.js`、`js/algolia-search.js`、`js/local-search.js`、`js/bookmark.js`、`js/schemes/pisces.js`）、`images/algolia_logo.svg`、7 个 `images/cc-*.svg`、旧 PNG 图片（含未引用的 `articles/images/image-20241217164508139.png`、重复的 `vision方案调研/image-20241126172930223.png` 等）。不要在页面里重新引用它们。

### 4.7 `scripts/` — 维护脚本（1 个）

| 文件 | 作用 |
|---|---|
| `scripts/check_site.py` | 站点校验脚本，仅依赖 Python 标准库。在仓库根目录运行 `python3 scripts/check_site.py`（静态）或 `python3 scripts/check_site.py --live`（再检查线上核心 URL）。静态检查：所有 HTML 页面的本地链接/资源/图片是否存在、页内 `#锚点` 是否有对应 `id`、重复 `id`、HTML 标签/嵌套结构、`<img>` 是否有非空 `alt` 与合法 `width`/`height`/`decoding="async"`/`loading`（含实际图片尺寸与声明一致校验）、`title`/`description`/`og:*`/`twitter:*`/`canonical`/`lang` 是否完整一致、是否残留 `example.com`/`John Doe`/Hexo 占位、根目录运营文件内容与换行（含 `favicon.ico` ICO 头校验）、`sitemap.xml` 是否完整覆盖内容页且 PrintStudio 6 个 URL 的 `xhtml:link` hreflang 精确匹配、3 个冻结政策页与 2 个冻结支持页是否存在且 canonical 正确、PrintStudio 6 个独立页是否仍为独立静态模板（无 `hexo-configurations`/`/archives/`/`Powered by`/`/css/main.css`/`post-toc-wrap` 等旧壳痕迹，且单一 `<h1>`、含 `mailto:yizhaorong@163.com` 与中英文页面互链），并校验 PrintStudio 的 OG/Twitter 元数据、绝对图片 URL 存在与尺寸（OG 1200×630）、图标与 hreflang、每页恰好 1 个 JSON-LD（`SoftwareApplication` / `WebPage` 字段、日期、版本、禁止项）、`skip-link`、唯一 `<main id="main">`、`aria-current="page"`；CandyMatch 守护检查独立页无旧 Hexo 壳/单一 H1/`skip-link`/`main`/`aria-current`/邮箱/博客互链，并要求独立页、博客文章、首页三处均含 `Sultan's Match`、`Version 2.0`、`December 31, 2026`、AdMob/Firebase/UMP 事实、15 个章节 id 与互链，禁止旧 `مسح الحلوى`/`1st November 2024`/Facebook/Google Plus/LinkedIn 等错误表述；以及超大图片提示（>1MB）。`--live` 额外检查 3 个冻结政策页 + 2 个冻结支持页 + `app-ads.txt` / `robots.txt` / `sitemap.xml` 线上返回 200 且内容符合预期（共 8 个 URL，失败重试 3 次；sitemap 响应需包含全部冻结 App URL；CandyMatch 冻结页还需包含 `Sultan's Match` 与 `Version 2.0`）。通过退出码 0；有问题列明位置并退出 1。 |

### 4.8 `.github/` — CI 工作流（1 个）

| 文件 | 作用 |
|---|---|
| `.github/workflows/site-checks.yml` | GitHub Actions 自动守护：每次 `push` / `pull_request` 运行 `python3 scripts/check_site.py`；每日 `00:17 UTC`（北京时间 08:17）及手动 `workflow_dispatch` 额外运行 `python3 scripts/check_site.py --live`，检查 3 个冻结政策页 + 2 个冻结支持页和根目录运营 URL（共 8 个 URL）。失败会在 GitHub Actions 标记，并按仓库所有者的 GitHub 通知设置提醒。**注意**：公开仓库若连续 60 天无活动，GitHub 可能自动暂停定时工作流；关键链接仍建议配置外部 uptime 监控。 |

## 5. 已知遗留事项与本次已完成优化（截至 2026-12-31）

### 本次已完成的优化

1. **旧页面元信息统一（13 个页面）**：首页、3 个归档页、2 篇博客文章、CandyMatch / DSOne（2 页）/ gaomercam / template 政策页（其中 DSOne 两页、gaomercam、template 后于 2026-12-31 按用户确认移除，见第 13 条）、`articles/vision.html`、`vision方案调研/index.html`：
   - `http://example.com` → `https://yizhaorong.github.io`；`CONFIG.hostname` → `yizhaorong.github.io`；
   - 品牌替换掉 `John Doe` / `Hexo` 占位（博客页 `Yizhaorong`，独立页按 App 品牌）；
   - 修正 `lang` / `CONFIG.page.lang` / `og:locale`（英文 `en`/`en_US`，中文 `zh-CN`/`zh_CN`）；
   - 填写真实 canonical / `og:url`（独立页带 `.html`，文章/归档带尾斜杠）；补充 `meta description` / `og:description`；版权年份更新为 2026。
2. **链接与文案修复**：
   - 首页与 CandyMatch 博客文章里的失效链接 `/2024/10/29/candymatch/` → `/2024/11/14/candymatch/`；
   - `gaomercam/Privacy.html` 旧失效链接 `/2024/10/29/cgaomercam/` → `/gaomercam/Privacy.html`（该页已移除）；
   - `CandyMatch/Privacy.html`：AdMob 隐私链接改为 Google 官方说明；自链接补 `.html`；第 3/5 节正文编号与标题同步；
   - 3 个 CandyMatch 页面（以及当时仍存在的 gaomercam 页）的 `1th` 改为 `1st`；`app-ads.txt`、`robots.txt` 保证末尾换行。
3. **Vision 图片性能优化**：
   - `articles/vision.html` 的 15 张正文 PNG 全部转为 WebP，大图缩到最大宽 1600px（动画图 720×421）；正文图从约 19.3 MB 降至约 1.72 MB；
   - `objectTrack` 实际为 GIF 动画，已转为动画 WebP（55 帧、loop=0、保留帧时长）；
   - 所有正文图补全描述性 `alt`、`width`/`height`、`decoding="async"`，首图外增加 `loading="lazy"`；CSS 加 `.post-body img { height: auto; }`；
   - 15 个重复 `og:image` / `twitter:image` 合并为一个 `vision-og.jpg` 封面，`twitter:card` 改为 `summary_large_image`；
   - `vision方案调研/index.html` 坏图修复为 `/images/image-20241126172930223.webp`（原 PNG 638KB → WebP 46.8KB），并删除重复副本。
4. **资源清理**：删除 35 个不再引用的旧资源/重复图片/未引用图片（详见 4.6），不影响现有页面功能。
5. **站点维护增强**：
   - 新增 `404.html`（主题一致、双语提示、noindex、返回首页/归档）；
   - 新增 `sitemap.xml`（当时 19 个内容页 URL；移除未上线页面后当前为 15 个）；
   - 新增 `.nojekyll`、`.gitignore`；
   - 新增 `scripts/check_site.py`，提交前一键校验；本文件同步更新清单/规则/验证流程。
6. **App 政策链接冻结与自动守护（2026-12-27）**：
   - `scripts/check_site.py` 新增 `FROZEN_POLICY_PAGES` 固定白名单（当时 7 页；移除未上线页面后当前 3 页）：缺页、改名或 canonical 被改会直接失败；
   - 新增 `--live` 模式：检查冻结政策页 + 2 个冻结支持页 + `app-ads.txt` / `robots.txt` / `sitemap.xml` 线上可达（当时共 12 个 URL，当前 8 个，失败重试 3 次）；
   - 新增 `.github/workflows/site-checks.yml`：push/PR 自动静态校验，每日定时 + 手动触发线上检查。
7. **PrintStudio 上架前页面与隐私政策更新（2026-12-27）**：
   - 更新 `PrintStudio/Privacy.html` 与 `PrintStudio/Privacy-zh.html`：修正与项目实际行为不符的“不访问相机”和“单次导入最多 10 张”表述；补充仅在用户主动选择“相机”时请求相机权限、相机拍摄照片仅本地重新编码存储且不写入相册、页面背景图/多页/页面装饰/输出设置等本地数据、HEIC/TIFF 导出格式；中文页同步界面按钮中文名；两页日期与 `article:modified_time` 更新为 2026-12-27；
   - 新增 `PrintStudio/Support.html`、`PrintStudio/Support-zh.html`：App Store Connect 可填的支持 URL，含联系支持、快速开始、精确尺寸打印与校准、导入/相机权限、导出分享打印、本地数据管理、隐私、故障排查、应用信息；
   - 新增 `PrintStudio/index.html`、`PrintStudio/index-zh.html` 与 `PrintStudio/printstudio-icon.png`：中英文产品主页（Marketing URL 可选）；
   - `sitemap.xml` 更新为当时 19 个内容页；`scripts/check_site.py` 新增 `FROZEN_SUPPORT_PAGES`（PrintStudio 中英文支持页），`--live` 当时扩为 12 个 URL（当前 8 个）；CI 步骤改名以覆盖支持页检查；本文件清单/计数/规则同步更新。
8. **PrintStudio 接入 Firebase 后的站点隐私文案同步（2026-12-29）**：
   - 更新 `PrintStudio/Privacy.html` 与 `PrintStudio/Privacy-zh.html`：新增“Analytics and Crash Reports / 分析与崩溃报告”章节，说明 Firebase Analytics 匿名事件、Crashlytics 崩溃数据（后于 2026-12-31 政策 v2.0 改为默认关闭、需明确 opt-in）、Settings > Privacy 关闭、不发送照片/项目名/文件名/打印机名或 IP/精确位置/账号等、Google 政策与保留期限、无 IDFA/广告追踪；修正“不收集使用/诊断数据”“隐私清单不收集任何数据类型/可申报 Data Not Collected”“无第三方 SDK/无网络上传”等旧表述；TOC 同步为 13 个章节，日期保持 2026-12-29；
   - 同步更新 `PrintStudio/Support.html`、`PrintStudio/Support-zh.html`、`PrintStudio/index.html`、`PrintStudio/index-zh.html` 中与 Firebase 冲突的隐私表述及页面 meta description；
   - 更新 `AGENTS.md` 隐私内容真实性规则与 PrintStudio 页面清单；`sitemap.xml`、页面数量、文件/目录名和 canonical 均未变。
9. **PrintStudio 支持页与产品主页统一为独立静态模板（2026-12-31）**：
   - 将 `PrintStudio/Support.html`、`PrintStudio/Support-zh.html`、`PrintStudio/index.html`、`PrintStudio/index-zh.html` 从旧 Hexo 壳改为与隐私政策一致的独立静态模板（内联 CSS、无 Hexo 脚本/侧栏/博客导航、无重复 H1），`FROZEN_SUPPORT_PAGES`、产品页 canonical 与 sitemap 均保持不变；
   - 中英文支持页保留 10 个 h2 章节与英文 ASCII 锚点，新增顶部联系支持说明、双栏 TOC、无需账号 / 离线可用 / 无打印机指引（当时写入的 Try demo 指引已于第 10 条移除）、可选分析关闭与未发送崩溃报告删除说明，以及版本 1.0.0、开发者 Yizhaorong、无账号/订阅/IAP、支持邮箱 `yizhaorong@163.com` 等应用信息；中英文产品页保留应用图标（`alt`/`width`/`height`/`decoding="async"`）与原有锚点，去掉 “Free” 与博客/Hexo 痕迹，说明 App 信息与隐私默认关闭（Try demo 于第 10 条移除）；
   - `PrintStudio/Privacy.html` / `Privacy-zh.html` 顶部导航补充首页链接，使 6 个 PrintStudio 页面导航一致（隐私正文与版本日期不变）；
   - `scripts/check_site.py` 新增 PrintStudio 6 个独立页守护：禁止旧 Hexo 壳痕迹、要求单一 `<h1>`、联系邮箱与中英文互链；更新 `AGENTS.md` 规则、清单与校验说明。
10. **PrintStudio 6 页内容真实性与质量补齐（2026-12-31）**：
    - 对照只读 App 仓库核实 Release 行为后，删除 6 页所有 `Try demo` / “试用示例”宣称（相关代码在 `#if DEBUG` 内，Release 首页无该按钮，实际按钮为 New Print / Import photos / Import files），改为真实工作流指引；
    - 支持页与隐私页补全权限事实：主页与工作区照片选择器单次均最多 50 张；无相机设备点击 Camera 会回退系统照片图库选择器并可能请求相册权限；AirPrint 首次使用 iOS 可能请求本地网络权限（`NSLocalNetworkUsageDescription` / `NSBonjourServices`），仅用于打印；中文 UI 名称与 App 本地化一致（“新建打印项目”“多联排版”“保存 PDF”“清除导出文件”“主页”等）；
    - 6 个 PrintStudio 页面 `<head>` 统一补齐：`og:locale:alternate`、OG/Twitter 完整字段与 `summary_large_image`、绝对 URL 的 1200×630 中英文 OG 封面（`og-image.jpg` / `og-image-zh.jpg`）、相对图标（`favicon-16x16.png` / `favicon-32x32.png` / `apple-touch-icon.png`）、3 条 hreflang（与 `sitemap.xml` 的 `xhtml:link` 精确对应）、每页 1 个 JSON-LD（产品页 `SoftwareApplication`，支持/隐私页 `WebPage`，不写未证实的 offers/评分/downloadUrl）；根目录新增 `favicon.ico`；
    - 中英文产品主页新增 `Screenshots` 真实截图区（4 张 880×1912 WebP：home/workspace/templates/export，取自只读 App 仓库 `AppStoreSubmission/screenshots/iphone-6.9/`，仅复制/转码），逐张核对并修正 `alt`/`figcaption`（删除不存在的 Try demo、份数控件与错误页数等）；
    - 6 页补齐 `skip-link`、唯一 `<main id="main">`、`aria-current="page"`；`scripts/check_site.py` 扩展嵌套标签/重复 id/图片声明与真实尺寸/OG/图标/hreflang/JSON-LD/favicon ICO/sitemap hreflang/结构校验；`sitemap.xml` 6 个 PrintStudio URL 的 `<lastmod>` 更新为 `2026-12-31` 并加入 hreflang alternates；全站静态校验与 Playwright + axe-core WCAG 2.2 AA（6 页 × 桌面/移动 × 明/暗）通过；
    - 本轮新增 10 个文件（`favicon.ico` + PrintStudio 9 个资源）；随后新增工程信息文件 `README.md`，当时仓库共 75 个文件（移除未上线页面后当前 71 个）；未修改独立 PrintStudio App 仓库。
11. **PrintStudio 6 页内容、可访问性与打印样式审计修复（2026-12-31）**：
    - 内容与 App 事实对齐：隐私政策把本地数据删除路径改为完整 UI 层级（英文 `Settings > Storage > Reset All Data` / `Settings > Storage > Clear Exports`，中文“设置 > 存储 > 重置所有数据 / 清除导出文件”，正文按钮名用“清除导出文件”）；本地处理数据项补充无相机时使用的系统照片图库选择器；英文“available worldwide”改为“intended to be available worldwide”、中文“计划面向全球用户提供”；支持页权限段与故障排查补充本地网络被拒后的 `Settings > Privacy & Security > Local Network > PrintStudio` 恢复路径及“No AirPrint printer appears”排查条目，相机回退条目补充 iOS 可能请求照片图库权限；
    - 可访问性：6 页 `html` 使用 `scroll-padding-top: 84px`（`<=560px` 为 `104px`）并移除 `h1`/`.policy h2` 的固定 `scroll-margin-top: 84px`，移动端页头改为品牌+导航纵向堆叠，`<=360px` 缩小导航字号与间距，确保 320/375/390/414/1280 宽度下 sticky header 均不遮挡锚点与 `#main`；`<main id="main">` 加 `tabindex="-1"` 且 `main:focus { outline: none; }`，skip-link 激活后焦点落在 `MAIN`；隐私政策中英文页唯一 `<table>` 加 `aria-labelledby="Policy-History"`；隐私政策中英文页补深色模式 `.brand-mark { color: #0e1116; }`；
    - 打印样式：6 页 `@media print` 强制浅色变量与黑白配色（品牌、导航、按钮、标签、页脚、summary/callout/表格、代码/卡片边框均适配黑白打印）、隐藏 skip-link、为 `http` 外链追加 URL、避免标题孤行与表格/图/提示块跨页拆分；
    - 元信息打磨：缩短英文首页 title（并同步 `og:title`/`twitter:title`）及中英文首页、英文支持页、中英文隐私页的 `meta description`；`og:description`/`twitter:description` 与产品页 JSON-LD description 同步首页新描述。
12. **CandyMatch / Sultan's Match 隐私政策重写与三处同步（2026-12-31）**：
    - 按只读 App 仓库实际行为重写 `CandyMatch/Privacy.html` 为独立静态模板（内联 CSS、无 Hexo 壳、单一 H1、15 个章节锚点、`WebPage` JSON-LD、`skip-link`、唯一 `<main id="main">`、`aria-current="page"`、深色模式与打印样式），对外品牌改为实际 App 名称 `Sultan's Match` / `تحدّي السلطان`，政策版本 2.0、日期 2026-12-31、邮箱 `yizhaorong@gmail.com`，canonical 与 URL 保持 `/CandyMatch/Privacy.html` 不变；删除旧模板的错误内容（`مسح الحلوى` 旧误名、Facebook/Google Plus/LinkedIn 登录、邮箱/电话收集、营销邮件、通用 Cookie、“注册个人资料”等），如实披露无账号/本地存档、AdMob + UMP 启动同意流程、Firebase Analytics/Crashlytics/Remote Config 默认启用与无 App 内关闭开关、Android 权限与不收集的数据、GitHub Pages 日志；
    - 同步重写博客文章 `2024/11/14/candymatch/index.html` 与首页 `index.html` 中该文章全文为同一份政策（保留 Hexo 壳与博客品牌 `Yizhaorong`），更新文章的 meta/og description（≤160 字符）与 modified 时间，重建文章侧栏 15 项 TOC；
    - `sitemap.xml` 更新首页、博客文章、独立页的 `<lastmod>` 为 `2026-12-31`；`scripts/check_site.py` 新增 CandyMatch 守护（独立页模板/可访问性/邮箱/互链、三处同步的事实与 15 个章节 id、禁止旧错误表述，`--live` 校验线上新品牌/版本）；`AGENTS.md` 规则与清单同步更新；当时文件总数为 75（移除未上线页面后当前 71）。
13. **移除未上线 App 页面（2026-12-31）**：
    - 按用户确认“这几个 App 都没有上线，可以直接下掉了”，删除 `DSOne/Privacy.html`、`DSOne/TermOfUse.html`、`gaomercam/Privacy.html`、`template/TermofUse.html` 及空目录 `DSOne/`、`gaomercam/`、`template/`；
    - 从 `scripts/check_site.py` 的 `FROZEN_POLICY_PAGES` 移除上述 4 条（剩 3 个冻结政策页：`CandyMatch/Privacy.html`、`PrintStudio/Privacy.html`、`PrintStudio/Privacy-zh.html`），从 `sitemap.xml` 移除对应 4 个 URL（剩 15 个 URL）；`--live` 当前为 3 政策 + 2 支持 + 3 根目录运营文件共 8 个 URL；
    - 因这些 App 从未上线、链接从未对外发布，不违反核心原则“已经发出去的链接不能换”；同步更新 `AGENTS.md`、`README.md` 计数与清单：文件 75→71，内容 HTML 19→15，站点 HTML 20→16，本地引用 707→549，sitemap 19→15。
14. **CandyMatch 独立隐私页导航与目录优化（2026-12-31）**：
    - 按用户反馈移除站点 `Home` 按钮：页头品牌改为非链接的应用名称，导航只保留当前页 `Privacy Policy` 与 `#Contact-Us` 联系锚点；页脚移除 `Home`，改为版权与应用联系邮箱；去掉品牌指向个人博客首页的链接；
    - 新增 `Contents` 页内目录（15 项，桌面双栏、移动单栏）与底部 `Back to top`，`This Website` 前保持版本历史/博客镜像互链；正文法律条款、15 个章节锚点、版本/日期/联系邮箱及与博客文章/首页的三处同步均未改变；
    - 打印样式隐藏目录与返回顶部链接；全站静态校验通过（16 个 HTML 页面、563 个本地引用、26 张图片、sitemap 15 个 URL、3 个冻结政策页、2 个冻结支持页）。

### 仍存在的遗留事项 / 边界

1. **内容版本分叉**：
   - 仅 Vision 调研仍有长文版（`articles/vision.html`，图文完整）与草稿版（`vision方案调研/index.html`，较简略）的内容分叉；不要自行合并。CandyMatch 三处（独立页、博客文章、首页全文）已于 2026-12-31 同步，后续三处一起改。
2. **没有 Hexo 源工程**：首页/文章/归档/侧栏计数是手工同步的生成产物，改动时容易遗漏（例如文章数 `2 posts`、首页全文、归档列表）；只修隐私页/独立页时不要动博客文章体系。
3. **没有自定义域名**：当前没有 `CNAME`，站点固定在 `https://yizhaorong.github.io/`；若以后绑定自定义域名，必须同时更新全部页面的 canonical/`og:url`、`sitemap.xml`，以及 `scripts/check_site.py` 顶部的 `BASE_HOST` / `BASE_URL`。
4. **联网校验范围有限**：默认静态校验不联网；`--live` 只检查本站冻结政策页、冻结支持页与根目录运营 URL，第三方 URL 是否有效仍需人工/curl 验证。
5. **`robots.txt` 刻意极简**：当前只有 `User-agent: Google-adstxt` / `Disallow:`，未添加通用 `User-agent: *` 或 `Sitemap:` 行，避免影响 AdMob 抓取；如要改需谨慎并确认不破坏 app-ads.txt 验证。
6. 旧可选功能（搜索 Algolia/local-search、Fancybox、Pisces、jQuery、阅读进度等）资源已删除且页面本来也未启用；未来如需启用需重新引入资源并更新 HTML。
7. **外部监控未自动配置**：GitHub Actions 定时任务可能因仓库长期无活动而被暂停；如需持续 5 分钟级告警，请在 UptimeRobot/Better Stack 等外部服务中添加 5 个冻结 App URL（3 个政策页 + 2 个支持页）的监控。
8. **PrintStudio App 侧上架前提示（不在本仓库）**：`App/AdvancedViews.swift` 中的 `CameraPicker` 在设备无可用相机时回退到系统相册选择器（`.photoLibrary`）。2026-12-29 核对 PrintStudio R24 已补齐 `App/Info.plist` 的 `NSPhotoLibraryUsageDescription`（3 个 key × 13 语言本地化）以及 `NSCameraUsageDescription`、`NSLocalNetworkUsageDescription`、`NSBonjourServices`；站点已据此在 2026-12-31 补全相册回退与本地网络权限披露。后续若调整相机/相册/AirPrint 路径仍需同步核对。
9. **PrintStudio App 仓库文档与提审包待同步（不在本仓库）**：Release 构建不包含 `Try demo`（`PrintStudioApp.swift` 相关代码在 `#if DEBUG` 内）；`AppStoreSubmission/` 下部分审核备注、metadata 与隐私合规文档/离线镜像仍可能残留 Try demo 表述或未同步“无相机回退系统相册/相册权限”“AirPrint 本地网络权限”“所有照片选择器单次最多 50 张”等事实。本次只维护站点仓库、未改动只读 App 仓库或 App Store Connect 提审包，提审前需在 App 仓库统一确认。

## 6. 常见维护任务

### 新增一个 App 的隐私政策

1. 从 `PrintStudio/Privacy.html`、`PrintStudio/Privacy-zh.html` 复制壳；新建目录 `<AppName>/`（不要复用现有 App 目录）。
2. 全局替换并核对：`title`、`meta description`、`og:title`、`og:url`、`og:description`、`og:site_name`、`og:locale`、`article:*`、`link rel=canonical`、`page-configurations` 的 `lang`、`CONFIG` 里的品牌信息、站点头部/侧栏作者/版权作者；去掉任何旧品牌/`Alt` 残留。
3. 核对 TOC 链接与正文 `id` 一一对应；语言切换互链；日期格式与联系邮箱 `yizhaorong@gmail.com`。
4. 把新页面的 canonical URL 加入 `sitemap.xml`，并把文件路径加入 `scripts/check_site.py` 的 `FROZEN_POLICY_PAGES`（已发布条目不得移除；仅用户确认从未上线的页面可按指示移除）；更新本文件第 3、4 节清单与总数。
5. 运行 `python3 scripts/check_site.py` 通过后 commit + push，等待部署并运行 `python3 scripts/check_site.py --live` 或 curl 验证 200。

### 修改/新增 PrintStudio 支持页与产品页

- App Store Connect 可填写的 URL：
  - Privacy Policy URL：`https://yizhaorong.github.io/PrintStudio/Privacy.html`（中文版 `Privacy-zh.html`）
  - Support URL：`https://yizhaorong.github.io/PrintStudio/Support.html`（中文版 `Support-zh.html`）
  - Marketing URL（可选）：`https://yizhaorong.github.io/PrintStudio/`（中文版 `/PrintStudio/index-zh.html`）
- `Support.html` / `Support-zh.html` 已加入 `FROZEN_SUPPORT_PAGES`，禁止改名、移动、删除或修改 canonical；正文按 10 个 h2 章节镜像维护，id 保持英文 ASCII 且中英文一致。
- 6 个 PrintStudio 页面（隐私、支持、产品主页的中英文版）均使用独立静态模板：内联 CSS、无 Hexo 脚本/侧栏/博客 Home/Archives 导航，单一 `<h1>`，共用一致的页头（品牌 + 首页/支持/隐私/语言切换）与页脚；不要套回 Hexo 壳。
- 支持页顶部保留联系支持邮箱说明与页内 TOC，保留 10 个 h2 章节（`Contact-Support` 等）及无需账号/离线/无打印机/单次最多 50 张/相机回退与本地网络权限（含被拒后的“设置 > 隐私与安全性 > 本地网络 > PrintStudio”恢复路径、Troubleshooting 的 AirPrint 排查条目）/数据删除/应用信息内容；**不得宣称 Release 不存在的 Try demo**（仅在 `#if DEBUG`）。产品页保留锚点 `What-You-Can-Do`、`Privacy-by-Design`、`Support`、`Availability` 与 `Screenshots`，不写 “Free” 宣传，不声称已上架；截图 `alt`/`figcaption` 必须逐张对照实际画面。
- 产品主页 `index.html` 的 canonical 为 `https://yizhaorong.github.io/PrintStudio/`（目录尾斜杠），保持与 `og:url`、sitemap 一致；中文版 `index-zh.html` 使用带 `.html` 的 canonical。更新 `printstudio-icon.png`（建议 256×256）或 `screenshots/*.webp`（880×1912）、OG 封面（1200×630 `og-image.jpg` / `og-image-zh.jpg`）、favicon/`apple-touch-icon.png` 时，同步更新页面 `<img>` 的 `alt`/`width`/`height`/`decoding="async"` 与 meta 中声明的尺寸/URL；`check_site.py` 会校验尺寸与存在性。
- 6 个 PrintStudio 页面的 `<head>` 元数据（OG/Twitter/`summary_large_image`/相对图标/3 条 hreflang/每页 1 个 JSON-LD）与 `sitemap.xml` 的 6 个 `xhtml:link` 必须保持同步；不得写未证实的 `offers`/评分/`downloadUrl`/`installUrl`；页面保留 `skip-link`、唯一 `<main id="main" tabindex="-1">` 与 `aria-current="page"`；中英文 6 页的移动端页头（`<=560px` 纵向堆叠、`<=360px` 压缩导航）与 `scroll-padding-top`（`84px` / 移动端 `104px`）须保持镜像，不改回固定 `scroll-margin-top`；`@media print` 须保留浅色变量与黑白对比规则；隐私政策的版本历史 `<table>` 须保留 `aria-labelledby="Policy-History"`；深色模式保留 `.brand-mark` 深色前景色。
- 新增或改名 PrintStudio 页面后，同步更新 `sitemap.xml`、本文件第 1/3/4 节计数与清单，并运行 `python3 scripts/check_site.py`。

### 修改 PrintStudio 隐私政策

1. 对照独立 App 仓库：`App/PrivacyInfo.xcprivacy`、`App/Info.plist`、`App/ProjectStore.swift`、`App/ExportService.swift`、`App/FirebaseIntegration.swift`、`App/SettingsView.swift`、`App/OnboardingView.swift`、`App/AppModel.swift`、`App/AdvancedViews.swift`（`CameraPicker`）。
2. 同时修改 `PrintStudio/Privacy.html` 和 `PrintStudio/Privacy-zh.html`，更新两页日期。
3. 保持核心事实与 App 一致：无账号、无广告、无跨 App/网站追踪；使用 Google Firebase Analytics 与 Firebase Crashlytics，两项均**默认关闭**，仅在首次引导或 Settings > Privacy 中明确选择开启（opt-in）后初始化/采集，用户可随时在 Settings > Privacy 撤回同意并删除未发送崩溃报告；Analytics 仅记录引导完成、照片导入来源与分组数量、内置模板与分组数量、导出/打印的开始/完成/失败及格式/分组页数/DPI/颜色模式/错误类别，Crashlytics 收集崩溃堆栈、App/系统版本、设备型号与 Firebase 安装标识符；不发送照片/缩略图、项目名、文件名、打印机名或 IP、账号/用户 ID、精确位置、通讯录、剪贴板、自由格式错误描述或文件路径；不申请 ATT、不访问 IDFA，关闭广告个性化/存储/用户数据与自动屏幕报告；Analytics/Crashlytics 数据不与身份关联、不用于追踪，按 Google 政策保留，开发者不另存副本；App Store 隐私申报不应再写“Data Not Collected”，需按 `App/PrivacyInfo.xcprivacy` 中的产品交互、设备 ID、崩溃、性能数据如实申报；图片经系统照片选择器（无可用相机时还会使用系统照片图库选择器）或“文件”选择器显式选择，主页与工作区照片选择器单次均最多 50 张；相机仅在用户点击“相机”并授权时使用（无相机设备回退系统照片图库选择器，可能请求相册权限）；导入与相机拍摄图片都重新编码去掉 Exif/XMP/IPTC/注释等元数据，原始文件不改不删，相机照片不写入相册；页面背景图最多 3 张；导出支持 PDF/PNG/JPEG/HEIC/TIFF；项目/照片/打印机配置/导出文件只存本机沙盒；`Settings > Storage` 的 Clear Exports / Reset All Data 可删本地数据（中文页面写全“设置 > 存储 > 清除导出文件 / 重置所有数据”）；分享和 AirPrint 由用户主动发起，AirPrint 可能请求本地网络权限且仅用于打印，被拒后可在 `Settings > Privacy & Security > Local Network > PrintStudio`（中文“设置 > 隐私与安全性 > 本地网络 > PrintStudio”）恢复；Release 构建不含 Try demo，站点不得宣称；联系邮箱 `yizhaorong@163.com`。
4. 若 App 新增或调整了网络、云同步、第三方 SDK、追踪或权限，必须同步改写两页政策及 App Store 隐私申报；修改后核对中英文正文、TOC 章节数与 id 镜像（当前 13 个 h2），不要继续沿用旧表述。
5. 不要改文件名；运行 `python3 scripts/check_site.py` 并 commit + push。

### 修改 CandyMatch（Sultan's Match）隐私政策

1. 先对照只读 App 仓库 `/Volumes/SSD/workspace/candymatch` 的 Android 构建配置、`MainActivity`、`GoogleMobileAdsConsentManager`、`analytics.ts` 与 Remote Config 默认值，确认广告/同意/Firebase/权限/本地数据行为未变。
2. 三处必须同步为同一份政策：`CandyMatch/Privacy.html`（独立静态模板，canonical 固定不可改；页头不设站点 `Home` 按钮，仅应用品牌 + 当前页/联系锚点，含页内目录与返回顶部）、`2024/11/14/candymatch/index.html`（Hexo 壳博客文章，侧栏 TOC 需与正文 15 个 id 对应）、`index.html`（首页文章全文）；日期/版本/邮箱 `yizhaorong@gmail.com` 与章节 id 保持一致，并更新 `sitemap.xml` 的 `<lastmod>`。
3. 不得恢复旧错误模板内容（`مسح الحلوى`、Facebook/Google Plus/LinkedIn 登录、邮箱/电话收集、营销邮件、通用 Cookie）或声称 App 内有隐私设置表单/关闭开关、iOS/ATT/内购条款；App 实际品牌为 `Sultan's Match` / `تحدّي السلطان`，URL 路径仍为 `CandyMatch`。
4. 运行 `python3 scripts/check_site.py` 通过后 commit + push；推送后运行 `python3 scripts/check_site.py --live` 并 curl 核对独立页与博客文章线上内容已更新。

### 修改博客文章 / 首页 / 归档

- 文章正文在 `2024/<MM>/<DD>/<slug>/index.html`，但首页 `index.html` 也包含两篇文章的全文；改文章要同步首页。CandyMatch 文章另有独立页 `CandyMatch/Privacy.html`，改动时三处同步（见上一节）。
- 归档页列出 2 篇文章及日期；若改标题/日期/新增文章，需要同步 `archives/index.html`、`archives/2024/index.html`、`archives/2024/11/index.html` 以及各页面侧栏的 `2 posts` 计数、文章链接。
- 这类同步是手工模拟 Hexo 输出，容易遗漏；若只是修隐私页/独立页，不要动博客文章体系。改完运行 `python3 scripts/check_site.py`。

### 维护 Vision 页面图片

- 生成优化图可用本机 `/opt/homebrew/bin/cwebp`、Python Pillow 或 ffmpeg；大图最大宽 1600px；文本/图表可无损 WebP，截图可用质量 86–90。
- **动画图**：`articles/images/objectTrack.webp` 是由原 GIF 转出的动画 WebP，必须保留全部 55 帧、`loop=0` 和原帧时长；可用 `/opt/homebrew/bin/webpmux -info articles/images/objectTrack.webp` 验证（应显示 `Number of frames: 55`、`Loop Count : 0` 及每帧 duration）。不要用静态转码覆盖。
- 更新 `articles/vision.html` 中的 `<img>` 时同步改 `src`、`alt`、`width`/`height`；首图不加 `loading="lazy"`，其余加 `loading="lazy"`，全部加 `decoding="async"`。
- 社交封面只保留一个 `articles/images/vision-og.jpg`，不要恢复为 15 个 `og:image`。
- 若替换/删除图片，先 `grep` 确认无引用再删旧文件，更新本文件清单，并运行 `python3 scripts/check_site.py`。
- 草稿页 `vision方案调研/index.html` 配图指向 `/images/image-20241126172930223.webp`，不要改回旧 PNG 路径。

### 维护 404 / sitemap

- `404.html` 必须保留 `noindex`、canonical 指向 `/404.html`，不要加入 sitemap 或导航；GitHub Pages 会自动把它用于不存在的路径并返回 HTTP 404。
- 新增/删除内容页面时，同步更新 `sitemap.xml`；`scripts/check_site.py` 会核对 sitemap 与所有内容页 canonical URL 是否完全一致。
- 根目录运营文件（`app-ads.txt`、`robots.txt`、`googled71e3b9859e99d7a.html`）不要改动内容，除非用户明确要求并确认影响。

## 7. 验证清单

在仓库根目录执行：

```bash
# 1) 一键静态校验（优先，提交前必跑）
python3 scripts/check_site.py
# 当前通过输出示例：
# 通过：检查 16 个 HTML 页面、563 个本地引用、26 张图片，sitemap 共 15 个 URL，6 个 PrintStudio 独立页（含 OG/图标/hreflang/JSON-LD/结构校验），1 个 CandyMatch 独立页（政策与博客文章/首页同步），3 个冻结政策页、2 个冻结支持页。

# 1b) 线上检查冻结政策页与根目录运营文件（需要网络）
python3 scripts/check_site.py --live
# 当前通过输出示例：
# 通过：检查 16 个 HTML 页面、563 个本地引用、26 张图片，sitemap 共 15 个 URL，6 个 PrintStudio 独立页（含 OG/图标/hreflang/JSON-LD/结构校验），1 个 CandyMatch 独立页（政策与博客文章/首页同步），3 个冻结政策页、2 个冻结支持页，线上 8 个核心 URL 可访问。

# 2) 可选本地预览
python3 -m http.server 8000
# 另开终端检查
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/PrintStudio/Privacy.html
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/CandyMatch/Privacy.html
```

检查项：

- HTML 标签闭合、无编码乱码；标题/正文/日期正确；
- 新页面 `canonical`、`og:url` 是真实 `https://yizhaorong.github.io/...`，没有 `example.com` / `John Doe` / `Hexo` 占位；
- TOC 所有锚点有对应正文 `id`；语言切换链接有效；所有本地链接/图片/CSS/JS 存在；
- 页面引用的 `/css/main.css`、图标、7 个主题脚本返回 200；图片有 `alt`、合法 `width`/`height`、`decoding="async"` 与 `loading`（首图外 lazy），声明的尺寸与实际图片一致；
- PrintStudio 6 页 OG/Twitter 元数据（`summary_large_image`、绝对 URL 的 1200×630 中英文封面、`og:locale:alternate`）、相对图标、3 条 hreflang（与 sitemap `xhtml:link` 一致）、每页恰好 1 个合法 JSON-LD（无未证实的 offers/评分/downloadUrl）；`favicon.ico` 为合法 ICO；页面无 `Try demo`/“试用示例”，截图 `alt`/`figcaption` 与真实画面一致；
- `app-ads.txt` 精确内容与末尾换行、`robots.txt` 的 `Google-adstxt` 规则、Google 验证文件存在；
- 3 个冻结政策页与 2 个冻结支持页均存在且 canonical 与冻结清单一致；`--live` 检查的 8 个核心 URL 全部 200；
- PrintStudio 6 个独立页无 Hexo 壳/博客导航痕迹、单一 H1、联系邮箱与中英文互链完整；
- PrintStudio 6 页有 `skip-link`、唯一 `<main id="main">`、`aria-current="page"`，无重复 `id`，嵌套结构合法；
- PrintStudio 6 页在 320/375/390/414/1280 宽度下 sticky header 不遮挡 `#main` 与 h2 锚点；键盘首个 Tab 聚焦 skip-link，Enter 后焦点落在 `MAIN`（可用 Playwright/系统 Chrome 验证）；`@media print`（明/暗系统主题）下文本为黑白高对比、页头 `position: static`、无深色背景泄漏；隐私政策版本历史表有可访问名称；英文 `meta description` 建议 ≤160 字符、中文建议 ≤80 字；
- CandyMatch 独立页无 Hexo 壳/博客导航痕迹、单一 H1、`skip-link`、唯一 `<main id="main">`、`aria-current="page"`、嵌套合法；独立页/博客文章/首页三处均含 `Sultan's Match`、`Version 2.0`、`December 31, 2026`、AdMob/Firebase/UMP 事实、15 个章节 id 与互链，且无 `مسح الحلوى`/`1st November 2024`/Facebook/Google Plus/LinkedIn 等旧错误表述；文章侧栏 TOC 锚点与正文 id 一一对应；
- GitHub Actions 的 `Site checks` 工作流为绿色（https://github.com/yizhaorong/yizhaorong.github.io/actions）；
- 线上最终 200，线上正文与本地一致；不存在的路径返回 404 且为自定义 `404.html`。

提交与推送：

```bash
git status --short
git diff --stat
# 只添加本次明确核对过的文件（不要用 git add -A / git add .，避免误提交工作区里的无关/审计截图）
git add \
  CandyMatch/Privacy.html 2024/11/14/candymatch/index.html index.html \
  sitemap.xml scripts/check_site.py AGENTS.md README.md
git commit -m "docs: rewrite Sultan's Match privacy policy across site"
git push origin master

# 重要合规版本可打基线标签（示例）
git tag -a policy-baseline-YYYYMMDD -m "App policy URL baseline"
git push origin policy-baseline-YYYYMMDD

# 推送后等待约 40–70 秒再验证
for u in \
  https://yizhaorong.github.io/ \
  https://yizhaorong.github.io/CandyMatch/Privacy.html \
  https://yizhaorong.github.io/2024/11/14/candymatch/ \
  https://yizhaorong.github.io/PrintStudio/ \
  https://yizhaorong.github.io/PrintStudio/index-zh.html \
  https://yizhaorong.github.io/PrintStudio/Privacy.html \
  https://yizhaorong.github.io/PrintStudio/Privacy-zh.html \
  https://yizhaorong.github.io/PrintStudio/Support.html \
  https://yizhaorong.github.io/PrintStudio/Support-zh.html \
  https://yizhaorong.github.io/PrintStudio/og-image.jpg \
  https://yizhaorong.github.io/PrintStudio/og-image-zh.jpg \
  https://yizhaorong.github.io/PrintStudio/apple-touch-icon.png \
  https://yizhaorong.github.io/PrintStudio/screenshots/printstudio-home.webp \
  https://yizhaorong.github.io/favicon.ico \
  https://yizhaorong.github.io/articles/vision.html \
  https://yizhaorong.github.io/articles/images/objectTrack.webp \
  https://yizhaorong.github.io/sitemap.xml \
  https://yizhaorong.github.io/app-ads.txt \
  https://yizhaorong.github.io/robots.txt; do
  curl -s -o /dev/null -w "$u -> %{http_code}\n" "$u"
done

# 自定义 404 验证（状态码应为 404，且响应体包含页面不存在/404）
curl -s -o /dev/null -w '404 status -> %{http_code}\n' https://yizhaorong.github.io/this-page-does-not-exist
curl -s https://yizhaorong.github.io/this-page-does-not-exist | grep -o '页面不存在\|404' | head
```
