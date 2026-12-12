# 设计说明

## 1. 为什么采用“包装器 + 安装后清理”

官方安装包是 NSIS 3 固实压缩，包含 6119 条脚本指令、1 个安装段、大量 `SetupLib.dll` / `SetupLibNew.dll` 调用。直接反编译重打包存在三个问题：

1. 反编译脚本含 159 条 `Invalid` 指令，重新编译可能破坏栈平衡/安装流程；
2. IME/TSF 注册、服务创建、权限设置、旧版升级逻辑都在 `SetupLib` 里，重写风险高；
3. 任何改包都会破坏官方签名，且难以验证。

因此本项目采用**包装器**：

- 官方安装引擎负责它最擅长的部分：IME/TSF 注册、服务、卸载项、组件安装；
- 我们的安装器负责 UI、选择、安装后清理、默认值；
- 不改核心二进制，不碰 `SogouPY.ime` / `SogouTSF64.dll`。

代价是安装时会先落盘全部内容，再删除未选项；对 SSD 来说多写几百 MB，但换来可维护性与兼容性。

lite 版不内嵌官方安装包，安装前有两种来源：

1. **自动下载**：默认使用官方 CDN 直链；若签名 URL 过期，`download.ps1` 会抓取 `https://shurufa.sogou.com/windows` 中的 `sogou_pinyin_guanwang*.exe` 链接；
2. **本地选择**：用户选择已有安装包，校验存在性、体积 > 50 MB、PE `MZ` 头，并读取版本信息；不严格限制版本，非 16.11 仅提示。

下载完成后写入 `$PLUGINSDIR\sogou_setup.exe`，再交给官方安装引擎。

## 2. 选择 → 动作映射

### 2.1 可选组件（`.scpf`）

| NSIS Section | options key | 保留目录 | uid |
|---|---|---|---|
| 手写输入 | `KeepHandInput` | `Components\HandInput` | 1012 |
| 图片表情 | `KeepPicFace` | `Components\PicFace` | 1010 |
| Flash 皮肤引擎 | `KeepSogouFlash` | `Components\SogouFlash` | 1014 |
| 智能工具/汪仔 | `KeepIChat` | `Components\IChat` | 1036 |
| PDF/商业中心 | `KeepBizCenter` | `Components\biz_center` + `biz_pdf` | 1038/1039 |
| 游戏中心 | `KeepGameCenter` | `Components\game_center` | 1040 |
| 桌面宠物 | `KeepPet` | `Components\isgpet` | 1043 |
| 系统美化 | `KeepBeautify` | `Components\systembeautify` | 1049 |

清理逻辑：

- 若一个组件都未选：删除整个 `Components` 目录，删除 `HKLM\Software\SogouComponents`；
- 若有选中：先 `SogouComMgr.exe -disableallcom`，再对选中项 `-enablecom <uid>`，删除未选目录，保留 `ComponentConfig.ini`；
- 若 `SogouComMgr.exe` 不在（例如用户手动删过），只做目录删除，不报错。

### 2.2 可选功能/网络/推广

