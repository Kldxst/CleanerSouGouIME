Unicode true
SetCompressor /SOLID zlib

!include "nsDialogs.nsh"
!include "LogicLib.nsh"

Name "CleanerSouGouIME 设置"
Caption "CleanerSouGouIME 设置"
BrandingText "CleanerSouGouIME 设置 · 非官方工具"
OutFile "${OUTPUT_FILE}"
RequestExecutionLevel user
XPStyle on
Icon "assets\app.ico"

VIProductVersion "1.0.0.0"
VIAddVersionKey /LANG=2052 "ProductName" "CleanerSouGouIME 设置"
VIAddVersionKey /LANG=2052 "FileDescription" "搜狗输入法纯净设置"
VIAddVersionKey /LANG=2052 "CompanyName" "CleanerSouGouIME contributors"
VIAddVersionKey /LANG=2052 "LegalCopyright" "MIT License"
VIAddVersionKey /LANG=2052 "FileVersion" "1.0.0"

Page custom SettingsPage SettingsPageLeave

Var InstallDir
Var StartupCheck
Var SearchCheck
Var CloudCheck
Var AdsCheck
Var NewsCheck
Var TelemetryCheck
Var Dialog
Var OpenSettingsBtn
Var OpenWizardBtn

Section "-"
SectionEnd

Function .onInit
  ReadRegStr $InstallDir HKLM "Software\SogouInput" ""
  ${If} $InstallDir == ""
    StrCpy $InstallDir "$EXEDIR"
  ${EndIf}
FunctionEnd

Function SettingsPage
  nsDialogs::Create 1018
  Pop $Dialog
  ${If} $Dialog == error
    Abort
  ${EndIf}

  ${NSD_CreateLabel} 0 0 100% 14u "CleanerSouGouIME 设置"
  Pop $0
  SetCtlColors $0 0x1F4E78 transparent

  ${NSD_CreateLabel} 0 18u 100% 26u "这些设置只影响当前用户（HKCU），可随时修改。$\r$\n安装目录：$InstallDir"
  Pop $0

  ${NSD_CreateCheckbox} 0 52u 100% 12u "开机自启（推荐）：登录 Windows 时预加载搜狗输入法"
  Pop $StartupCheck
  ${NSD_CreateCheckbox} 0 68u 100% 12u "搜索候选：候选中显示联网搜索推荐"
  Pop $SearchCheck
  ${NSD_CreateCheckbox} 0 84u 100% 12u "云输入 / 云候选：使用搜狗云计算候选"
  Pop $CloudCheck
  ${NSD_CreateCheckbox} 0 100u 100% 12u "广告 / 推广 / 皮肤推荐"
  Pop $AdsCheck
  ${NSD_CreateCheckbox} 0 116u 100% 12u "新闻 / 热点推送"
  Pop $NewsCheck
  ${NSD_CreateCheckbox} 0 132u 100% 12u "遥测 / 用户体验改进计划"
  Pop $TelemetryCheck

  ; Initial states.
  ReadRegStr $0 HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "SogouPyPreloader"
  ${If} $0 != ""
    ${NSD_SetState} $StartupCheck ${BST_CHECKED}
  ${EndIf}

  ReadRegDWORD $0 HKCU "Software\SogouInput" "EnableSearchSuggestion"
  ${If} $0 == 1
    ${NSD_SetState} $SearchCheck ${BST_CHECKED}
  ${EndIf}

  ReadRegDWORD $0 HKCU "Software\SogouInput" "EnableCloudInput"
  ${If} $0 == 1
    ${NSD_SetState} $CloudCheck ${BST_CHECKED}
  ${EndIf}

  ReadRegDWORD $0 HKCU "Software\SogouInput" "EnableAdsDispatch"
  ${If} $0 == 1
    ${NSD_SetState} $AdsCheck ${BST_CHECKED}
  ${EndIf}

  ReadRegDWORD $0 HKCU "Software\SogouInput.ppup" "NewsSwitch"
  ${If} $0 == 1
    ${NSD_SetState} $NewsCheck ${BST_CHECKED}
  ${EndIf}

  ReadRegDWORD $0 HKCU "Software\SogouInput" "SendUserExperience"
  ${If} $0 == 1
    ${NSD_SetState} $TelemetryCheck ${BST_CHECKED}
  ${EndIf}

  ${NSD_CreateButton} 0 162u 48% 14u "打开输入法设置"
  Pop $OpenSettingsBtn
  ${NSD_OnClick} $OpenSettingsBtn OnOpenSettings

  ${NSD_CreateButton} 52% 162u 48% 14u "默认输入法设置向导"
  Pop $OpenWizardBtn
  ${NSD_OnClick} $OpenWizardBtn OnOpenWizard

  ${NSD_CreateLabel} 0 186u 100% 18u "提示：点击“下一步”保存并退出；卸载请使用开始菜单“搜狗输入法 → 卸载”。"
  Pop $0

  nsDialogs::Show
