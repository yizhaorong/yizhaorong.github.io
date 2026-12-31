#!/usr/bin/env python3
"""Static and optional live checks for https://yizhaorong.github.io.

Usage (from the repository root):
    python3 scripts/check_site.py
    python3 scripts/check_site.py --live

Uses only the Python standard library. Exits non-zero when a problem is found.
"""

from __future__ import annotations

import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parent.parent
BASE_HOST = "yizhaorong.github.io"
BASE_URL = "https://yizhaorong.github.io/"
EXPECTED_APP_ADS = "google.com, pub-2979082957116467, DIRECT, f08c47fec0942fa0\n"
VERIFICATION_HTML = "googled71e3b9859e99d7a.html"
LARGE_IMAGE_BYTES = 1_000_000
ALLOWED_LANGS = {"zh-CN": "zh_CN", "en": "en_US"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}

# 永久冻结的 App 政策/条款页。它们是 App Store Connect 或各渠道已经/计划
# 提交的线上 URL：禁止改名、移动、删除，也不要移除本清单中的任何条目。
# 新增 App 政策页后，必须把新页面追加到这里。
FROZEN_POLICY_PAGES: dict[str, str] = {
    "CandyMatch/Privacy.html": BASE_URL + "CandyMatch/Privacy.html",
    "DSOne/Privacy.html": BASE_URL + "DSOne/Privacy.html",
    "DSOne/TermOfUse.html": BASE_URL + "DSOne/TermOfUse.html",
    "gaomercam/Privacy.html": BASE_URL + "gaomercam/Privacy.html",
    "template/TermofUse.html": BASE_URL + "template/TermofUse.html",
    "PrintStudio/Privacy.html": BASE_URL + "PrintStudio/Privacy.html",
    "PrintStudio/Privacy-zh.html": BASE_URL + "PrintStudio/Privacy-zh.html",
}

# App Store Connect 必填的 App 支持 URL 同样需要保护，禁止改名、移动、删除。
# 新增对外支持页后，必须把新页面追加到这里。
FROZEN_SUPPORT_PAGES: dict[str, str] = {
    "PrintStudio/Support.html": BASE_URL + "PrintStudio/Support.html",
    "PrintStudio/Support-zh.html": BASE_URL + "PrintStudio/Support-zh.html",
}

# PrintStudio 面向 App Store 审核/用户的 6 个页面必须保持独立静态模板：
# 内联 CSS、无 Hexo 脚本/侧栏/博客导航、单一 H1、保留联系邮箱与中英文镜像互链。
PRINTSTUDIO_STANDALONE_PAGES = [
    "PrintStudio/index.html",
    "PrintStudio/index-zh.html",
    "PrintStudio/Privacy.html",
    "PrintStudio/Privacy-zh.html",
    "PrintStudio/Support.html",
    "PrintStudio/Support-zh.html",
]
HEXO_SHELL_MARKERS = (
    "hexo-configurations",
    "/archives/",
    "Powered by",
    "/css/main.css",
    "/lib/font-awesome/",
    "js/next-boot.js",
    "post-toc-wrap",
)

LIVE_ROOT_URLS = [
    BASE_URL + "app-ads.txt",
    BASE_URL + "robots.txt",
    BASE_URL + "sitemap.xml",
]


def all_frozen_app_urls() -> list[str]:
    return list(FROZEN_POLICY_PAGES.values()) + list(FROZEN_SUPPORT_PAGES.values())