| options key | 删除内容 |
|---|---|
| `KeepTools`（默认 1） | 若为 0：删除 `SGTool.exe`、`SogouImeRepair.exe`、`Install64.exe`、`HWSignature.dll`、`ZipLib*.dll` |
| `KeepKaomoji` | `SGKaomoji.exe`、`SGKaomoji.cupf`、`kaomoji_sugg.bin` |
| `KeepScreenshot` | `screencapture.exe`、`screencapture.cupf` |
| `KeepSmartAssistant` | `SGSmartAssistant.exe`、`SGSpeechManage.dll`、`SGMiniBrowserHelperHost.dll`、`tab_sdk.dll`、`SogouToolkits*` |
| `KeepSkinBox` | `SGMyInput.exe`、`skin_recommend.cupf`、`skin_btn_tips.cupf`、`SkinPreview` |
| `KeepCloud` | `SogouCloud.exe`、`networkbase.dll`、`SGCurlHelper.dll` |
| `KeepAccount` | `userNetSchedule.exe`、`SGMyInput.exe` |
| `KeepSearch` | `SearchCand.dll`、`SearchCand64.dll`、`SearchCand*_ARM.dll` |
| `KeepUpdate` | `PinyinUp.exe`、`SGDownload.exe`、`shiply.dll`、`sogou_torrent.dll` |
| `KeepTelemetry` | `beacon_sdk*.dll`、`qimei*.dll`、`Sogoulog*.dll`、`crashrpt.exe`、`sgfeedbackhelper.exe`、`bugly\` |
| `KeepPromo` | `SGBizLauncher.exe`、`SGWebRender.exe`、`pandorabox.cupf`、`AppBox\`、`skin_recommend.cupf`、`skin_btn_tips.cupf` |

### 2.3 性能净化

| options key | 动作 |
|---|---|
| `CleanSystem`（默认 1） | 停止/删除 `SogouSvc`；删除 `SogouImeMgr` 计划任务；删除 9 条防火墙例外；删除 5 条 IE 提升策略；删除推广快捷方式；删除 `SogouExtension`/`ppup`/`store.user`/`ErrorReport`。**不删除** `SogouPyPreloader`（开机自启），该功能由“纯净设置”控制 |
| `NoARM`（默认 1） | 删除 `*_ARM.dll`、`*_ARM.exe`、`SearchCand*_ARM.dll` |

## 3. 纯净设置工具

安装器会在安装目录放置 `CleanerSouGouIMESettings.exe`，并在开始菜单创建“纯净设置”快捷方式。它提供：

- **开机自启**（默认开启）：写/删 `HKCU\...\Run\SogouPyPreloader`；
- 搜索候选、云输入、广告/推广、新闻推送、遥测开关；
- “打开输入法设置”（`SGTool.exe --appid=config`）；
- “默认输入法设置向导”（`SGWizard.exe --appid=wizard`）。

它只操作 HKCU，不需要管理员权限。开机自启不属于安装组件，安装时默认保留。

## 4. 默认值写入

安装完成后，cleaner 会写入以下 `HKCU\Software\SogouInput` DWORD：

```
EnableSearchSuggestion=0
EnableAdsDispatch=0
EnableImePop=0
EnableStatusSkinPop=0
EnablePetAutoRun=0
CandWangzaiSwitch=0
CandWangzaiIconSwitch=0
StatusPandoraSwitch=0
AutoChangeSkin=0
EnableAiPicComp=0
EnableCollect=0
ShowAuthTips=0
SendUserExperience=0
RunWizard=0
UpUseBT=0
EnableCloudInput=0
EnableCloudCandidate=0
```

以及 `HKCU\Software\SogouInput.ppup`：

```
NewsSwitch=0
NewsNewUser=0
NewsDisabledEx=1
```

这些键是 Sogou 16.11 运行期使用的开关名（来自 `SGTool.exe` 字符串）。不同小版本可能忽略未知键；写入未知键不会造成副作用。

## 5. 安全边界

`cleaner.ps1` 的 `Remove-PathSafe` 只允许删除 `$InstallDir` 下的路径；任何越界路径会记录 `SKIP outside install dir` 并跳过。注册表/快捷方式/防火墙操作只在 `CleanSystem=1` 且未传 `-SkipSystem` 时执行。

不做的事：

- 不替换、不 patch `SogouPY.ime`、`SogouTSF64.dll`、`UIPlugin.dll` 等核心文件；
- 不修改官方安装包的签名；
- 不写入 `HKLM` 的输入法注册表（由官方安装器完成）；
- 不卸载/禁用 Windows 自带输入法。

## 6. 测试模式

`build.ps1 -Test` 会编译一个 `RequestExecutionLevel user` 的测试版，内嵌一个假的 `fake_setup.exe`（只创建目录和占位文件），用于验证：

- 组件页/目录页/进度页流程；
- `options.ini` 生成；
- cleaner 调用与退出码；
- 默认删除/保留规则。

测试模式不会调用真实搜狗安装器、不会写服务/防火墙，只会在临时目录里操作文件（仍会写 HKCU 默认值，测试后请清理 `HKCU\Software\SogouInput*`）。

## 7. 已知限制

1. 官方安装器会先安装全部组件，再删除未选项；安装时间/磁盘写入不会减少。
2. 删除 `SGMyInput.exe` 后，部分账户/皮肤页面不可用；设置快捷方式会重指到 `SGTool.exe --appid=config`。
3. 删除 `SogouCloud.exe` 后，云候选/云词库/账户页不可用；本地输入不受影响。
4. 删除 `SogouSvc` 后，修复器/组件安装/提权相关功能可能不可用；需要时可取消“性能净化”。
5. 官方安装器升级会恢复被删文件；纯净版默认移除自动更新，升级需卸载后重装。
6. `SogouComMgr -disableallcom` / `-enablecom` 是内部 CLI，未公开文档；不同版本行为可能变化。删除目录仍是主要手段。
