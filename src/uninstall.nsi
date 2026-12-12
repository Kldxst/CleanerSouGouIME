Unicode true
SetCompressor /SOLID zlib

!include "LogicLib.nsh"

Name "CleanerSouGouIME 卸载"
Caption "CleanerSouGouIME 卸载"
BrandingText "CleanerSouGouIME 卸载 · 非官方工具"
OutFile "${OUTPUT_FILE}"
RequestExecutionLevel admin
XPStyle on
Icon "assets\app.ico"

VIProductVersion "1.0.0.0"
VIAddVersionKey /LANG=2052 "ProductName" "CleanerSouGouIME 卸载"
VIAddVersionKey /LANG=2052 "FileDescription" "搜狗输入法纯净版卸载器"
VIAddVersionKey /LANG=2052 "CompanyName" "CleanerSouGouIME contributors"
VIAddVersionKey /LANG=2052 "LegalCopyright" "AGPL-3.0-or-later"
VIAddVersionKey /LANG=2052 "FileVersion" "1.0.0"

Page instfiles

Section "Main"
  SetOutPath "$PLUGINSDIR"
  File /oname=uninstall.ps1 "uninstall.ps1"

  DetailPrint "正在卸载搜狗输入法..."
  DetailPrint "安装目录：$INSTDIR"
  nsExec::ExecToLog 'powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$PLUGINSDIR\uninstall.ps1" -InstallDir "$INSTDIR"'
  Pop $0
  ${If} $0 != 0
    MessageBox MB_ICONEXCLAMATION|MB_OK "卸载完成，但返回代码 $0。$\r$\n部分文件可能被占用，已计划重启后删除；请重启后再检查。$\r$\n$\r$\n日志：$TEMP\CleanerSouGouIME-uninstall.log"
  ${Else}
    MessageBox MB_OK|MB_ICONINFORMATION "搜狗输入法已卸载。$\r$\n$\r$\n建议重启一次以完成 IME 注册清理和锁定文件删除。"
  ${EndIf}
SectionEnd

Function .onInit
  ReadRegStr $INSTDIR HKLM "Software\SogouInput" ""
  ${If} $INSTDIR == ""
    ReadRegStr $INSTDIR HKLM "Software\WOW6432Node\SogouInput" ""
  ${EndIf}
  ${If} $INSTDIR == ""
    StrCpy $INSTDIR "$EXEDIR"
  ${EndIf}

  IfSilent +2
  MessageBox MB_YESNO|MB_ICONEXCLAMATION "确定要卸载搜狗输入法吗？$\r$\n$\r$\n安装目录：$INSTDIR$\r$\n$\r$\n将先尝试官方卸载程序，然后清理残留文件、服务、注册表和 IME 注册。" IDYES +2
  Abort
FunctionEnd
