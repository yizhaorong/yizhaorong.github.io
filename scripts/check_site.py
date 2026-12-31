#!/usr/bin/env python3
"""Static and optional live checks for https://yizhaorong.github.io.

Usage (from the repository root):
    python3 scripts/check_site.py
    python3 scripts/check_site.py --live

Uses only the Python standard library. Exits non-zero when a problem is found.
"""

from __future__ import annotations

import json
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

# 永久冻结的 App 政策/条款页。核心原则：已经发出去的链接不能换。
# 这些 URL 一经 App Store Connect 或各渠道提交/公开，即永久固定：
# 只能原地更新正文，禁止改名、移动、删除或修改 canonical；确需迁移时必须
# 先保留旧 URL 可访问并更新所有对外渠道，且需用户明确确认。
# 清单只增不减；新增 App 政策页后，必须把新页面追加到这里。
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
PRINTSTUDIO_LANG_PAIRS = [
    ("PrintStudio/index.html", "PrintStudio/index-zh.html"),
    ("PrintStudio/Support.html", "PrintStudio/Support-zh.html"),
    ("PrintStudio/Privacy.html", "PrintStudio/Privacy-zh.html"),
]
# CandyMatch 独立隐私页保持独立静态模板；博客文章与首页中的全文须与
# 独立页同步为同一份 Sultan's Match 政策（2026-12-31 起）。
CANDYMATCH_STANDALONE_PAGES = ["CandyMatch/Privacy.html"]
CANDYMATCH_SYNC_PAGES = [
    "2024/11/14/candymatch/index.html",
    "index.html",
]
CANDYMATCH_SECTION_IDS = (
    "In-short",
    "Data-Controller-and-Contact",
    "Local-Data-and-Storage",
    "Analytics-and-Crash-Reports",
    "Advertising-and-Consent",
    "Sharing-and-Third-Party-Services",
    "Data-We-Do-Not-Collect",
    "Retention-and-Deletion",
    "Your-Privacy-Rights",
    "Childrens-Privacy",
    "International-Transfers",
    "Security",
    "Changes-to-This-Privacy-Policy",
    "This-Website",
    "Contact-Us",
)
CANDYMATCH_REQUIRED_FACTS = (
    "Sultan's Match",
    "Version 2.0",
    "December 31, 2026",
    "Google AdMob",
    "Firebase Analytics",
    "Firebase Crashlytics",
    "Firebase Remote Config",
    "User Messaging Platform",
)
CANDYMATCH_FORBIDDEN_MARKERS = (
    "مسح الحلوى",
    "1st November 2024",
    "Facebook account",
    "Google Plus",
    "LinkedIn",
    "registering Your profile",
    "mobile or desktop application",
    "1. INFORMATION WE MAY COLLECT THROUGH OUR APP",
    "9. CONTACTING US",
)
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
        self.duplicate_ids: set[str] = set()
        self.h1_count = 0
        self.ld_json: list[str] = []
        self._in_ld_json = False
        self._ld_parts: list[str] = []

    def _collect(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        line = self.getpos()[0]
        attr = {k.lower(): (v if v is not None else "") for k, v in attrs}
        if "id" in attr and attr["id"]:
            if attr["id"] in self.ids:
                self.duplicate_ids.add(attr["id"])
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
        elif tag == "script":
            attr = {k.lower(): (v if v is not None else "") for k, v in attrs}
            if attr.get("type", "").strip().lower() == "application/ld+json":
                self._in_ld_json = True
                self._ld_parts = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        elif tag == "script" and self._in_ld_json:
            self.ld_json.append("".join(self._ld_parts))
            self._in_ld_json = False
            self._ld_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if self._in_ld_json:
            self._ld_parts.append(data)


VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}


