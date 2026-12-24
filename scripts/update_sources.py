#!/usr/bin/env python3
"""Regenerate per-app AltStore source JSONs from upstream GitHub releases.

Each app gets its own source file (one JSON per app), in the same format as
INSAV's altsource.json / iPadn's altstore-source.json, so LiveContainer's
Sources tab can add each by URL and offer installs / updates.

Usage: python3 scripts/update_sources.py   (run from the repo root)

- Fetches each upstream repo's latest release (GitHub API; GITHUB_TOKEN is
used when present, otherwise unauthenticated).
- Downloads the .ipa asset and reads the REAL bundle ID / version / build /
minOS from its Info.plist. The tag alone is never trusted.
- Prepends a new version entry when (version, build) is new; keeps the
newest 5 versions. If the bundle ID changed, the app entry is updated and
the change is noted in the new version's description.
- The subtitle (source-level and app-level, per-app sources only) is
generated from the newest version: "最近更新：YY/MM/DD，版本：VX.Y.Z".
No purpose words: the owner knows what each app is for. The three
category sources carry no subtitle at all (owner, 2026-12-03): they are
collections, and he taps in to see the member apps himself.
- Writes <app>.json in the repo root. Safe to re-run: no change, no rewrite.
- Also rebuilds the three category sources (yingyin-yule.json,
yuedu-tingshu.json, shiyong-gongju.json) by merging the per-app files on
disk, so the daily sync keeps them fresh too.
"""

import json
import os
import plistlib
import sys
import tempfile
import urllib.request
import zipfile
from datetime import datetime

REPO = "thunderfireCN/livecontainer-sources"
BRANCH = "main"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}"

