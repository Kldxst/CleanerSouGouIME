# 模块与文件对照表

> 基于搜狗输入法 16.11.0.6387 安装包静态分析。其他 16.x 版本布局可能不同；cleaner 只删除下列可选列表中的文件，核心文件不会被匹配。

## 1. 9 个 `.scpf` 组件包

| 组件 | uid | 目录 | 默认 | 主要文件 |
|---|---:|---|---|---|
| PicFace 图片表情 | 1010 | `Components\PicFace` | 关 | `PicFace.dll/64`、`SGPicFaceTool.exe`、`PicfaceDefault.cupf` |
| HandInput 手写输入 | 1012 | `Components\HandInput` | 关 | `handinput.exe`、`singleEngine.dll`、`overlapEngine.dll`、手写语言模型 |
| SogouFlash Flash 皮肤引擎 | 1014 | `Components\SogouFlash` | 关 | `SogouFlash.exe`、`SogouFlashDll*.dll`、`ziplib*.dll` |
| IChat 智能工具 | 1036 | `Components\IChat` | 关 | `SOGOUSmartAssistant.exe`、`launcher_server.exe`、`QMFileSearchCore.dll` |
| biz_center 商业中心/PDF | 1038 | `Components\biz_center` | 关 | `biz_helper.exe`、`biz_notify.exe`、`biz_shellext*.dll`、`pdfsdk.exe`、5 个 `.msix` |
| biz_pdf PDF 组件 | 1039 | `Components\biz_pdf` | 关 | `biz_pdf.dll` |
| game_center 游戏中心 | 1040 | `Components\game_center` | 关 | `game_center.dll`、`SogouPlayLauncher.exe` |
| isgpet 桌面宠物 | 1043 | `Components\isgpet` | 关 | `isgpet.exe`、`d3d_ex.zip` |
| systembeautify 系统美化 | 1049 | `Components\systembeautify` | 关 | `SystemBeautify.exe`、`launcher_server.exe` |

## 2. 主目录可选模块