class NestingParser(HTMLParser):
    """Check start/end tag nesting for the standalone PrintStudio pages."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, int]] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        return

    def handle_endtag(self, tag: str) -> None:
        if tag in VOID_TAGS:
            return
        line = self.getpos()[0]
        if not self.stack:
            self.errors.append(f"多余的结束标签 </{tag}>（line {line}）")
            return
        open_tag, open_line = self.stack[-1]
        if open_tag == tag:
            self.stack.pop()
            return
        self.errors.append(
            f"标签嵌套不匹配：<{open_tag}>（line {open_line}）被 </{tag}> 关闭（line {line}）"
        )
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] == tag:
                del self.stack[index:]
                break

    def finish(self) -> None:
        for tag, line in self.stack:
            self.errors.append(f"未闭合标签 <{tag}>（line {line}）")


def rel(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def expected_page_path(rel_path: str) -> str:
    """Return the expected site path (without host) for an HTML file."""
    if rel_path == "index.html":
        return "/"
    if rel_path.endswith("/index.html"):
        return "/" + rel_path[: -len("index.html")]
    return "/" + rel_path


def image_dimensions(path: Path) -> tuple[int, int] | None:
    """Read intrinsic dimensions for PNG, JPEG and WebP without third-party libraries."""
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24:
        return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    if data[:2] == b"\xff\xd8":
        index = 2
        sof_markers = {
            0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
            0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
        }
        while index + 9 <= len(data):
            if data[index] != 0xFF:
                index += 1
                continue
            while index < len(data) and data[index] == 0xFF:
                index += 1
            if index >= len(data):
                break
            marker = data[index]
            index += 1
            if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
                continue
            if index + 2 > len(data):
                break
            segment_length = int.from_bytes(data[index:index + 2], "big")
            if segment_length < 2:
                break
            if marker in sof_markers and index + 7 <= len(data):
                height = int.from_bytes(data[index + 3:index + 5], "big")
                width = int.from_bytes(data[index + 5:index + 7], "big")
                return width, height
            index += segment_length
        return None
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP" and len(data) >= 30:
        chunk = data[12:16]
        if chunk == b"VP8X":
            width = 1 + int.from_bytes(data[24:27], "little")
            height = 1 + int.from_bytes(data[27:30], "little")
            return width, height
        if chunk == b"VP8 ":
            width = int.from_bytes(data[26:28], "little") & 0x3FFF
            height = int.from_bytes(data[28:30], "little") & 0x3FFF
            return width, height
        if chunk == b"VP8L" and len(data) >= 25:
            bits = int.from_bytes(data[21:25], "little")
            width = (bits & 0x3FFF) + 1
            height = ((bits >> 14) & 0x3FFF) + 1
            return width, height
    return None


def printstudio_alternates(rel_path: str) -> dict[str, str] | None:
    """Expected en / zh-CN / x-default alternates for a PrintStudio page pair."""
    for en_rel, zh_rel in PRINTSTUDIO_LANG_PAIRS:
        if rel_path in (en_rel, zh_rel):
            en_url = BASE_URL.rstrip("/") + expected_page_path(en_rel)
            zh_url = BASE_URL.rstrip("/") + expected_page_path(zh_rel)
            return {"en": en_url, "zh-CN": zh_url, "x-default": en_url}
    return None


def check_json_asset_url(
    rel_path: str, label: str, url: str, errors: list[str]
) -> None:
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.netloc != BASE_HOST
        or not parts.path
    ):
        errors.append(f"{rel_path}: JSON-LD {label} 应为本站 https 绝对 URL：{url!r}")
        return
    target = ROOT / unquote(parts.path).lstrip("/")
    if not target.is_file():
        errors.append(f"{rel_path}: JSON-LD {label} 指向不存在的文件：{url!r}")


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


def check_printstudio_metadata(
    rel_path: str,
    parser: PageParser,
    one_meta,
    twitter_card: str | None,
    errors: list[str],
) -> None:
    """Validate SEO/social/icon/hreflang/JSON-LD metadata on PrintStudio pages."""
    if twitter_card != "summary_large_image":
        errors.append(
            f"{rel_path}: PrintStudio 页面 twitter:card 应为 'summary_large_image'，"
            f"实际 {twitter_card!r}"
        )
    og_image = one_meta("og:image")
    og_image_type = one_meta("og:image:type")
    og_image_width = one_meta("og:image:width")
    og_image_height = one_meta("og:image:height")
    one_meta("og:image:alt")
    one_meta("twitter:title")
    one_meta("twitter:description")
    twitter_image = one_meta("twitter:image")
    one_meta("twitter:image:alt")
    locale_alt = one_meta("og:locale:alternate")

    expected_locale_alt = "en_US" if parser.lang == "zh-CN" else "zh_CN"
    if locale_alt != expected_locale_alt:
        errors.append(
            f"{rel_path}: og:locale:alternate 应为 {expected_locale_alt!r}，"
            f"实际 {locale_alt!r}"
        )
    expected_og_rel = (
        "PrintStudio/og-image-zh.jpg"
        if rel_path.endswith("-zh.html")
        else "PrintStudio/og-image.jpg"
    )
    expected_og_url = BASE_URL.rstrip("/") + "/" + expected_og_rel
    if og_image != expected_og_url:
        errors.append(f"{rel_path}: og:image 应为 {expected_og_url!r}，实际 {og_image!r}")
    if twitter_image != og_image:
        errors.append(f"{rel_path}: twitter:image 应与 og:image 一致")
    if og_image_type != "image/jpeg":
        errors.append(f"{rel_path}: og:image:type 应为 'image/jpeg'")
    if og_image_width != "1200" or og_image_height != "630":
        errors.append(
            f"{rel_path}: og:image 尺寸声明应为 1200×630，"
            f"实际 {og_image_width!r}×{og_image_height!r}"
        )
    og_path = ROOT / expected_og_rel
    if not og_path.is_file():
        errors.append(f"{rel_path}: OG 图片不存在 {expected_og_rel}")
    elif image_dimensions(og_path) != (1200, 630):
        errors.append(
            f"{rel_path}: {expected_og_rel} 实际尺寸应为 1200×630，"
            f"实际 {image_dimensions(og_path)}"
        )

    icon_links = [
        (link.get("sizes", "").strip(), link.get("href", "").strip())
        for link in parser.links
        if "icon" in link.get("rel", "").lower().split()
    ]
    for size, href in (
        ("32x32", "./favicon-32x32.png"),
        ("16x16", "./favicon-16x16.png"),
    ):
        if (size, href) not in icon_links:
            errors.append(f"{rel_path}: 缺少 rel=icon sizes={size} href={href}")
    apple_icons = [
        link.get("href", "").strip()
        for link in parser.links
        if "apple-touch-icon" in link.get("rel", "").lower().split()
    ]
    if "./apple-touch-icon.png" not in apple_icons:
        errors.append(f"{rel_path}: 缺少 rel=apple-touch-icon ./apple-touch-icon.png")
    for icon_rel, expected_size in (
        ("PrintStudio/favicon-16x16.png", (16, 16)),
        ("PrintStudio/favicon-32x32.png", (32, 32)),
        ("PrintStudio/apple-touch-icon.png", (180, 180)),
    ):
        icon_path = ROOT / icon_rel
        if not icon_path.is_file():
            errors.append(f"PrintStudio 图标缺失：{icon_rel}")
        elif image_dimensions(icon_path) != expected_size:
            errors.append(
                f"{icon_rel}: 尺寸应为 {expected_size[0]}×{expected_size[1]}，"
                f"实际 {image_dimensions(icon_path)}"
            )

    expected_alts = printstudio_alternates(rel_path)
    if expected_alts is not None:
        alternates = [
            (
                link.get("hreflang", "").strip(),
                link.get("href", "").strip(),
            )
            for link in parser.links
            if "alternate" in link.get("rel", "").lower().split()
            and link.get("hreflang", "").strip()
        ]
        if len(alternates) != len(expected_alts) or dict(alternates) != expected_alts:
            errors.append(
                f"{rel_path}: hreflang alternates 应为 {expected_alts}，实际 {alternates}"
            )
        own_url = expected_alts.get(parser.lang or "")
        canonical = BASE_URL.rstrip("/") + expected_page_path(rel_path)
        if own_url != canonical:
            errors.append(f"{rel_path}: 页面语言与 hreflang/canonical 不一致")

    if len(parser.ld_json) != 1:
        errors.append(
            f"{rel_path}: 需要且只能有一个 JSON-LD 脚本，实际 {len(parser.ld_json)} 个"
        )
    else:
        raw_ld = parser.ld_json[0].strip()
        try:
            ld = json.loads(raw_ld)
        except json.JSONDecodeError as exc:
            errors.append(f"{rel_path}: JSON-LD 不是合法 JSON：{exc}")
            ld = None
        if ld is not None and not isinstance(ld, dict):
            errors.append(f"{rel_path}: JSON-LD 顶层应为对象")
        elif isinstance(ld, dict):
            if "schema.org" not in str(ld.get("@context", "")):
                errors.append(f"{rel_path}: JSON-LD @context 应包含 schema.org")
            ld_type = ld.get("@type")
            if rel_path in ("PrintStudio/index.html", "PrintStudio/index-zh.html"):
                if ld_type != "SoftwareApplication":
                    errors.append(
                        f"{rel_path}: 产品页 JSON-LD @type 应为 SoftwareApplication，"
                        f"实际 {ld_type!r}"
                    )
                for field in (
                    "name", "url", "description", "image", "icon",
                    "applicationCategory", "operatingSystem", "softwareVersion",
                    "featureList", "author", "publisher",
                ):
                    if not ld.get(field):
                        errors.append(
                            f"{rel_path}: JSON-LD SoftwareApplication 缺少 {field}"
                        )
                if ld.get("name") != "PrintStudio":
                    errors.append(f"{rel_path}: JSON-LD name 应为 PrintStudio")
                if ld.get("url") != BASE_URL + "PrintStudio/":
                    errors.append(
                        f"{rel_path}: JSON-LD url 应为 {BASE_URL + 'PrintStudio/'!r}"
                    )
                for forbidden in ("offers", "aggregateRating", "downloadUrl", "installUrl"):
                    if forbidden in ld:
                        errors.append(
                            f"{rel_path}: JSON-LD 不应包含未证实字段 {forbidden!r}"
                        )
                langs = ld.get("inLanguage")
                if (
                    not isinstance(langs, list)
                    or len(langs) != 13
                    or "en" not in langs
                    or "zh-CN" not in langs
                ):
                    errors.append(
                        f"{rel_path}: JSON-LD inLanguage 应为 13 种语言且含 en/zh-CN"
                    )
                screenshots = ld.get("screenshot")
                if not isinstance(screenshots, list) or len(screenshots) != 4:
                    errors.append(
                        f"{rel_path}: JSON-LD screenshot 应为 4 张真实截图的 URL 数组"
                    )
                else:
                    for shot_url in screenshots:
                        if not isinstance(shot_url, str):
                            errors.append(f"{rel_path}: JSON-LD screenshot 应为字符串 URL")
                        else:
                            check_json_asset_url(rel_path, "screenshot", shot_url, errors)
                for key in ("image", "icon"):
                    value = ld.get(key)
                    if not isinstance(value, str):
                        errors.append(f"{rel_path}: JSON-LD {key} 应为字符串 URL")
                    else:
                        check_json_asset_url(rel_path, key, value, errors)
                for role in ("author", "publisher"):
                    value = ld.get(role)
                    if (
                        not isinstance(value, dict)
                        or value.get("@type") != "Person"
                        or value.get("name") != "Yizhaorong"
                    ):
                        errors.append(
                            f"{rel_path}: JSON-LD {role} 应为 Person/Yizhaorong"
                        )
            else:
                if ld_type != "WebPage":
                    errors.append(
                        f"{rel_path}: 支持/隐私页 JSON-LD @type 应为 WebPage，"
                        f"实际 {ld_type!r}"
                    )
                expected_url = BASE_URL.rstrip("/") + expected_page_path(rel_path)
                if ld.get("url") != expected_url:
                    errors.append(
                        f"{rel_path}: JSON-LD url 应为 {expected_url!r}"
                    )
                for field in (
                    "name", "description", "dateModified", "isPartOf", "about",
                ):
                    if not ld.get(field):
                        errors.append(f"{rel_path}: JSON-LD WebPage 缺少 {field}")
                if ld.get("inLanguage") != parser.lang:
                    errors.append(
                        f"{rel_path}: JSON-LD inLanguage 应与 lang={parser.lang!r} 一致"
                    )
                is_part_of = ld.get("isPartOf")
                if (
                    not isinstance(is_part_of, dict)
                    or is_part_of.get("@type") != "WebSite"
                    or is_part_of.get("url") != BASE_URL + "PrintStudio/"
                ):
                    errors.append(
                        f"{rel_path}: JSON-LD isPartOf 应为本站 PrintStudio WebSite"
                    )
                about = ld.get("about")
                if (
                    not isinstance(about, dict)
                    or about.get("@type") != "SoftwareApplication"
                    or about.get("name") != "PrintStudio"
                    or about.get("url") != BASE_URL + "PrintStudio/"
                    or not about.get("description")
                    or not about.get("applicationCategory")
                    or not about.get("operatingSystem")
                ):
                    errors.append(
                        f"{rel_path}: JSON-LD about 应为完整的 PrintStudio SoftwareApplication"
                    )
                for forbidden in ("offers", "aggregateRating", "FAQPage"):
                    if forbidden in raw_ld:
                        errors.append(
                            f"{rel_path}: JSON-LD 不应包含未证实/未使用字段 {forbidden!r}"
                        )

    for index, (attr, line) in enumerate(parser.images):
        src = attr.get("src", "").strip()
        if attr.get("decoding") != "async":
            errors.append(
                f'{rel_path}:{line}: <img> 需要 decoding="async" ({src})'
            )
        if index > 0 and attr.get("loading") != "lazy":
            errors.append(
                f'{rel_path}:{line}: 非首图需要 loading="lazy" ({src})'
            )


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
    del desc, og_title, og_desc, og_site, og_type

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

    if rel_path in PRINTSTUDIO_STANDALONE_PAGES:
        nesting = NestingParser()
        nesting.feed(text)
        nesting.finish()
        for message in nesting.errors:
            errors.append(f"{rel_path}: HTML 嵌套错误：{message}")
        for duplicate_id in sorted(parser.duplicate_ids):
            errors.append(f"{rel_path}: 重复的 id={duplicate_id!r}")
        check_printstudio_metadata(
            rel_path, parser, one_meta, twitter_card, errors
        )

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

    favicon = ROOT / "favicon.ico"
    if not favicon.is_file():
        errors.append("favicon.ico: 缺失")
    else:
        favicon_data = favicon.read_bytes()
        if len(favicon_data) < 6 or favicon_data[:4] != b"\x00\x00\x01\x00":
            errors.append("favicon.ico: 不是有效的 ICO 文件")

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

    expected_alts_by_url: dict[str, dict[str, str]] = {}
    for en_rel, zh_rel in PRINTSTUDIO_LANG_PAIRS:
        en_url = BASE_URL.rstrip("/") + expected_page_path(en_rel)
        zh_url = BASE_URL.rstrip("/") + expected_page_path(zh_rel)
        alternates = {"en": en_url, "zh-CN": zh_url, "x-default": en_url}
        expected_alts_by_url[en_url] = alternates
        expected_alts_by_url[zh_url] = alternates
    for url_node in tree.getroot():
        if url_node.tag.rsplit("}", 1)[-1] != "url":
            continue
        loc = None
        alternates_list: list[tuple[str, str]] = []
        for child in url_node:
            child_tag = child.tag.rsplit("}", 1)[-1]
            if child_tag == "loc" and child.text:
                loc = child.text.strip()
            elif child_tag == "link":
                if (
                    child.get("rel", "").strip() == "alternate"
                    and child.get("hreflang", "").strip()
                ):
                    alternates_list.append(
                        (
                            child.get("hreflang", "").strip(),
                            child.get("href", "").strip(),
                        )
                    )
        expected_alt = expected_alts_by_url.get(loc or "")
        if expected_alt is not None:
            if (
                len(alternates_list) != len(expected_alt)
                or dict(alternates_list) != expected_alt
            ):
                errors.append(
                    f"sitemap.xml: {loc} 的 xhtml:link hreflang 与页面 head 不一致"
                )
        elif alternates_list:
            errors.append(
                f"sitemap.xml: {loc} 不应包含 xhtml:link hreflang"
            )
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
        if 'class="skip-link" href="#main"' not in text:
            errors.append(f"{rel_path}: 缺少跳转正文链接 class=\"skip-link\" href=\"#main\"")
        main_tags = re.findall(r"<main\b[^>]*>", text)
        if len(main_tags) != 1 or not re.search(r'\bid="main"', main_tags[0]):
            errors.append(f"{rel_path}: 需要有且只有一个 id=\"main\" 的 <main>")
        if 'aria-current="page"' not in text:
            errors.append(f"{rel_path}: 导航缺少 aria-current=\"page\"")


def check_candymatch_pages(errors: list[str]) -> None:
    """Guard CandyMatch standalone page and synchronized blog/home policy text."""
    all_pages = CANDYMATCH_STANDALONE_PAGES + CANDYMATCH_SYNC_PAGES
    for rel_path in all_pages:
        page = ROOT / rel_path
        if not page.is_file():
            errors.append(f"CandyMatch 页面缺失：{rel_path}")
            continue
        text = page.read_text(encoding="utf-8")
        for marker in CANDYMATCH_FORBIDDEN_MARKERS:
            if marker in text:
                errors.append(
                    f"{rel_path}: CandyMatch 政策仍含旧模板错误表述 {marker!r}"
                )
        for fact in CANDYMATCH_REQUIRED_FACTS:
            if fact not in text:
                errors.append(
                    f"{rel_path}: CandyMatch 政策缺少必要事实 {fact!r}"
                )
        for section_id in CANDYMATCH_SECTION_IDS:
            if f'id="{section_id}"' not in text:
                errors.append(
                    f"{rel_path}: CandyMatch 政策缺少章节锚点 id=\"{section_id}\""
                )
        if "mailto:yizhaorong@gmail.com" not in text:
            errors.append(
                f"{rel_path}: CandyMatch 政策缺少联系邮箱 mailto:yizhaorong@gmail.com"
            )
    for rel_path in CANDYMATCH_STANDALONE_PAGES:
        page = ROOT / rel_path
        if not page.is_file():
            continue
        text = page.read_text(encoding="utf-8")
        for marker in HEXO_SHELL_MARKERS:
            if marker in text:
                errors.append(
                    f"{rel_path}: CandyMatch 独立页仍含旧 Hexo 壳/博客痕迹 {marker!r}"
                )
        if len(re.findall(r"<h1\b", text)) != 1:
            errors.append(f"{rel_path}: CandyMatch 独立页需要有且只有一个 <h1>")
        if 'class="skip-link" href="#main"' not in text:
            errors.append(
                f"{rel_path}: 缺少跳转正文链接 class=\"skip-link\" href=\"#main\""
            )
        main_tags = re.findall(r"<main\b[^>]*>", text)
        if len(main_tags) != 1 or not re.search(r'\bid="main"', main_tags[0]):
            errors.append(
                f"{rel_path}: 需要有且只有一个 id=\"main\" 的 <main>"
            )
        if 'aria-current="page"' not in text:
            errors.append(f"{rel_path}: 导航缺少 aria-current=\"page\"")
        if "/2024/11/14/candymatch/" not in text:
            errors.append(f"{rel_path}: 缺少与博客文章版互链 /2024/11/14/candymatch/")
        nesting = NestingParser()
        nesting.feed(text)
        nesting.finish()
        for message in nesting.errors:
            errors.append(f"{rel_path}: HTML 嵌套错误：{message}")
    for rel_path in CANDYMATCH_SYNC_PAGES:
        page = ROOT / rel_path
        if not page.is_file():
            continue
        text = page.read_text(encoding="utf-8")
        if "/CandyMatch/Privacy.html" not in text:
            errors.append(f"{rel_path}: 缺少与独立页互链 /CandyMatch/Privacy.html")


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
                    elif url == FROZEN_POLICY_PAGES["CandyMatch/Privacy.html"] and (
                        "Sultan's Match" not in body
                        or "Version 2.0" not in body
                        or "1st November 2024" in body
                    ):
                        last_error = "CandyMatch 隐私政策线上内容未更新"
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
    check_candymatch_pages(errors)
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
        f"{len(PRINTSTUDIO_STANDALONE_PAGES)} 个 PrintStudio 独立页"
        "（含 OG/图标/hreflang/JSON-LD/结构校验），"
        f"{len(CANDYMATCH_STANDALONE_PAGES)} 个 CandyMatch 独立页"
        "（政策与博客文章/首页同步），"
        f"{len(FROZEN_POLICY_PAGES)} 个冻结政策页、{len(FROZEN_SUPPORT_PAGES)} 个冻结支持页"
    )
    if run_live:
        summary += f"，线上 {live_checked} 个核心 URL 可访问"
    print(summary + "。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