APPS = [
    {
        "file": "cloudn.json",
        "upstream": "mengangs/Cloudn",
        "name": "Cloudn",
        "identifier": "com.mengangs.cloudn.source",
        "developer": "mengangs",
        "category": "utilities",
        "tint": "#EA580C",
        "icon": "https://raw.githubusercontent.com/mengangs/Cloudn/main/docs/assets/icon-light.png",
        "website": "https://github.com/mengangs/Cloudn",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，"
            "安装包为作者发布的未签名 IPA。"
        ),
    },
    {
        "file": "piliplus.json",
        "upstream": "bggRGjQaUbCoE/PiliPlus",
        "name": "PiliPlus",
        "identifier": "com.example.piliplus.source",
        "developer": "bggRGjQaUbCoE",
        "category": "entertainment",
        "tint": "#FB7299",
        "icon": "https://raw.githubusercontent.com/bggRGjQaUbCoE/PiliPlus/main/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png",
        "website": "https://github.com/bggRGjQaUbCoE/PiliPlus",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，"
            "安装包为作者发布的未签名 IPA。"
            "注意：包名 com.example.piliplus，最低 iOS 15.0。"
        ),
    },
    {
        # iPadn ships two IPAs per release (standard + lite); the
        # standard build is used, the '-lite-' variant is skipped.
        "file": "ipadn.json",
        "upstream": "mengangs/ipadn",
        "asset_exclude_substr": "-lite-",
        "name": "iPadn",
        "identifier": "app.local.ipadn.source",
        "developer": "mengangs",
        "category": "utilities",
        "tint": "#000000",
        "icon": "https://raw.githubusercontent.com/mengangs/ipadn/main/docs/images/icon.png",
        "website": "https://github.com/mengangs/ipadn",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，安装包为作者发布的未签名 IPA。"
            "注意：最低 iOS 16.0；请用小号 Apple ID 登录，不要用主号。"
        ),
    },
    {
        # Mirror of the upstream official source. Lyn chose the official
        # source on 2026-11-21; this mirror exists only so the subtitle
        # follows the house format (last update date + version).
        "file": "zhihu.json",
        "upstream": "huamurui/zhihu-minus-minus",
        "name": "知乎",
        "identifier": "com.huamurui.zhihuminusminus.source",
        "developer": "huamurui",
        "category": "social",
        "tint": "#0066FF",
        "icon": "https://raw.githubusercontent.com/huamurui/zhihu-minus-minus/main/src/assets/images/icon.png",
        "website": "https://github.com/huamurui/zhihu-minus-minus",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，安装包为作者发布的未签名 IPA。"
            "注意：最低 iOS 16.4。"
        ),
    },
    {
        # 随身听书：聚合听书工具，支持自定义源。iOS 版只在正式版里
        # 发 unsigned IPA（v5.8 起 iOS 5.8.1）。上游仓库里没有图标
        # 文件，图标是从 IPA 里提取的，放在本仓库 icons/ssts.png。
        "file": "ssts.json",
        "upstream": "whykang/ssts--Android",
        "name": "随身听书",
        "identifier": "com.wang.ssts.source",
        "developer": "whykang",
        "category": "entertainment",
        "tint": "#F97316",
        "icon": "https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/icons/ssts.png",
        "website": "https://github.com/whykang/ssts--Android",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，"
            "安装包为作者发布的未签名 IPA。"
            "注意：包名 com.wang.ssts，最低 iOS 15.0。"
        ),
    },
    {
        # HentaiPark：多站点漫画、图集、视频、小说与游戏聚合客户端。
        # 上游原名 drdon1234/Hentai-Park，现为 twobirdsfly/Hentai-Park。
        # 每版都发 unsigned IPA（ios-arm64-unsigned），是真机包。
        "file": "hentaipark.json",
        "upstream": "twobirdsfly/Hentai-Park",
        "name": "HentaiPark",
        "identifier": "com.hentaipark.hentaiPark.source",
        "developer": "twobirdsfly",
        "category": "entertainment",
        "tint": "#C06040",
        "icon": "https://raw.githubusercontent.com/twobirdsfly/Hentai-Park/main/assets/branding/app_icon.png",
        "website": "https://github.com/twobirdsfly/Hentai-Park",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，"
            "安装包为作者发布的未签名 IPA。"
            "注意：包名 com.hentaipark.hentaiPark，最低 iOS 15.0。"
        ),
    },
    {
        # GuoApp：Flutter 多端独立影视应用。上游每版都发 unsigned IPA
        #（ios-unsigned），是真机包。
        "file": "guoapp.json",
        "upstream": "Xanerix/guoapp",
        "name": "GuoApp",
        "identifier": "com.yingshib.xg.source",
        "developer": "Xanerix",
        "category": "entertainment",
        "tint": "#5B8DEF",
        "icon": "https://raw.githubusercontent.com/Xanerix/guoapp/main/ios/Runner/Assets.xcassets/AppIcon.appiconset/Icon-App-1024x1024@1x.png",
        "website": "https://github.com/Xanerix/guoapp",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，"
            "安装包为作者发布的未签名 IPA。"
            "注意：包名 com.yingshib.xg，最低 iOS 15.1。"
        ),
    },
    {
        # D2R Mobile：直接给 SideStore 用的单源，不进 LiveContainer 分类源。
        # 上游每版发两个 IPA：标准版给 iOS 26+，-ios18 版给 iOS 18–25；
        # 这里只跟标准版。副标题带 build 号，区分同版本的不同构建。
        # 上游还交错发 tvOS/macOS 版 release，/releases/latest 经常指向
        # 它们（macOS 版没有 IPA），所以扫描 release 列表找第一个带
        # iOS 标准版 IPA 的（2026-12-04 实测 latest 是 macOS 版，
        # 源因此没更新到 2.3.8）。
        "file": "d2r-mobile.json",
        "upstream": "jiayx/d2r-mobile-build",
        "scan_releases": True,
        "asset_exclude_substr": ["-ios18", "-tvos", "-macos"],
        "version_template": "V{version}-build.{build}",
        "name": "D2R Mobile",
        "identifier": "org.d2rmobile.app.source",
        "developer": "jiayx",
        "category": "games",
        "tint": "#B91C1C",
        "icon": "https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/icons/d2r-mobile.png",
        "website": "https://github.com/jiayx/d2r-mobile-build",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，安装包为作者发布的未签名 IPA。"
            "注意：包名 org.d2rmobile.app，最低 iOS 26.0；"
            "需使用配套 Data。"
        ),
    },
    {
        # APP：IPA/TestFlight 工具类应用（pxx917144686/APP），
        # 每版发 APP_x.y.z.ipa 未签名包，另有 APP.zip 忽略。
        "file": "app.json",
        "upstream": "pxx917144686/APP",
        "name": "APP",
        "identifier": "com.pxx917144686.app.source",
        "developer": "pxx917144686",
        "category": "utilities",
        "tint": "#0A84FF",
        "icon": "https://raw.githubusercontent.com/pxx917144686/APP/main/APP/Resources/Assets.xcassets/AppIcon.appiconset/1024.png",
        "website": "https://github.com/pxx917144686/APP",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，安装包为作者发布的未签名 IPA。"
            "注意：包名 com.pxx917144686.App，最低 iOS 17.0。"
        ),
    },
    {
        # AirBeep：通话录音提示音开关（LinkPass888/AirBeep），
        # 每版发 airbeep-vX.Y.Z-unsigned.ipa 未签名包。
        # 2026-12-13 Lyn 定加回，进实用工具类。
        "file": "airbeep.json",
        "upstream": "LinkPass888/AirBeep",
        "name": "AirBeep",
        "identifier": "com.linkpass888.airbeep.source",
        "developer": "LinkPass888",
        "category": "utilities",
        "tint": "#30D158",
        "icon": "https://raw.githubusercontent.com/LinkPass888/AirBeep/main/airbeep/Assets.xcassets/AppIcon.appiconset/icon-light.png",
        "website": "https://github.com/LinkPass888/AirBeep",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，安装包为作者发布的未签名 IPA。"
            "注意：最低 iOS 18.1，支持范围 iOS/iPadOS 18.1–27.3，"
            "依赖非公开系统行为，升级系统前先看上游说明。"
        ),
    },
    {
        # WQFiles：文件管理/缓存清理（kolbicz/WQFiles），GPL-3.0 开源，
        # 每版发 WQFiles.ipa 未签名包，另有 WQFiles-trollstore.tipa
        # （TrollStore 版）必须排除。2026-12-24 Lyn 定加，进实用工具类，
        # 装 LiveContainer 只用清理缓存。
        "file": "wqfiles.json",
        "upstream": "kolbicz/WQFiles",
        "asset_exclude_substr": "trollstore",
        "name": "WQFiles",
        "identifier": "com.kolbicz.wqfiles.source",
        "developer": "kolbicz",
        "category": "utilities",
        "tint": "#0A84FF",
        "icon": "https://raw.githubusercontent.com/kolbicz/WQFiles/main/icons/AppIcon1024.png",
        "website": "https://github.com/kolbicz/WQFiles",
        "description": (
            "本源由 Lyn 的公开仓库自动维护，安装包为作者发布的未签名 IPA。"
            "注意：最低 iOS 15.0。"
        ),
    },
]

