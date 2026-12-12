#requires -Version 5.1
<#
    CleanerSouGouIME force uninstaller.

    Tries the official Sogou uninstaller first (if present), then removes any
    remaining files, services, registry keys, shortcuts and IME registration.
    This is a fallback for installations where the official Uninstall.exe was
    removed or is broken by aggressive cleanup.
#>
[CmdletBinding()]
param(
    [string]$InstallDir = '',
    [switch]$RemoveUserData,
    [switch]$DryRun
)

$ErrorActionPreference = 'Continue'
$script:LogPath = Join-Path $env:TEMP 'CleanerSouGouIME-uninstall.log'
$script:ErrorCount = 0
$script:NeedsReboot = $false
$script:NativeReady = $false

function Write-Log {
    param([string]$Message)
    $line = '[{0}] {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $Message
    Write-Host $line
    try { Add-Content -LiteralPath $script:LogPath -Value $line -Encoding UTF8 -ErrorAction SilentlyContinue } catch { }
}

function Initialize-Native {
    if ($script:NativeReady) { return }
    try {
        Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class CleanerUninstallNative {
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    public static extern bool MoveFileEx(string lpExistingFileName, string lpNewFileName, int dwFlags);
}
"@ -ErrorAction Stop
        $script:NativeReady = $true
    } catch { $script:NativeReady = $false }
}

function Schedule-Delete([string]$Path) {
    if ($DryRun) { Write-Log "DRY schedule delete: $Path"; return $true }
    Initialize-Native
    if (-not $script:NativeReady) { return $false }
    try {
        if ([CleanerUninstallNative]::MoveFileEx($Path, $null, 0x4)) {
            $script:NeedsReboot = $true
            Write-Log "scheduled delete on reboot: $Path"
            return $true
        }
    } catch { }
    return $false
}

function Remove-File([string]$Path) {
    if ($DryRun) { if (Test-Path -LiteralPath $Path) { Write-Log "DRY remove file: $Path" }; return }
    if (-not (Test-Path -LiteralPath $Path)) { return }
    for ($i = 1; $i -le 4; $i++) {
        try {
            Remove-Item -LiteralPath $Path -Force -ErrorAction Stop
            Write-Log "removed: $Path"
            return
        } catch {
            Start-Sleep -Milliseconds 300
        }
    }
    if (-not (Schedule-Delete $Path)) {
        $script:ErrorCount++
        Write-Log "ERROR remove: $Path"
    }
}

function Remove-Tree([string]$Path) {
    if ([string]::IsNullOrWhiteSpace($Path)) { return }
    if ($DryRun) { if (Test-Path -LiteralPath $Path) { Write-Log "DRY remove tree: $Path" }; return }
    if (-not (Test-Path -LiteralPath $Path)) { return }
    $item = Get-Item -LiteralPath $Path -Force -ErrorAction SilentlyContinue
    if (-not $item) { return }
    if (-not $item.PSIsContainer) { Remove-File $Path; return }

    Get-ChildItem -LiteralPath $Path -Recurse -Force -File -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | ForEach-Object { Remove-File $_.FullName }
    Get-ChildItem -LiteralPath $Path -Recurse -Force -Directory -ErrorAction SilentlyContinue |
        Sort-Object FullName -Descending | ForEach-Object {
            try { Remove-Item -LiteralPath $_.FullName -Force -ErrorAction Stop }
            catch { [void](Schedule-Delete $_.FullName) }
        }
    try {
        Remove-Item -LiteralPath $Path -Force -ErrorAction Stop
        Write-Log "removed: $Path"
    } catch {
        [void](Schedule-Delete $Path)
    }
}

function Remove-RegKey([string]$Path) {
    if ($DryRun) { if (Test-Path -LiteralPath $Path) { Write-Log "DRY remove registry: $Path" }; return }
    if (Test-Path -LiteralPath $Path) {
        try {
            Remove-Item -LiteralPath $Path -Recurse -Force -ErrorAction Stop
            Write-Log "removed registry: $Path"
        } catch {
            $script:ErrorCount++
            Write-Log "ERROR registry: $Path : $($_.Exception.Message)"
        }
    }
}