| 分组 | 文件 | 默认 | 说明 |
|---|---|---|---|
| 工具/设置 | `SGTool.exe` | **保留** | 设置、托盘、组件入口 |
| 工具/设置 | `SGWizard.exe` | **保留** | 默认输入法设置向导 |
| 工具/设置 | `SGMyInput.exe` | **保留** | 原生属性设置页（`-page=confignormal`） |
| 工具/设置 | `SogouImeRepair.exe` | **保留** | 修复器 |
| 工具/设置 | `Install64.exe`、`HWSignature.dll`、`ZipLib*.dll` | **保留** | IME 注册/校验/解压 |
| 颜文字 | `SGKaomoji.exe`、`SGKaomoji.cupf`、`kaomoji_sugg.bin` | 关 | 颜文字面板 |
| 截图 | `screencapture.exe`、`screencapture.cupf` | 关 | 屏幕截图 |
| 语音/OCR/工具箱 | `SGSmartAssistant.exe`、`SGSpeechManage.dll`、`SogouToolkits*` | 关 | 工具箱、语音、OCR；`SGMiniBrowserHelperHost.dll`/`tab_sdk.dll` 保留给原生设置页 |
| 皮肤推荐资源 | `skin_recommend.cupf`、`skin_btn_tips.cupf` | 保留 | 随原生设置页保留；勾选“删除原生 UI”时才删除 |
| 云输入 | `SogouCloud.exe`、`networkbase.dll`、`SGCurlHelper.dll` | 关 | 云候选、云词库、CEF 页面 |
| 账户同步 | `userNetSchedule.exe` | 关 | 账户同步调度；`SGMyInput.exe` 保留给设置页 |
| 搜索候选 | `SearchCand.dll`、`SearchCand64.dll`、`SearchCand*_ARM.dll` | 关 | 候选中的联网搜索推荐 |
| 自动更新 | `PinyinUp.exe`、`SGDownload.exe`、`shiply.dll`、`sogou_torrent.dll` | 关 | 自动升级、P2P、Shiply 热更新 |
| 遥测/反馈 | `beacon_sdk*.dll`、`qimei*.dll`、`Sogoulog*.dll`、`crashrpt.exe`、`sgfeedbackhelper.exe`、`bugly\` | 关 | 埋点、设备指纹、日志、崩溃反馈 |
| 广告/推广 | `SGBizLauncher.exe`、`SGWebRender.exe`、`pandorabox.cupf`、`AppBox\`、`skin_recommend.cupf`、`skin_btn_tips.cupf` | 关 | 商业推广、应用盒子、皮肤推荐 |
| ARM 冗余 | `*_ARM.dll`、`*_ARM.exe` | 关（删除） | ARM64 专用；x64 可删 |

## 3. 核心保留（cleaner 不会删除）

- IME/TSF：`SogouPY.ime`、`SogouPY64.ime`、`SogouTSF.ime`、`SogouTSF64.dll`、`SogouTSF.dll`、`SogouImeBroker.exe`、`SogouWin10Setup.exe`
- 保活：`SogouSvc` 服务、`SogouImeMgr` 计划任务、`SogouPyPreloader`、`ImeGuardCom`、`SgImeGuard`
- 界面：`Resource.dll`、`ImeFunc.dll`、`UIPlugin.dll`
- 词库/模型：`sgim_*.bin`、`model.legacy.xnet`
- 皮肤/配置：`Default.cupf`、`Config.cupf`、`Skin.dat`、`SkinDark.dat`、`TrendySkin*.dat`、`punctures.ini`、`MoHuYin.ini`、`Correction.ini`、`Fuzzy.dat`
- 启动/安装：`SogouExe\SogouExe.exe`、`SogouExe\SogouSvc.exe`、`SogouExe\HWSignatureEx.dll`、`Install64.exe`、`Install_ARM.exe`（非 ARM 删除）
- 卸载：`Uninstall\Uninstall.exe` 及卸载注册表项

## 4. 系统集成清理（`CleanSystem=1`）

| 项目 | 动作 |
|---|---|
| `SogouSvc` 服务（`Sogou Pinyin Service`） | **保留**；被置为停止时尝试启动 |
| `SogouImeMgr` 计划任务 | **保留**（输入法保活/管理器） |
| `ImeGuardCom`、`SgImeGuard` | **保留**（输入法守护） |
| 9 个 exe 的防火墙例外 | 按程序路径删除（不含保活进程规则） |
| 5 个 IE 低权限提升策略 GUID | 删除注册表项 |
| 桌面 `搜狗皮肤盒子.lnk` | 删除 |
| 开始菜单 `链接\`、`皮肤盒子.lnk` | 删除 |
| `SogouExtension`、`SogouInput.ppup`、`SogouInput.store.user`、`SogouInput\ErrorReport` | 删除 |
| `SogouPyPreloader` 开机自启 | **保留**，由“纯净设置”开关 |
| 设置/设置向导/输入法管理器/修复器快捷方式 | **保留** |

## 5. 原生 UI / 扩展自动下载

- 原生设置页 `SGMyInput.exe` 默认保留；可选勾选“删除原生设置/个人中心 UI”后删除，并把“设置”快捷方式指向 `CleanerSouGouIME 纯净设置`。
- 默认删除皮肤盒子/推广快捷方式、`AppBox`、`SGBizLauncher`、`SGWebRender`、`pandorabox.cupf`，并关闭广告/弹窗/状态栏推荐。
- `NoComponentAutoUpdate=1`（默认）时删除 `Components\SogouComMgr.exe`、`ComponentConfig.ini`、`SuggList*.ini`、`SogouComponents` 注册表、`ProgramData/AppData` 组件缓存和 `%TEMP%\*.scpf`，阻止扩展被自动下载回来。
- 不修改已签名二进制内部的按钮/标签页；UI 只做入口/资源/开关层面的精简。

## 6. 默认写入值

```
HKCU\Software\SogouInput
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

HKCU\Software\SogouInput.ppup
  NewsSwitch=0
  NewsNewUser=0
  NewsDisabledEx=1
```