# Category sources (confirmed by Lyn 2026-12-01). Each category merges its
# member apps' single-app JSONs into one source file, so LiveContainer
# only needs three sources instead of eight.
#   影音娱乐： PiliPlus / HentaiPark / GuoApp
#   阅读听书： 随身听书 / 知乎
#   实用工具： Cloudn / iPadn / APP / AirBeep / WQFiles
# Adding a new app later: add its single-app entry to APPS first, then add
# its file to the matching category's "members" list here. The daily sync
# rebuilds the category files from the per-app files on disk.
CATEGORIES = [
    {
        "file": "yingyin-yule.json",
        "name": "影音娱乐",
        "identifier": "cn.thunderfire.livecontainer.yingyin-yule",
        "members": ["piliplus.json", "hentaipark.json", "guoapp.json"],
    },
    {
        "file": "yuedu-tingshu.json",
        "name": "阅读听书",
        "identifier": "cn.thunderfire.livecontainer.yuedu-tingshu",
        "members": ["ssts.json", "zhihu.json"],
    },
    {
        "file": "shiyong-gongju.json",
        "name": "实用工具",
        "identifier": "cn.thunderfire.livecontainer.shiyong-gongju",
        "members": ["cloudn.json", "ipadn.json", "app.json", "airbeep.json", "wqfiles.json"],
    },
]

MAX_VERSIONS = 5
MAX_BODY_CHARS = 3000


def api_get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.load(resp)


