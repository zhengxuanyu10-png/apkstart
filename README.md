# 周末的软件源 · AltStore 源 JSON 镜像

本分支（`appstore`）只放 AltStore / SideStore / Feather / LiveContainer 可直接添加的源 JSON。

## 源地址

| 文件 | 源地址（jsDelivr） | 内容 |
|---|---|---|
| `zhoumo2.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/zhoumo2.json` | 周末的软件源（免解锁+）全量：**1909 个 App / 2889 个版本**（2026-12-22 刷新，推荐） |
| `zhoumo.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/zhoumo.json` | 同源「仅最新版」：1909 个 App，每个 1 个版本 |
| `repo.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/repo.json` | 与 `zhoumo.json` 同内容（旧地址，保留兼容） |
| `oss.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/oss.json` | 开源应用集：AltGallery + AltStore / SideStore 官方，150 个 App / 208 个版本（开源、官方分流） |
| `oss-proxy.json` | `https://cdn.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/oss-proxy.json` | 同上「gh-proxy 镜像版」：GitHub 资源经 `gh-proxy.com` 转发，150 个 App / 208 个版本（国内网络用） |
| `repo_mini.json` / `zhoumo_mini.json` / `zhoumo2_mini.json` | — | 30 条精简排错样本，不要添加为源 |

raw 地址：`https://raw.githubusercontent.com/zhengxuanyu10-png/apkstart/appstore/<文件>`（国内可能不稳）。

## 维护记录

- **2026-12-22（晚）用 student 实时源刷新 `zhoumo*.json`**：数据来自 student 服务器 `/opt/appstore` 的 `/repo.json`（`appstore-sync.timer` 每 6h 从原站 feed + `known.json` + AList 全库合成；2026-12-22 19:45 UTC+8 快照）。`zhoumo2.json` 从 11-15 旧快照 1932/2909 变为 1909/2889；`zhoumo.json` / `repo.json` 从 1643 变为 1909（仅最新版）；三个 mini 按「父文件前 30 条」重生成。
- **2026-12-22（晚）清理死链**：`xin.iosxin.top`（31 条）与 `pw.appds.cn` / `pu.appds.cn`（4 条）域名均 NXDOMAIN（阿里 DNS 也查无解析），AList 全库里也没有同名替身 → 合计 **35 个死链 App 已从源中移除**。student 的 `sync.py` 同步加 `DEAD_HOSTS` 过滤，之后定时同步不会再带回。
- **2026-12-22（晚）student 侧修复**：`serve.py` 的 `_https()` 原来把 `http://alist.zhoumo.store:5244/...` 强行升成 `https://`（该端口只开 HTTP → 1841 个版本 TLS 失败）；现对「显式非 80/443 端口」保留 http。`_to_altstore` 输出的 identifier/sourceURL 改为 `store.zhoumo.appstore.full` / `zhoumo2.json`。
- **2026-12-22** 修复下载链接协议（`alist.zhoumo.store:5244` 的 https → http）；`zhoumo.json` / `repo.json` 607 个 App、`zhoumo2.json` 1830 个版本受影响，`zhoumo2_mini.json` 55 处。
- **2026-12-22** 每个 JSON 独立 `identifier` 并让 `sourceURL` 指向自身：`zhoumo.json` / `repo.json` → `store.zhoumo.appstore`；`zhoumo2.json` → `store.zhoumo.appstore.full`；`oss.json` → `store.zhoumo.opensource`；`oss-proxy.json` → `store.zhoumo.opensource.proxy`；mini → `.mini` / `.full.mini`。
- 已知：`screenshotURLs` 均为空数组；`iconURL` 与下载链接集中在 `zz.zhoumo.store` / `alist.zhoumo.store`（单点）；`bq.iosxin.top` 19 个版本仍可用（实测 206）。
- 校验（2026-12-22 21:0x）：8 个 JSON 全部可解析，`bundleIdentifier` 无重复，`downloadURL` 全为 http(s)；`oss.json --check` 0 error / 2 warning（Facet、iReloc 上游本就无截图）。

## oss.json / oss-proxy.json（开源应用集）

- 来源：AltGallery（github.com/bebound/AltGallery，MIT，约 145 个开源 iOS App）+ AltStore 官方源（apps.altstore.io，6 个 App / 87 个版本）+ SideStore 官方源（apps.sidestore.io，1 个 App / 12 个版本）。
- 合并规则：按 `bundleIdentifier` 去重（AltGallery 优先）；剔除 9 条 `patreon.com/file` 会员历史版本；只合并 `apps`，不复制上游顶层字段；`tintColor` 去 `#`、`screenshots` 统一为 `screenshotURLs`。
- `oss-proxy.json`：由 `python build_oss_source.py --proxy` 生成，全部 GitHub 链接（raw / release / user-images）改走 `https://gh-proxy.com/`，独立 identifier / sourceURL，其余同 `oss.json`。
- 维护：`python build_oss_source.py`（生成 oss.json）、`--proxy`（生成 oss-proxy.json）、`--check [--out 文件]`（只校验）。
- 版权归各自开发者，遵循各自开源许可。

## 自动同步（2026-12-22 起，student → GitHub）

- 流程：student 上 `appstore-sync.timer`（每 6h）→ `appstore-sync.service` 生成 `/opt/appstore/appstore` 并给 `/repo.json` → **`OnSuccess=appstore-github.service`** 立即把 `/repo.json` 转成 6 个 `zhoumo*.json` 推到本分支并逐文件 purge jsDelivr；另有 `appstore-github.timer`（每 6h，`OnBootSec=8min`）兜底。无变化时不 commit。
- 脚本：`/opt/appstore/publish_github.py`（student）；生成逻辑 = `zhoumo2.json` 全量（id `.full`）、`zhoumo.json`/`repo.json` 仅最新版（id `store.zhoumo.appstore`）、三个 mini 取父文件前 30 条。
- 凭据：仓库 Deploy Key `student-appstore-sync`（write，仅本仓库）；克隆 `/opt/appstore/github-repo`（`core.sshCommand` 指向 `/root/.ssh/id_ed25519_appstore`）。
- 凭据评估（2026-12-22）：保留 Deploy Key。GitHub 官方《Managing deploy keys》把它列为服务器自动化部署的标准方式（可给写权限；只授权单个仓库）；缺点是不设过期、不按分支细分（实测写权限 Deploy Key 会绕过 ruleset）。要过期/更细可改 fine-grained PAT（仅本仓库 + Contents: Read and write + 有效期，需在网页创建）或 GitHub App。撤销：仓库 Settings → Deploy keys → `student-appstore-sync` → Remove。
- 日志 / 手动：`/var/log/appstore-github.log`；`systemctl start appstore-github.service`；查看 `systemctl list-timers appstore-github.timer appstore-sync.timer`。
- 停用：`systemctl disable --now appstore-github.timer` 并删 `/etc/systemd/system/appstore-sync.service.d/onsuccess.conf` 后 `systemctl daemon-reload`。

## 其它

- `zhoumo*.json` 是第三方源「周末的软件源」的镜像，内容与版权归原站及各自开发者所有。
- jsDelivr 缓存刷新：`https://purge.jsdelivr.net/gh/zhengxuanyu10-png/apkstart@appstore/<文件>`。

> AI生成