function Remove-RegValue([string]$Path, [string]$Name) {
    if ($DryRun) { Write-Log "DRY remove value: $Path\$Name"; return }
    if (-not (Test-Path -LiteralPath $Path)) { return }
    try {
        Remove-ItemProperty -LiteralPath $Path -Name $Name -Force -ErrorAction SilentlyContinue
        Write-Log "removed value: $Path\$Name"
    } catch { }
}

function Stop-Sogou {
    if ($DryRun) { Write-Log 'DRY stop Sogou service/processes'; return }
    $names = @(
        'SogouCloud', 'SGTool', 'SGMyInput', 'SogouImeBroker', 'SOGOUSmartAssistant',
        'SogouPY', 'SogouExe', 'SogouSvc', 'SGDownload', 'PinyinUp', 'SGBizLauncher',
        'SGWebRender', 'screencapture', 'SGKaomoji', 'userNetSchedule', 'SogouComMgr',
        'SogouImeRepair', 'crashrpt', 'sgfeedbackhelper', 'launcher_server',
        'biz_helper', 'biz_notify', 'pdfsdk', 'game_center', 'isgpet',
        'SystemBeautify', 'IChat'
    )
    for ($round = 1; $round -le 3; $round++) {
        $found = $false
        foreach ($name in $names) {
            Get-Process -Name $name -ErrorAction SilentlyContinue | ForEach-Object {
                $found = $true
                try { & taskkill.exe /F /T /PID $_.Id 2>$null | Out-Null } catch { }
            }
        }
        if (-not $found) { break }
        Start-Sleep -Milliseconds 500
    }
    & sc.exe stop SogouSvc 2>$null | Out-Null
    Start-Sleep -Milliseconds 500
    & sc.exe delete SogouSvc 2>$null | Out-Null
}