def read_ipa_info(ipa_path):
    with zipfile.ZipFile(ipa_path) as z:
        cands = [
            n for n in z.namelist()
            if n.startswith("Payload/") and n.count("/") == 2 and n.endswith(".app/Info.plist")
        ]
        if not cands:
            raise RuntimeError(f"no Info.plist in {ipa_path}")
        d = plistlib.loads(z.read(cands[0]))
    return {
        "bundle": d.get("CFBundleIdentifier"),
        "version": d.get("CFBundleShortVersionString"),
        "build": str(d.get("CFBundleVersion")),
        "min_os": d.get("MinimumOSVersion") or "15.0",
    }


def pick_ipa(app, assets):
    """First .ipa asset, skipping names containing asset_exclude_substr
    (a string or list of strings; e.g. iPadn ships a '-lite-' variant
    alongside the standard build).
    """
    cands = [a for a in assets if a["name"].lower().endswith(".ipa")]
    excl = app.get("asset_exclude_substr")
    if excl:
        if isinstance(excl, str):
            excl = [excl]
        cands = [a for a in cands
                 if not any(e in a["name"] for e in excl)]
    return cands[0] if cands else None


def fetch_release(app):
    """Return (release, ipa_asset) for an app.

    Normal repos use /releases/latest. Prerelease-only repos
    and repos whose latest release may be another platform's build
    (D2R Mobile: tvOS/macOS) need the releases list, scanned
    newest-first for the first release carrying a matching .ipa asset.
    """
    if app.get("prerelease") or app.get("scan_releases"):
        rels = api_get(f"https://api.github.com/repos/{app['upstream']}/releases?per_page=10")
        for rel in rels:
            asset = pick_ipa(app, rel.get("assets", []))
            if asset:
                return rel, asset
        return None, None
    rel = api_get(f"https://api.github.com/repos/{app['upstream']}/releases/latest")
    return rel, pick_ipa(app, rel.get("assets", []))


def display_version(app, entry):
    """Version string for the subtitle, e.g. 'V2.2.1'. Apps whose public
    version carries a build suffix (tags like v1.6b22) set
    version_template, e.g. 'V{version}b{build}' -> 'V1.6b22'.
    """
    tmpl = app.get("version_template", "V{version}")
    return tmpl.format(version=entry["version"],
                       build=entry.get("buildVersion", ""))


def make_subtitle(app, entry):
    """Subtitle from the newest version entry, e.g.
    '最近更新: 26/11/14，版本: V2.2.1'. Date is the version's release date.
    Colons are half-width ASCII, each followed by one half-width space;
    the comma stays full-width.
    """
    date_iso = entry.get("date")
    if date_iso:
        dt = datetime.fromisoformat(date_iso.replace("Z", "+00:00"))
        return f"最近更新: {dt:%y/%m/%d}，版本: {display_version(app, entry)}"
    return f"版本: {display_version(app, entry)}"


def build_source(app, bundle, versions):
    subtitle = make_subtitle(app, versions[0]) if versions else ""
    return {
        "name": app["name"],
        "identifier": app["identifier"],
        "sourceURL": f"{RAW_BASE}/{app['file']}",
        "subtitle": subtitle,
        "description": app["description"],
        "iconURL": app["icon"],
        "website": app["website"],
        "tintColor": app["tint"],
        "featuredApps": [bundle],
        "apps": [
            {
                "name": app["name"],
                "bundleIdentifier": bundle,
                "developerName": app["developer"],
                "subtitle": subtitle,
                "localizedDescription": app["description"],
                "iconURL": app["icon"],
                "tintColor": app["tint"],
                "category": app["category"],
                "versions": versions,
                "appPermissions": {"entitlements": [], "privacy": {}},
            }
        ],
        "news": [],
    }


