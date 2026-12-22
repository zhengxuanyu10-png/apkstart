# 周末的软件源 · AltStore 源 JSON 镜像

本分支（`appstore`）只放 AltStore / SideStore / Feather / LiveContainer 可直接添加的源 JSON。

## 源地址

| 文件 | 源地址（jsDelivr） | 内容 |
|---|---|---|
| `zhoumo2.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/zhoumo2.json` | 周末的软件源（免解锁+）全量：1932 个 App / 2909 个版本（推荐） |
| `zhoumo.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/zhoumo.json` | 周末的软件源（免解锁+）：1643 个 App，每个 1 个版本 |
| `repo.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/repo.json` | 与 `zhoumo.json` 同内容（旧地址，保留兼容） |
| `oss.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/oss.json` | 开源应用集：AltGallery + AltStore / SideStore 官方，150 个 App / 208 个版本（开源、官方分流） |
| `repo_mini.json` / `zhoumo_mini.json` / `zhoumo2_mini.json` | — | 30 条精简排错样本，不要添加为源 |

raw 地址：`https://raw.githubusercontent.com/zhengxuanyu10-png/apkstart/appstore/<文件>`（国内可能不稳）。

## 维护记录

- **2026-12-22** 修复下载链接协议：`alist.zhoumo.store:5244` 是纯 HTTP 端口，原先 JSON 里写成 `https://alist.zhoumo.store:5244/...`，TLS 握手失败（影响 `zhoumo2.json` 1830/2909 个版本、`zhoumo.json` 607/1643 个）；已把该端口链接统一改为 `http://`。`:5444` 是 HTTPS，未动。
- **2026-12-22** 每个 JSON 使用独立 `identifier` 并让 `sourceURL` 指向自身：`zhoumo.json`/`repo.json` → `store.zhoumo.appstore`，`zhoumo2.json` → `store.zhoumo.appstore.full`，`oss.json` → `store.zhoumo.opensource`，mini 文件 → `.mini` 后缀。
- 已知：`xin.iosxin.top` 的 31 个版本当前域名无 DNS 解析、暂不可下（条目保留，域名恢复后自动可用）。
- 已知：`screenshotURLs` 均来自原站、为空数组；`iconURL` 与大部分下载链接都指向 `zz.zhoumo.store` / `alist.zhoumo.store`（单点）。

## oss.json（开源应用集）

- 来源：AltGallery（github.com/bebound/AltGallery，MIT，145 个开源 iOS App）+ AltStore 官方源（apps.altstore.io，6 个 App / 87 个版本）+ SideStore 官方源（apps.sidestore.io，1 个 App / 12 个版本）。
- 合并规则：按 `bundleIdentifier` 去重（AltGallery 优先）；剔除 9 条 `patreon.com/file` 会员历史版本；只合并 `apps`，不复制上游顶层字段。
- 维护：`python build_oss_source.py` 重新生成；`--check` 只校验；`--proxy` 把 GitHub raw/release 链接改写到 `https://gh-proxy.com/` 镜像。
- 版权归各自开发者，遵循各自开源许可。

## 其它

- `zhoumo*.json` 是第三方源「周末的软件源」的镜像，内容与版权归原站及各自开发者所有。
- jsDelivr 缓存刷新：`https://purge.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/<文件>`。

> AI生成