# Resolve install directory from registry if not supplied.
if ([string]::IsNullOrWhiteSpace($InstallDir)) {
    $InstallDir = (Get-ItemProperty 'HKLM:\Software\SogouInput' -ErrorAction SilentlyContinue).'(default)'
    if ([string]::IsNullOrWhiteSpace($InstallDir)) {
        $InstallDir = (Get-ItemProperty 'HKLM:\Software\WOW6432Node\SogouInput' -ErrorAction SilentlyContinue).'(default)'
    }
}
if ([string]::IsNullOrWhiteSpace($InstallDir)) { $InstallDir = $PSScriptRoot }
$InstallDir = [System.IO.Path]::GetFullPath($InstallDir).TrimEnd('\')
if ($InstallDir -match '^[A-Za-z]:\\?$' -or $InstallDir -ieq $env:WINDIR.TrimEnd('\')) {
    Write-Log "Refusing unsafe install directory: $InstallDir"
    exit 3
}
Write-Log "CleanerSouGouIME uninstall starting. InstallDir=$InstallDir"

Stop-Sogou

# Prefer the official uninstaller so IME/TSF registration is removed properly.
$official = Join-Path $InstallDir '16.11.0.6387\Uninstall\Uninstall.exe'
if (Test-Path -LiteralPath $official) {
    Write-Log "official uninstaller present: $official"
    if ($DryRun) {
        Write-Log 'DRY run official uninstaller'
    } else {
    try {
        $p = Start-Process -FilePath $official -ArgumentList '/S' -PassThru -ErrorAction Stop
        if (-not $p.WaitForExit(120000)) {
            Write-Log 'official uninstaller timed out; killing it'
            try { $p.Kill() } catch { }
        } else {
            Write-Log "official uninstaller exit code: $($p.ExitCode)"
        }
    } catch {
        Write-Log "official uninstaller failed: $($_.Exception.Message)"
    }
    }
} else {
    Write-Log 'official uninstaller not found; using force cleanup.'
}

Stop-Sogou
Remove-Tree $InstallDir

# Application registry (both 32/64-bit views).
$keys = @(
    'HKLM:\Software\SogouInput',
    'HKLM:\Software\WOW6432Node\SogouInput',
    'HKLM:\Software\SogouComponents',
    'HKLM:\Software\WOW6432Node\SogouComponents',
    'HKLM:\Software\SogouExtension',
    'HKLM:\Software\WOW6432Node\SogouExtension',
    'HKCU:\Software\SogouInput',
    'HKCU:\Software\SogouInput.ppup',
    'HKCU:\Software\SogouInput.store.user',
    'HKLM:\Software\Microsoft\Windows\CurrentVersion\Uninstall\Sogou Input',
    'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Sogou Input'
)
foreach ($k in $keys) { Remove-RegKey $k }

# IME keyboard layouts that point at SogouPY.ime / SogouTSF.
$kl = 'HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts'
Get-ChildItem -LiteralPath $kl -ErrorAction SilentlyContinue | ForEach-Object {
    $ime = (Get-ItemProperty -LiteralPath $_.PSPath -ErrorAction SilentlyContinue).'Ime File'
    if ($ime -and $ime -match 'Sogou') {
        Remove-RegKey $_.PSPath
    }
}

# IME binaries copied to System32/SysWOW64 by the official installer.
foreach ($dir in @($env:WINDIR + '\System32', $env:WINDIR + '\SysWOW64')) {
    foreach ($f in @('SogouPY.ime', 'SogouTSF.ime', 'SogouTSF64.dll', 'SogouImeBroker.exe')) {
        Remove-File (Join-Path $dir $f)
    }
}

# Run values / shortcuts.
$run = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run'
foreach ($v in @('SogouPyPreloader', 'SogouCloud', 'ImeGuardCom', 'SgImeGuard', 'OlympicExpress')) {
    Remove-RegValue $run $v
}
$desktop = [Environment]::GetFolderPath('Desktop')
foreach ($n in @('搜狗皮肤盒子.lnk', '搜狗输入法修复器.lnk')) {
    Remove-File (Join-Path $desktop $n)
}
foreach ($start in @(
    (Join-Path $env:ProgramData 'Microsoft\Windows\Start Menu\Programs\搜狗输入法'),
    (Join-Path $env:APPDATA 'Microsoft\Windows\Start Menu\Programs\搜狗输入法')
)) { Remove-Tree $start }

# Firewall rules tied to the install directory.
$dirs = @($InstallDir, (Join-Path $InstallDir '16.11.0.6387'), (Join-Path $InstallDir 'SogouExe'))
foreach ($d in $dirs) {
    if (Test-Path -LiteralPath $d) {
        & netsh.exe advfirewall firewall delete rule name=all program="$d\SGTool.exe" 2>$null | Out-Null
        & netsh.exe advfirewall firewall delete rule name=all program="$d\SogouCloud.exe" 2>$null | Out-Null
        & netsh.exe advfirewall firewall delete rule name=all program="$d\PinyinUp.exe" 2>$null | Out-Null
    }
}
try {
    Get-NetFirewallRule -Group 'CleanerSouGouIME' -ErrorAction SilentlyContinue | Remove-NetFirewallRule -ErrorAction SilentlyContinue
} catch { }
foreach ($rule in @(
    'CleanerSouGouIME Block SGTool.exe',
    'CleanerSouGouIME Block SogouImeBroker.exe',
    'CleanerSouGouIME Block SogouExe.exe',
    'CleanerSouGouIME Block SogouSvc.exe',
    'CleanerSouGouIME Block SogouComMgr.exe',
    'CleanerSouGouIME Block SogouCloud.exe',
    'CleanerSouGouIME Block PinyinUp.exe',
    'CleanerSouGouIME Block SGDownload.exe'
)) {
    & netsh.exe advfirewall firewall delete rule name="$rule" 2>$null | Out-Null
}

if ($RemoveUserData) {
    foreach ($p in @(
        (Join-Path $env:APPDATA 'SogouInput'),
        (Join-Path $env:LOCALAPPDATA 'SogouInput'),
        (Join-Path $env:ProgramData 'SogouInput')
    )) { Remove-Tree $p }
} else {
    Write-Log 'user dictionaries/settings kept (pass -RemoveUserData to delete them).'
}

if ($script:NeedsReboot) { Write-Log 'Some files were scheduled for deletion on reboot. Please reboot.' }
if ($script:ErrorCount -gt 0) {
    Write-Log "Uninstall finished with $($script:ErrorCount) error(s)."
    exit 2
}
Write-Log 'Uninstall finished successfully.'
exit 0