def build_category_sources(root):
    """Build the three category sources by merging member apps' single-app
    JSONs from disk. Category sources carry no subtitle (owner,
    2026-12-03); per-app entries are copied verbatim, versions included.
    Idempotent: rewrites a file only when its content differs.
    """
    for cat in CATEGORIES:
        apps = []
        for member_file in cat["members"]:
            path = os.path.join(root, member_file)
            if not os.path.exists(path):
                print(f"[{cat['name']}] member {member_file} missing, skipped")
                continue
            with open(path, encoding="utf-8") as fh:
                src = json.load(fh)
            member_apps = src.get("apps", [])
            if not member_apps:
                continue
            apps.append(member_apps[0])
        if not apps:
            print(f"[{cat['name']}] no members, skipped")
            continue
        first = apps[0]
        names = "、".join(a["name"] for a in apps)
        source = {
            "name": cat["name"],
            "identifier": cat["identifier"],
            "sourceURL": f"{RAW_BASE}/{cat['file']}",
            "description": (
                f"{cat['name']}类合集：{names}。"
                "本源由 Lyn 的公开仓库自动维护，"
                "安装包为作者发布的未签名 IPA。"
            ),
            "iconURL": first.get("iconURL", ""),
            "website": f"https://github.com/{REPO}",
            "tintColor": first.get("tintColor", ""),
            "featuredApps": [a["bundleIdentifier"] for a in apps],
            "apps": apps,
            "news": [],
        }
        path = os.path.join(root, cat["file"])
        existing = None
        if os.path.exists(path):
            with open(path, encoding="utf-8") as fh:
                existing = json.load(fh)
        if existing == source:
            print(f"[{cat['name']}] already up to date")
            continue
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(source, fh, ensure_ascii=False, indent=2)
            fh.write("\n")
        print(f"[{cat['name']}] wrote {len(apps)} apps")


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    changed = []
    succeeded = 0
    for app in APPS:
        try:
            rel, asset = fetch_release(app)
        except Exception as e:
            # One dead upstream (e.g. repo blocked/removed) or a transient
            # API error must not kill the whole daily run (2026-12-14: a
            # 3-second failure mailed the owner, retry 7 min later passed);
            # skip it and keep the others updating.
            print(f"[{app['name']}] upstream check failed ({e!r}), skipped")
            continue
        if rel is None or asset is None:
            print(f"[{app['name']}] no .ipa release found, skipped")
            continue
        tag = (rel.get("tag_name") or "").strip()
        with tempfile.TemporaryDirectory() as td:
            ipa_path = os.path.join(td, asset["name"])
            try:
                urllib.request.urlretrieve(asset["browser_download_url"], ipa_path)
                info = read_ipa_info(ipa_path)
            except Exception as e:
                print(f"[{app['name']}] download/read failed ({e!r}), skipped")
                continue
            succeeded += 1
            if not info["bundle"] or not info["version"]:
                print(f"[{app['name']}] unreadable Info.plist, skipped")
                continue

            path = os.path.join(root, app["file"])
            existing = None
            if os.path.exists(path):
                with open(path, encoding="utf-8") as fh:
                    existing = json.load(fh)

            versions = []
            if existing:
                versions = existing.get("apps", [{}])[0].get("versions", [])
            is_new = not (versions and versions[0].get("version") == info["version"]
                          and str(versions[0].get("buildVersion")) == info["build"])
            if is_new:
                body = (rel.get("body") or "").strip()[:MAX_BODY_CHARS]
                old_bundle = None
                if existing:
                    old_bundle = existing.get("apps", [{}])[0].get("bundleIdentifier")
                note = ""
                if old_bundle and old_bundle != info["bundle"]:
                    note = (
                        f"⚠️ 注意：本版包名由 {old_bundle} 改为 {info['bundle']}，"
                        "与旧版不是同一个包名，装上会是另一个 App，数据不互通，"
                        "作者建议 iOS 用户先用云备份。\n\n"
                    )
                entry = {
                    "version": info["version"],
                    "buildVersion": info["build"],
                    "date": rel.get("published_at"),
                    "localizedDescription": (note + body) if body else note.rstrip("\n"),
                    "downloadURL": asset["browser_download_url"],
                    "size": asset["size"],
                    "minOSVersion": info["min_os"],
                }
                versions = [entry] + [v for v in versions
                                     if not (v.get("version") == info["version"]
                                             and str(v.get("buildVersion")) == info["build"])]
                versions = versions[:MAX_VERSIONS]

            source = build_source(app, info["bundle"], versions)
            if existing == source:
                print(f"[{app['name']}] already at {info['version']} ({info['build']})")
                continue
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(source, fh, ensure_ascii=False, indent=2)
                fh.write("\n")
            print(f"[{app['name']}] wrote {info['version']} ({info['build']}) "
                  f"bundle {info['bundle']} size {asset['size']}")
            changed.append(app["file"])
    build_category_sources(root)
    print("changed:", changed if changed else "none")
    if succeeded == 0:
        print("ERROR: no app could be checked, all upstreams failed")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
