# LiveContainer 源

给 LiveContainer 用的 AltStore 格式源，和 INSAV、iPadn 官方源一个格式。加到 LiveContainer 的「源」里就能直接点安装 / 更新，不用再去 GitHub 翻。

## 分类源（推荐：三个链接，覆盖全部九个 App）

按类别分了三个源，加这三个就行，页面不长；以后加新 App 会按类别放进对应的源里。

| 分类 | 包含 | 源链接 |
| --- | --- | --- |
| 影音娱乐 | i短剧、PiliPlus、HentaiPark、GuoApp | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/yingyin-yule.json |
| 阅读听书 | 随身听书、知乎 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/yuedu-tingshu.json |
| 实用工具 | Cloudn、iPadn、Reloc | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/shiyong-gongju.json |

点下面链接直接在 LiveContainer 里添加：

- [添加 影音娱乐源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fyingyin-yule.json)
- [添加 阅读听书源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fyuedu-tingshu.json)
- [添加 实用工具源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fshiyong-gongju.json)

## 单个 App 源

每个 App 单独一个源链接，不想用分类源的可以只加这一个。

| App | 已装版本 | 源里最新 | 源链接 |
| --- | --- | --- | --- |
| Cloudn | 1.4.1 | 1.4.2 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/cloudn.json |
| i短剧 | 未装 | 1.0.4 (build 5) | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/iduanju.json |
| PiliPlus | 未装 | 2.2.1 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/piliplus.json |
| iPadn | 未装 | 2.3.5 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/ipadn.json |
| 知乎 | 未装 | 0.10.1 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/zhihu.json |
| Reloc | 未装 | 1.0.7 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/reloc.json |
| 随身听书 | 未装 | 5.8.1 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/ssts.json |
| HentaiPark | 0.15.4 | 0.15.5 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/hentaipark.json |
| GuoApp | 2.0.4 | 2.0.5 | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/guoapp.json |
| D2R Mobile | — | 2.3.7 (build 27.1) | https://raw.githubusercontent.com/thunderfireCN/livecontainer-sources/main/d2r-mobile.json |

点下面链接直接在 LiveContainer 里添加：

- [添加 Cloudn 源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fcloudn.json)
- [添加 i短剧源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fiduanju.json)
- [添加 PiliPlus 源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fpiliplus.json)
- [添加 iPadn 源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fipadn.json)
- [添加 知乎 源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fzhihu.json)
- [添加 Reloc 源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Freloc.json)
- [添加 随身听书源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fssts.json)
- [添加 HentaiPark 源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fhentaipark.json)
- [添加 GuoApp 源](livecontainer://source?url=https%3A%2F%2Fraw.githubusercontent.com%2FthunderfireCN%2Flivecontainer-sources%2Fmain%2Fguoapp.json)

手动加：LiveContainer → 源 → 点 `+` → 粘贴上面对应链接 → 确认。

## 注意

- **i短剧已加入**：上游只发预发布版，最新 1.0.4 build 5（2026-11-30）；包名 `com.local.STV`，最低 iOS 18.0；多源短剧 / 视频 / 漫画 / Telegram 聚合播放器，App 本身不托管任何内容。脚本对这家单独走预发布列表取带 `.ipa` 的最新版。
- **PiliPlus 已加入**：第三方哔哩哔哩客户端（Flutter 开源），最新 2.2.1（2026-11-14）；包名 `com.example.piliplus`，最低 iOS 15.0。
- **iPadn 已加入**：上游每版发两个 IPA（标准版 + lite 版），本源只跟标准版；最新 2.3.5（2026-11-23）；包名 `app.local.iPadn`，最低 iOS 16.0；请用小号 Apple ID 登录，不要用主号。
- **知乎 已加入**：上游官方也有自己的源，这个是仓库里的镜像，副标题跟统一格式；最新 0.10.1（2026-11-25）；包名 `com.huamurui.ZhihuMinusMinus`，最低 iOS 16.4。
- **Reloc 已加入**：最新 1.0.7（2026-11-29）；包名 `dev.reloc.ios`，最低 iOS 16.0；使用前需先配对设备，并保持回环开启。
- **随身听书已加入**：聚合听书工具，支持自定义源；最新 5.8.1（2026-11-25）；包名 `com.wang.ssts`，最低 iOS 15.0；上游仓库里没有图标文件，图标是从 IPA 里提取的，放在本仓库 `icons/ssts.png`。
- **HentaiPark 已加入**：多站点漫画、图集、视频、小说与游戏聚合客户端；最新 0.15.5（2026-11-29）；包名 `com.hentaipark.hentaiPark`，最低 iOS 15.0；上游原名 drdon1234/Hentai-Park，现为 twobirdsfly/Hentai-Park；每版都发未签名 IPA（ios-arm64-unsigned），是真机包。
- **GuoApp 已加入**：Flutter 多端独立影视应用；最新 2.0.5（2026-11-30）；包名 `com.yingshib.xg`，最低 iOS 15.1；上游每版都发未签名 IPA（ios-unsigned），是真机包。
- **D2R Mobile 已加入**：直接给 SideStore 用的单源，不进 LiveContainer 分类源；最新 2.3.7 build 27.1（2026-12-03）；包名 `org.d2rmobile.app`，最低 iOS 26.0；上游每版发标准版和 `-ios18` 版两个 IPA，本源只跟 iOS 26+ 标准版。
- Cloudn 最低 iOS 17.0，i短剧最低 iOS 18.0，PiliPlus 最低 iOS 15.0，iPadn 最低 iOS 16.0，知乎最低 iOS 16.4，Reloc 最低 iOS 16.0，随身听书最低 iOS 15.0，HentaiPark 最低 iOS 15.0，GuoApp 最低 iOS 15.1。

## 自动更新

每天北京时间 11:00 由 GitHub Actions 自动跑 `scripts/update_sources.py`：查十家上游仓库的最新 release，下载 IPA 核对真实包名 / 版本 / 构建号，有新版就更新对应的源文件并提交；三个分类源也由同一脚本从单源文件合并生成，跟着一起更新。出新版后在 LiveContainer / SideStore 里刷新一下源就能看到，不用再去 GitHub 翻。