FunctionEnd

Function OnOpenSettings
  ${IfNot} ${FileExists} "$InstallDir\SogouExe\SogouExe.exe"
    MessageBox MB_ICONEXCLAMATION "找不到 SogouExe.exe：$InstallDir\SogouExe"
    Return
  ${EndIf}
  ${IfNot} ${FileExists} "$InstallDir\16.11.0.6387\SGMyInput.exe"
    MessageBox MB_ICONEXCLAMATION "找不到 SGMyInput.exe：$InstallDir\16.11.0.6387"
    Return
  ${EndIf}
  Exec '"$InstallDir\SogouExe\SogouExe.exe" "$InstallDir\16.11.0.6387\SGMyInput.exe" -page=confignormal'
FunctionEnd

Function OnOpenWizard
  ${IfNot} ${FileExists} "$InstallDir\SogouExe\SogouExe.exe"
    MessageBox MB_ICONEXCLAMATION "找不到 SogouExe.exe：$InstallDir\SogouExe"
    Return
  ${EndIf}
  ${IfNot} ${FileExists} "$InstallDir\16.11.0.6387\SGWizard.exe"
    MessageBox MB_ICONEXCLAMATION "找不到 SGWizard.exe：$InstallDir\16.11.0.6387"
    Return
  ${EndIf}
  Exec '"$InstallDir\SogouExe\SogouExe.exe" "$InstallDir\16.11.0.6387\SGWizard.exe" --appid=wizard'
FunctionEnd

Function SettingsPageLeave
  ; 开机自启
  ${NSD_GetState} $StartupCheck $0
  ${If} $0 == ${BST_CHECKED}
    WriteRegStr HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "SogouPyPreloader" '"$InstallDir\16.11.0.6387\SGTool.exe" --appid=preloader'
  ${Else}
    DeleteRegValue HKCU "Software\Microsoft\Windows\CurrentVersion\Run" "SogouPyPreloader"
  ${EndIf}

  ${NSD_GetState} $SearchCheck $0
  ${If} $0 == ${BST_CHECKED}
    WriteRegDWORD HKCU "Software\SogouInput" "EnableSearchSuggestion" 1
  ${Else}
    WriteRegDWORD HKCU "Software\SogouInput" "EnableSearchSuggestion" 0
  ${EndIf}

  ${NSD_GetState} $CloudCheck $0
  ${If} $0 == ${BST_CHECKED}
    WriteRegDWORD HKCU "Software\SogouInput" "EnableCloudInput" 1
    WriteRegDWORD HKCU "Software\SogouInput" "EnableCloudCandidate" 1
  ${Else}
    WriteRegDWORD HKCU "Software\SogouInput" "EnableCloudInput" 0
    WriteRegDWORD HKCU "Software\SogouInput" "EnableCloudCandidate" 0
  ${EndIf}

  ${NSD_GetState} $AdsCheck $0
  ${If} $0 == ${BST_CHECKED}
    WriteRegDWORD HKCU "Software\SogouInput" "EnableAdsDispatch" 1
  ${Else}
    WriteRegDWORD HKCU "Software\SogouInput" "EnableAdsDispatch" 0
  ${EndIf}

  ${NSD_GetState} $NewsCheck $0
  ${If} $0 == ${BST_CHECKED}
    WriteRegDWORD HKCU "Software\SogouInput.ppup" "NewsSwitch" 1
  ${Else}
    WriteRegDWORD HKCU "Software\SogouInput.ppup" "NewsSwitch" 0
  ${EndIf}

  ${NSD_GetState} $TelemetryCheck $0
  ${If} $0 == ${BST_CHECKED}
    WriteRegDWORD HKCU "Software\SogouInput" "SendUserExperience" 1
  ${Else}
    WriteRegDWORD HKCU "Software\SogouInput" "SendUserExperience" 0
  ${EndIf}

  Quit
FunctionEnd
