#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
构建「周末的软件源 · 开源应用集」AltStore 源（oss.json）
以及 gh-proxy 镜像版（oss-proxy.json）

数据来源（全部为开源 / 官方合法源，使用公开 JSON）：
  1. AltGallery      https://github.com/bebound/AltGallery  -> all-apps.json（GitHub 开源 iOS 应用，MIT）
  2. AltStore 官方源  https://apps.altstore.io/
  3. SideStore 官方源 https://apps.sidestore.io/

只合并 apps 数组，不复制任何上游顶层字段（如 userInfo / token / patreon 信息）。
按 bundleIdentifier 去重，先到先得：AltGallery > AltStore 官方 > SideStore 官方。
跳过指向 patreon.com/file 的会员专属历史版本链接（匿名无法下载）。

用法：
  python build_oss_source.py              # 拉取上游并生成 oss.json
  python build_oss_source.py --check      # 只校验已有的 oss.json（不联网）
  python build_oss_source.py --proxy      # 生成 oss-proxy.json：GitHub 链接经 gh-proxy.com 镜像，独立 identifier/sourceURL
  python build_oss_source.py --out xxx.json
  python build_oss_source.py --check --out oss-proxy.json
"""
import argparse
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = [
    ("AltGallery", "https://cdn.jsdelivr.net/gh/bebound/AltGallery@master/all-apps.json"),
    ("AltStore", "https://apps.altstore.io/"),
    ("SideStore", "https://apps.sidestore.io/"),
]
JAIL_RAW = ("https://raw.githubusercontent.com/", "https://github.com/", "https://user-images.githubusercontent.com/")
PROXY_PREFIX = "https://gh-proxy.com/"

NAME = "周末的软件源 · 开源应用集"
IDENTIFIER = "store.zhoumo.opensource"
SUBTITLE = "开源 iOS 应用：GitHub 精选 + AltStore / SideStore 官方源"
DESCRIPTION = (
    "只收录开源或官方分发的 iOS 应用（AltGallery 精选 + AltStore 官方 + SideStore 官方）。"
    "来源与署名：AltGallery（github.com/bebound/AltGallery）、AltStore（altstore.io）、"
    "SideStore（sidestore.io）。原应用版权归各自开发者所有，请遵守各自开源许可。"
)
ICON_URL = "https://cdn.jsdelivr.net/gh/bebound/AltGallery@master/assets/icon.webp"
WEBSITE = "https://github.com/bebound/AltGallery"
SOURCE_URL = "https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/oss.json"
PROXY_NAME = "周末的软件源 · 开源应用集（gh-proxy 镜像）"
PROXY_IDENTIFIER = "store.zhoumo.opensource.proxy"
PROXY_SOURCE_URL = "https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/oss-proxy.json"
TINT = "3B82F6"

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{8})$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$")


def fetch_json(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "zhoumo-oss-source-builder/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def proxyize(url):
    if isinstance(url, str) and url.startswith(JAIL_RAW):
        return PROXY_PREFIX + url
    return url


def clean_color(c):
    if isinstance(c, str):
        m = HEX_RE.match(c.strip())
        if m:
            return m.group(1).upper()
    return None


def norm_versions(app):
    out = []
    for v in app.get("versions") or []:
        if not isinstance(v, dict):
            continue
        dl = v.get("downloadURL") or ""
        # 官方源里的历史 Beta 版本有些指向 patreon.com/file（需登录/会员，匿名下载必然失败），跳过
        if "patreon.com/file" in dl:
            continue
        nv = {
            "version": str(v.get("version", "")),
            "date": v.get("date") or v.get("versionDate") or "",
            "localizedDescription": v.get("localizedDescription") or v.get("versionDescription") or "",
            "downloadURL": dl,
            "size": int(v["size"]) if isinstance(v.get("size"), (int, float)) else v.get("size"),
        }
        for k in ("minOSVersion", "buildVersion", "sha256"):
            if v.get(k):
                nv[k] = v[k]
        out.append(nv)
    return out


def norm_app(app, proxy=False):
    versions = norm_versions(app)
    if not versions:
        return None
    urls = app.get("screenshotURLs") or app.get("screenshots") or []
    if not isinstance(urls, list):
        urls = []
    a = {
        "name": app.get("name") or "",
        "bundleIdentifier": app.get("bundleIdentifier") or "",
        "developerName": app.get("developerName") or "",
        "localizedDescription": app.get("localizedDescription") or "",
        "iconURL": app.get("iconURL") or "",
        "screenshotURLs": [u for u in urls if isinstance(u, str)],
        "versions": versions,
    }
    for k in ("subtitle", "category"):
        if app.get(k):
            a[k] = app[k]
    tint = clean_color(app.get("tintColor"))
    if tint:
        a["tintColor"] = tint
    latest = versions[0]
    a["version"] = latest["version"]
    a["versionDate"] = latest["date"]
    a["versionDescription"] = latest["localizedDescription"]
    a["downloadURL"] = latest["downloadURL"]
    a["size"] = latest["size"]
    a["beta"] = bool(app.get("beta", False))
    if proxy:
        a["iconURL"] = proxyize(a["iconURL"])
        a["screenshotURLs"] = [proxyize(u) for u in a["screenshotURLs"]]
        for v in a["versions"]:
            v["downloadURL"] = proxyize(v["downloadURL"])
        a["downloadURL"] = a["versions"][0]["downloadURL"]
    return a


def build(proxy=False):
    merged = {}
    stats = {}
    for label, url in SOURCES:
        data = fetch_json(url)
        apps = data.get("apps") or []
        kept = skipped = 0
        for raw in apps:
            app = norm_app(raw, proxy=proxy)
            if not app or not app["bundleIdentifier"]:
                continue
            bid = app["bundleIdentifier"]
            if bid in merged:
                skipped += 1
                continue
            merged[bid] = app
            kept += 1
        stats[label] = {"fetched": len(apps), "kept": kept, "dup_skipped": skipped}
    doc = {
        "name": PROXY_NAME if proxy else NAME,
        "identifier": PROXY_IDENTIFIER if proxy else IDENTIFIER,
        "subtitle": SUBTITLE,
        "description": DESCRIPTION,
        "iconURL": proxyize(ICON_URL) if proxy else ICON_URL,
        "tintColor": TINT,
        "website": WEBSITE,
        "sourceURL": PROXY_SOURCE_URL if proxy else SOURCE_URL,
        "apps": list(merged.values()),
    }
    return doc, stats


def check(doc):
    """返回错误/警告列表；空错误表示通过。"""
    errs, warns = [], []
    for k in ("name", "identifier", "apps"):
        if not doc.get(k):
            errs.append("顶层缺少 %s" % k)
    apps = doc.get("apps") or []
    if not isinstance(apps, list) or not apps:
        errs.append("apps 为空")
        return errs, warns
    seen = set()
    for i, a in enumerate(apps):
        tag = "apps[%d] %s" % (i, a.get("name"))
        for k in ("name", "bundleIdentifier", "developerName", "localizedDescription", "iconURL", "versions"):
            if not a.get(k):
                errs.append("%s 缺少 %s" % (tag, k))
        bid = a.get("bundleIdentifier")
        if bid in seen:
            errs.append("%s bundleIdentifier 重复: %s" % (tag, bid))
        seen.add(bid)
        if a.get("tintColor") is not None and not HEX_RE.match(str(a["tintColor"])):
            errs.append("%s tintColor 非法: %r" % (tag, a.get("tintColor")))
        if not str(a.get("iconURL", "")).startswith("https://"):
            errs.append("%s iconURL 非 https" % tag)
        for j, v in enumerate(a.get("versions") or []):
            vt = "%s versions[%d]" % (tag, j)
            if not v.get("version"):
                errs.append("%s 缺少 version" % vt)
            if not DATE_RE.match(str(v.get("date", ""))):
                errs.append("%s date 非 ISO8601: %r" % (vt, v.get("date")))
            if not str(v.get("downloadURL", "")).startswith("https://"):
                errs.append("%s downloadURL 非 https" % vt)
            if not isinstance(v.get("size"), int) or v.get("size", 0) <= 0:
                errs.append("%s size 非正整数: %r" % (vt, v.get("size")))
            if not v.get("localizedDescription"):
                warns.append("%s localizedDescription 为空" % vt)
        if not a.get("screenshotURLs"):
            warns.append("%s screenshotURLs 为空" % tag)
    return errs, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只校验已有输出文件")
    ap.add_argument("--proxy", action="store_true", help="生成 gh-proxy 镜像版（默认输出 oss-proxy.json）")
    ap.add_argument("--out", default=None, help="输出路径（默认 oss.json；--proxy 时默认 oss-proxy.json）")
    args = ap.parse_args()
    out = args.out or os.path.join(HERE, "oss-proxy.json" if args.proxy else "oss.json")

    if args.check:
        with open(out, encoding="utf-8") as f:
            doc = json.load(f)
        errs, warns = check(doc)
        print("apps=%d versions=%d" % (len(doc.get("apps", [])), sum(len(a.get("versions", [])) for a in doc.get("apps", []))))
        print("errors=%d warnings=%d" % (len(errs), len(warns)))
        for e in errs[:20]:
            print("  ERR ", e)
        for w in warns[:10]:
            print("  WARN", w)
        return 1 if errs else 0

    doc, stats = build(proxy=args.proxy)
    errs, warns = check(doc)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)
    print("written:", out, os.path.getsize(out), "bytes")
    print("apps=%d versions=%d" % (len(doc["apps"]), sum(len(a["versions"]) for a in doc["apps"])))
    for k, v in stats.items():
        print("  %-10s fetched=%d kept=%d dup_skipped=%d" % (k, v["fetched"], v["kept"], v["dup_skipped"]))
    print("errors=%d warnings=%d" % (len(errs), len(warns)))
    for e in errs[:20]:
        print("  ERR ", e)
    for w in warns[:10]:
        print("  WARN", w)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())