class PageParser(HTMLParser):
    """Collect metadata, links, anchors, images and ids from one HTML page."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.lang: str | None = None
        self.title_parts: list[str] = []
        self._in_title = False
        self.metas: list[tuple[str, str, int]] = []
        self.links: list[dict[str, str]] = []
        self.anchors: list[tuple[str, int]] = []
        self.assets: list[tuple[str, str, str, int]] = []
        self.images: list[tuple[dict[str, str], int]] = []
        self.ids: set[str] = set()
        self.h1_count = 0

    def _collect(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line = self.getpos()[0]
        attr = {k.lower(): (v if v is not None else "") for k, v in attrs}
        if "id" in attr and attr["id"]:
            self.ids.add(attr["id"])
        if tag == "html" and "lang" in attr:
            self.lang = attr["lang"]
        if tag == "meta":
            key = (attr.get("name") or attr.get("property") or "").lower()
            if key:
                self.metas.append((key, attr.get("content", ""), line))
        elif tag == "link":
            self.links.append(attr)
            if "href" in attr:
                self.assets.append((tag, "href", attr["href"], line))
        elif tag == "a" and "href" in attr:
            self.anchors.append((attr["href"], line))
        elif tag == "script" and "src" in attr:
            self.assets.append((tag, "src", attr["src"], line))
        elif tag == "img":
            self.images.append((attr, line))
            if "src" in attr:
                self.assets.append((tag, "src", attr["src"], line))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self._collect(tag, attrs)
        if tag == "title":
            self._in_title = True
        elif tag == "h1":
            self.h1_count += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def expected_page_path(rel_path: str) -> str:
    """Return the expected site path (without host) for an HTML file."""
    if rel_path == "index.html":
        return "/"
    if rel_path.endswith("/index.html"):
        return "/" + rel_path[: -len("index.html")]
    return "/" + rel_path


def resolve_local_ref(
    page: Path, page_ids: set[str], ref: str, errors: list[str], label: str
) -> None:
    """Check one local reference from an HTML page.

    Absolute URLs on our own host are treated as local references too.
    External URLs, mailto:, data:, javascript: and template strings are skipped.
    """
    raw = ref.strip()
    if not raw or "${" in raw or "{{" in raw:
        return
    if raw.startswith("#"):
        fragment = unquote(raw[1:])
        if fragment and fragment not in page_ids:
            errors.append(f"{rel(page)}: 锚点不存在 {label}={raw!r}")
        return
    if raw.startswith(("//", "mailto:", "tel:", "javascript:", "data:", "blob:")):
        return
    parts = urlsplit(raw)
    if parts.scheme or parts.netloc:
        if parts.scheme not in ("http", "https"):
            return
        if parts.netloc.lower() != BASE_HOST:
            return
        if parts.scheme != "https":
            errors.append(f"{rel(page)}: 站内链接应使用 https {label}={raw!r}")
        path = unquote(parts.path) or "/"
        target = ROOT / path.lstrip("/")
    else:
        path = unquote(parts.path)
        if not path:
            return
        target = (page.parent / path) if not path.startswith("/") else (ROOT / path.lstrip("/"))

    target = target.resolve()
    root_str = str(ROOT)
    if not (str(target) == root_str or str(target).startswith(root_str + os.sep)):
        errors.append(f"{rel(page)}: 本地引用越出仓库 {label}={raw!r}")
        return
    if path.endswith("/") or target.is_dir():
        target = target / "index.html"
    if not target.is_file():
        try:
            shown = target.relative_to(ROOT).as_posix()
        except ValueError:
            shown = str(target)
        errors.append(f"{rel(page)}: 本地引用不存在 {label}={raw!r} -> {shown}")


def check_page(page: Path, errors: list[str], stats: dict[str, int]) -> str | None:
    rel_path = rel(page)
    text = page.read_text(encoding="utf-8")
    parser = PageParser()
    parser.feed(text)

    if rel_path in PRINTSTUDIO_STANDALONE_PAGES and parser.h1_count != 1:
        errors.append(
            f"{rel_path}: PrintStudio 独立页应有且只有一个 <h1>，实际 {parser.h1_count} 个"
        )

    # Placeholders that should never come back.
    if "example.com" in text:
        errors.append(f"{rel_path}: 仍包含 example.com 占位域名")
    if "John Doe" in text:
        errors.append(f"{rel_path}: 仍包含 John Doe 占位作者")
    if re.search(r'site-title"[^>]*>\s*Hexo\s*<', text) or 'itemprop="name" content="Hexo"' in text:
        errors.append(f"{rel_path}: 仍包含 Hexo 占位站点/作者名")

    title = "".join(parser.title_parts).strip()
    if not title:
        errors.append(f"{rel_path}: 缺少非空 <title>")
    elif title in {"Hexo", "Home | Hexo"}:
        errors.append(f"{rel_path}: 标题仍为 Hexo 占位")
    if parser.lang not in ALLOWED_LANGS:
        errors.append(f"{rel_path}: <html lang> 无效：{parser.lang!r}")

    meta: dict[str, list[str]] = {}
    for key, value, _line in parser.metas:
        meta.setdefault(key, []).append(value)

    def one_meta(key: str) -> str | None:
        values = meta.get(key, [])
        if len(values) != 1:
            errors.append(f"{rel_path}: 需要且只能有一个 {key}，实际 {len(values)} 个")
            return values[0] if values else None
        if not values[0].strip():
            errors.append(f"{rel_path}: {key} 为空")
            return None
        return values[0].strip()

    desc = one_meta("description")
    og_title = one_meta("og:title")
    og_desc = one_meta("og:description")
    og_site = one_meta("og:site_name")
    og_url = one_meta("og:url")
    og_type = one_meta("og:type")
    og_locale = one_meta("og:locale")
    twitter_card = one_meta("twitter:card")
    del desc, og_title, og_desc, og_site, og_type, twitter_card

    if parser.lang in ALLOWED_LANGS and og_locale and og_locale != ALLOWED_LANGS[parser.lang]:
        errors.append(
            f"{rel_path}: og:locale={og_locale!r} 与 lang={parser.lang!r} 不一致，"
            f"应为 {ALLOWED_LANGS[parser.lang]!r}"
        )

    canon_links = [
        link.get("href", "").strip()
        for link in parser.links
        if "canonical" in link.get("rel", "").lower().split()
    ]
    canonical = None
    if len(canon_links) != 1:
        errors.append(f"{rel_path}: 需要且只能有一个 canonical 链接，实际 {len(canon_links)} 个")
    else:
        canonical = canon_links[0]
        if not canonical.startswith(BASE_URL):
            errors.append(f"{rel_path}: canonical 不是本站 https 地址：{canonical!r}")
        else:
            parts = urlsplit(canonical)
            if parts.netloc != BASE_HOST or parts.scheme != "https":
                errors.append(f"{rel_path}: canonical 的协议或域名错误：{canonical!r}")
            if parts.query or parts.fragment:
                errors.append(f"{rel_path}: canonical 不应带查询参数或锚点：{canonical!r}")
            expected = expected_page_path(rel_path)
            if unquote(parts.path) != expected:
                errors.append(
                    f"{rel_path}: canonical 路径应为 {expected!r}，实际 {unquote(parts.path)!r}"
                )
            if og_url and og_url != canonical:
                errors.append(f"{rel_path}: og:url 与 canonical 不一致：{og_url!r} != {canonical!r}")
    if not og_url:
        errors.append(f"{rel_path}: 缺少 og:url")

    if rel_path == "404.html":
        robots_values = meta.get("robots", [])
        if not any("noindex" in v.lower() for v in robots_values):
            errors.append(f"{rel_path}: 404 页面应包含 <meta name=\"robots\" content=\"noindex\">")

    # Links, anchors and local assets.
    for href, line in parser.anchors:
        before = len(errors)
        resolve_local_ref(page, parser.ids, href, errors, "href")
        stats["refs"] += 1
        if len(errors) > before:
            errors[-1] += f" (line {line})"
    for attr in parser.links:
        if "href" in attr:
            resolve_local_ref(page, parser.ids, attr["href"], errors, "href")
            stats["refs"] += 1
    for tag, field, value, line in parser.assets:
        if tag == "link":
            # link href was handled above
            continue
        before = len(errors)
        resolve_local_ref(page, parser.ids, value, errors, f"{tag}[{field}]")
        stats["refs"] += 1
        if len(errors) > before:
            errors[-1] += f" (line {line})"

    for attr, line in parser.images:
        stats["images"] += 1
        src = attr.get("src", "").strip()
        if not src:
            errors.append(f"{rel_path}:{line}: <img> 缺少 src")
        alt = attr.get("alt")
        if alt is None or not alt.strip():
            errors.append(f"{rel_path}:{line}: <img> 缺少非空 alt ({src})")
        for dim in ("width", "height"):
            if not re.fullmatch(r"[1-9]\d*", attr.get(dim, "")):
                errors.append(f"{rel_path}:{line}: <img> 缺少有效 {dim} ({src})")

    return canonical


def check_root_files(errors: list[str], warnings: list[str]) -> None:
    app_ads = ROOT / "app-ads.txt"
    if not app_ads.exists():
        errors.append("app-ads.txt: 缺失")
    else:
        content = app_ads.read_text(encoding="utf-8")
        if content != EXPECTED_APP_ADS:
            errors.append(
                "app-ads.txt: 内容与预期不一致，应为 "
                f"{EXPECTED_APP_ADS.strip()!r} 且以单个换行结尾"
            )

    robots = ROOT / "robots.txt"
    if not robots.exists():
        errors.append("robots.txt: 缺失")
    else:
        content = robots.read_text(encoding="utf-8")
        if "User-agent: Google-adstxt" not in content:
            errors.append("robots.txt: 缺少 User-agent: Google-adstxt")
        if "Disallow:" not in content:
            errors.append("robots.txt: 缺少 Disallow:")
        if not content.endswith("\n"):
            errors.append("robots.txt: 末尾缺少换行")

    verification = ROOT / VERIFICATION_HTML
    if not verification.is_file() or not verification.read_text(encoding="utf-8").strip():
        errors.append(f"{VERIFICATION_HTML}: 缺失或为空")

    for required in ["404.html", "sitemap.xml", ".nojekyll", "AGENTS.md"]:
        if not (ROOT / required).exists():
            errors.append(f"{required}: 缺失")
    # Warn about unexpectedly large raster images.
    for path in sorted(ROOT.rglob("*")):
        if ".git" in path.parts or not path.is_file():
            continue
        if path.suffix.lower() in IMAGE_SUFFIXES and path.stat().st_size > LARGE_IMAGE_BYTES:
            warnings.append(
                f"{rel(path)}: 图片体积较大 ({path.stat().st_size / 1024:.0f} KB)"
            )


def check_sitemap(expected_urls: set[str], errors: list[str]) -> int:
    sitemap = ROOT / "sitemap.xml"
    if not sitemap.is_file():
        return 0
    try:
        tree = ET.parse(sitemap)
    except ET.ParseError as exc:
        errors.append(f"sitemap.xml: XML 解析失败：{exc}")
        return 0
    locs: list[str] = []
    for elem in tree.getroot().iter():
        if elem.tag.endswith("loc") and elem.text and elem.text.strip():
            locs.append(elem.text.strip())
    if len(locs) != len(set(locs)):
        errors.append("sitemap.xml: 存在重复的 <loc>")
    normalized: set[str] = set()
    for loc in locs:
        parts = urlsplit(loc)
        if parts.scheme != "https" or parts.netloc != BASE_HOST:
            errors.append(f"sitemap.xml: URL 协议或域名错误：{loc}")
            continue
        if parts.query or parts.fragment:
            errors.append(f"sitemap.xml: URL 不应带查询参数或锚点：{loc}")
            continue
        path = unquote(parts.path)
        target = ROOT / (path.lstrip("/") + ("index.html" if path.endswith("/") else ""))
        if not target.is_file():
            errors.append(f"sitemap.xml: 指向不存在的页面：{loc}")
        elif target.suffix != ".html":
            errors.append(f"sitemap.xml: 指向非 HTML 资源：{loc}")
        normalized.add(f"https://{BASE_HOST}{unquote(parts.path)}")
    # Compare normalized (percent-encoding insensitive) paths.
    expected_norm = {f"https://{BASE_HOST}{unquote(urlsplit(u).path)}" for u in expected_urls}
    for missing in sorted(expected_norm - normalized):
        errors.append(f"sitemap.xml: 缺少内容页面 {missing}")
    for extra in sorted(normalized - expected_norm):
        errors.append(f"sitemap.xml: 包含未收录/不存在的页面 {extra}")
    return len(locs)


def check_frozen_app_pages(
    page_canonicals: dict[str, str | None], errors: list[str]
) -> None:
    """Make sure every frozen App policy/support URL still exists with its canonical URL."""
    groups = [("政策页", FROZEN_POLICY_PAGES), ("支持页", FROZEN_SUPPORT_PAGES)]
    for label, pages in groups:
        for rel_path, expected_url in pages.items():
            if rel_path not in page_canonicals:
                errors.append(
                    f"冻结{label}缺失：{rel_path}（{expected_url}）；"
                    "App Store 链接不可失效，禁止改名/移动/删除"
                )
                continue
            canonical = page_canonicals[rel_path]
            if canonical != expected_url:
                errors.append(
                    f"冻结{label} canonical 被改动：{rel_path} 应为 {expected_url!r}，"
                    f"实际 {canonical!r}"
                )


def check_printstudio_app_pages(errors: list[str]) -> None:
    """Guard PrintStudio App Store pages against regressing to the old Hexo shell."""
    for rel_path in PRINTSTUDIO_STANDALONE_PAGES:
        page = ROOT / rel_path
        if not page.is_file():
            errors.append(f"PrintStudio 独立页缺失：{rel_path}")
            continue
        text = page.read_text(encoding="utf-8")
        for marker in HEXO_SHELL_MARKERS:
            if marker in text:
                errors.append(
                    f"{rel_path}: PrintStudio 独立页仍含旧 Hexo 壳/博客痕迹 {marker!r}"
                )
        if "mailto:yizhaorong@163.com" not in text:
            errors.append(f"{rel_path}: 缺少联系邮箱 mailto:yizhaorong@163.com")
        if rel_path.endswith("-zh.html"):
            expected_links = ("./Privacy-zh.html", "./Support-zh.html")
        else:
            expected_links = ("./Privacy.html", "./Support.html")
        for link in expected_links:
            if link not in text:
                errors.append(f"{rel_path}: 缺少站内互链 {link}")


def check_live(errors: list[str]) -> int:
    """Check the live GitHub Pages endpoints (retries transient failures)."""
    frozen_urls = all_frozen_app_urls()
    urls = frozen_urls + LIVE_ROOT_URLS
    for url in urls:
        last_error = "unknown error"
        ok = False
        for attempt in range(3):
            try:
                request = urllib.request.Request(
                    url, headers={"User-Agent": "yizhaorong-site-check/1.0"}
                )
                with urllib.request.urlopen(request, timeout=20) as response:
                    status = response.status
                    charset = response.headers.get_content_charset() or "utf-8"
                    body = response.read(2_000_000).decode(charset, errors="replace")
                if status != 200:
                    last_error = f"HTTP {status}"
                elif url in frozen_urls:
                    if url not in body:
                        last_error = "响应内容未包含预期 canonical URL"
                    elif "example.com" in body:
                        last_error = "响应内容仍包含 example.com"
                    else:
                        ok = True
                elif url.endswith("app-ads.txt"):
                    if body.strip() == EXPECTED_APP_ADS.strip():
                        ok = True
                    else:
                        last_error = "app-ads.txt 内容不一致"
                elif url.endswith("robots.txt"):
                    if "User-agent: Google-adstxt" in body and "Disallow:" in body:
                        ok = True
                    else:
                        last_error = "robots.txt 内容不符合预期"
                elif url.endswith("sitemap.xml"):
                    if "<urlset" in body and all(
                        frozen_url in body for frozen_url in frozen_urls
                    ):
                        ok = True
                    else:
                        last_error = "sitemap.xml 未包含全部冻结 App URL"
                else:
                    ok = True
            except Exception as exc:  # network errors, timeouts, HTTP errors
                last_error = f"{type(exc).__name__}: {exc}"
            if ok:
                break
            if attempt < 2:
                time.sleep(5)
        if not ok:
            errors.append(f"线上检查失败：{url}（{last_error}）")
    return len(urls)


def main() -> int:
    args = sys.argv[1:]
    unknown_args = [arg for arg in args if arg != "--live"]
    if unknown_args:
        print(
            f"未知参数：{' '.join(unknown_args)}\n"
            "用法：python3 scripts/check_site.py [--live]",
            file=sys.stderr,
        )
        return 2
    run_live = "--live" in args

    errors: list[str] = []
    warnings: list[str] = []
    stats = {"pages": 0, "refs": 0, "images": 0}

    html_files = sorted(
        p
        for p in ROOT.rglob("*.html")
        if ".git" not in p.parts and p.name != VERIFICATION_HTML
    )
    if not html_files:
        errors.append("未找到任何 HTML 页面")
    content_paths: dict[str, Path] = {}
    canonical_urls: set[str] = set()
    page_canonicals: dict[str, str | None] = {}
    for page in html_files:
        canonical = check_page(page, errors, stats)
        stats["pages"] += 1
        rel_path = rel(page)
        content_paths[rel_path] = page
        page_canonicals[rel_path] = canonical
        if rel_path != "404.html" and canonical:
            canonical_urls.add(canonical)

    if "index.html" not in content_paths:
        errors.append("index.html: 缺失")
    if "404.html" not in content_paths:
        errors.append("404.html: 缺失")

    check_root_files(errors, warnings)
    sitemap_count = check_sitemap(canonical_urls, errors)
    check_frozen_app_pages(page_canonicals, errors)
    check_printstudio_app_pages(errors)
    live_checked = check_live(errors) if run_live else 0

    if errors:
        print(f"检查失败：发现 {len(errors)} 个问题", file=sys.stderr)
        for item in errors:
            print(f"  - {item}", file=sys.stderr)
        return 1
    for item in warnings:
        print(f"提示：{item}")
    summary = (
        f"通过：检查 {stats['pages']} 个 HTML 页面、{stats['refs']} 个本地引用、"
        f"{stats['images']} 张图片，sitemap 共 {sitemap_count} 个 URL，"
        f"{len(PRINTSTUDIO_STANDALONE_PAGES)} 个 PrintStudio 独立页，"
        f"{len(FROZEN_POLICY_PAGES)} 个冻结政策页、{len(FROZEN_SUPPORT_PAGES)} 个冻结支持页"
    )
    if run_live:
        summary += f"，线上 {live_checked} 个核心 URL 可访问"
    print(summary + "。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
