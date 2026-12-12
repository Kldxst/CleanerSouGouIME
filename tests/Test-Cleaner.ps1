#requires -Version 5.1
<#
    Lightweight regression test for cleaner.ps1.

    It creates a fake install directory, runs the cleaner in DryRun + SkipSystem
    mode, and checks the deletion log. No registry/service/firewall changes.
#>
[CmdletBinding()]
param(
    [string]$CleanerPath = ''
)

$ErrorActionPreference = 'Stop'
$scriptDir = $PSScriptRoot
if ([string]::IsNullOrWhiteSpace($scriptDir)) { $scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path }
if ([string]::IsNullOrWhiteSpace($CleanerPath)) { $CleanerPath = Join-Path $scriptDir '..\src\cleaner.ps1' }
$cleaner = [System.IO.Path]::GetFullPath($CleanerPath)
if (-not (Test-Path -LiteralPath $cleaner)) { throw "cleaner not found: $cleaner" }

$root = Join-Path $env:TEMP ('CleanerSouGouIMETest-' + [guid]::NewGuid().ToString('N'))
$install = Join-Path $root 'install'
$options = Join-Path $root 'options.ini'
New-Item -ItemType Directory -Force -Path $install | Out-Null

function New-Dummy([string]$Rel) {
    $p = Join-Path $install $Rel
    $dir = Split-Path -Parent $p
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Force -Path $dir | Out-Null }
    Set-Content -LiteralPath $p -Value 'dummy' -Encoding ASCII
}

# Core files (must NOT be deleted).
foreach ($f in @(
    '16.11.0.6387\Resource.dll',
    '16.11.0.6387\ImeFunc.dll',
    '16.11.0.6387\UIPlugin.dll',
    '16.11.0.6387\sgim_gd_bigram.bin',
    '16.11.0.6387\SGTool.exe',
    '16.11.0.6387\SGWizard.exe',
    '16.11.0.6387\SGMyInput.exe',
    '16.11.0.6387\SogouImeRepair.exe',
    '16.11.0.6387\SogouImeBroker.exe',
    'SogouExe\SogouSvc.exe'
)) { New-Dummy $f }

# Optional files (default must be deleted).
foreach ($f in @(
    '16.11.0.6387\SogouCloud.exe',
    '16.11.0.6387\SearchCand.dll',
    '16.11.0.6387\PinyinUp.exe',
    '16.11.0.6387\SGBizLauncher.exe',
    '16.11.0.6387\beacon_sdk.dll',
    '16.11.0.6387\AppBox\sa_pandora_list.ini',
    'Components\HandInput\HandInput.dll',
    'Components\PicFace\PicFace.dll'
)) { New-Dummy $f }
New-Dummy 'Components\SogouComMgr.exe'

@'
[options]
Core=1
KeepSmart=1
KeepTools=1
NoComponentAutoUpdate=1
CleanSystem=0
NoARM=1
'@ | Set-Content -LiteralPath $options -Encoding ASCII

$output = & powershell.exe -NoProfile -ExecutionPolicy Bypass -File $cleaner -InstallDir $install -OptionsFile $options -DryRun -SkipSystem 2>&1
$exit = $LASTEXITCODE
$text = ($output | Out-String)

$fail = @()
if ($exit -ne 0) { $fail += "exit code $exit" }
foreach ($needle in @('SogouCloud.exe', 'SearchCand.dll', 'PinyinUp.exe', 'SGBizLauncher.exe', 'beacon_sdk.dll', 'AppBox', 'Components')) {
    if ($text -notmatch [regex]::Escape($needle)) { $fail += "expected deletion not logged: $needle" }
}
foreach ($needle in @('Resource.dll', 'ImeFunc.dll', 'UIPlugin.dll', 'sgim_gd_bigram.bin', 'SGTool.exe', 'SGWizard.exe', 'SGMyInput.exe', 'SogouImeRepair.exe', 'SogouImeBroker.exe', 'SogouSvc.exe')) {
    if ($text -match ('DRY remove:.*' + [regex]::Escape($needle))) { $fail += "core file was marked for deletion: $needle" }
}

Remove-Item -LiteralPath $root -Recurse -Force -ErrorAction SilentlyContinue

if ($fail.Count -gt 0) {
    Write-Host 'TEST FAILED:'
    $fail | ForEach-Object { Write-Host " - $_" }
    exit 1
}
Write-Host 'TEST PASSED: default preset deletes optional files, keeps core/tools/wizard.'
exit 0
