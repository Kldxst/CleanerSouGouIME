#requires -Version 5.1
<#
.SYNOPSIS
    Build CleanerSouGouIME installers.

.DESCRIPTION
    Default: build the lite wrapper (about 100 KB). The user selects the
    official Sogou installer at runtime.

    -Full: embed the official installer into the wrapper (about 225 MB).
    The resulting full installer is for personal use only and must not be
    redistributed.

.EXAMPLE
    .\build.ps1
    .\build.ps1 -Full -OriginalInstaller ..\sogou_pinyin_guanwang16.11.exe
#>
[CmdletBinding()]
param(
    [string]$OriginalInstaller = '',
    [switch]$Full,
    [switch]$Test,
    [string]$TestSetup = '',
    [string]$NsisPath = '',
    [string]$OutputDir = 'dist'
)

$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot

function Ensure-Utf8Bom {
    param([string]$Path)
    if (-not (Test-Path -LiteralPath $Path)) { return }
    $bytes = [System.IO.File]::ReadAllBytes($Path)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) { return }
    $new = New-Object byte[] ($bytes.Length + 3)
    $new[0] = 0xEF; $new[1] = 0xBB; $new[2] = 0xBF
    [Array]::Copy($bytes, 0, $new, 3, $bytes.Length)
    [System.IO.File]::WriteAllBytes($Path, $new)
}

Ensure-Utf8Bom (Join-Path $root 'src\installer.nsi')
Ensure-Utf8Bom (Join-Path $root 'src\settings.nsi')
Ensure-Utf8Bom (Join-Path $root 'src\uninstall.nsi')
Ensure-Utf8Bom (Join-Path $root 'src\cleaner.ps1')
Ensure-Utf8Bom (Join-Path $root 'src\download.ps1')
Ensure-Utf8Bom (Join-Path $root 'src\uninstall.ps1')

Push-Location $root
try {
    if ([string]::IsNullOrWhiteSpace($NsisPath)) {
        $candidates = @(
            (Join-Path ${env:ProgramFiles(x86)} 'NSIS\makensis.exe'),
            (Join-Path $env:ProgramFiles 'NSIS\makensis.exe'),
            'C:\Program Files (x86)\NSIS\makensis.exe'
        )
        foreach ($c in $candidates) {
            if ($c -and (Test-Path -LiteralPath $c)) { $NsisPath = $c; break }
        }
    }
    if (-not $NsisPath -or -not (Test-Path -LiteralPath $NsisPath)) {
        throw 'makensis.exe not found. Install NSIS 3.x or pass -NsisPath.'
    }

    if ([System.IO.Path]::IsPathRooted($OutputDir)) {
        $outDirFull = [System.IO.Path]::GetFullPath($OutputDir)
    }
    else {
        $outDirFull = [System.IO.Path]::GetFullPath((Join-Path $root $OutputDir))
    }
    if (-not (Test-Path -LiteralPath $outDirFull)) {
        New-Item -ItemType Directory -Path $outDirFull -Force | Out-Null
    }

    # Build the standalone settings tool first; the main installer embeds it.
    $settingsOut = Join-Path $outDirFull 'CleanerSouGouIMESettings.exe'
    Write-Host "Building settings tool: $settingsOut"
    & $NsisPath /V2 "/DOUTPUT_FILE=$settingsOut" (Join-Path $root 'src\settings.nsi')
    if ($LASTEXITCODE -ne 0) { throw "settings build failed with code $LASTEXITCODE" }

    $uninstallOut = Join-Path $outDirFull 'CleanerSouGouIME-uninstall.exe'
    Write-Host "Building uninstaller: $uninstallOut"
    & $NsisPath /V2 "/DOUTPUT_FILE=$uninstallOut" (Join-Path $root 'src\uninstall.nsi')
    if ($LASTEXITCODE -ne 0) { throw "uninstaller build failed with code $LASTEXITCODE" }

    $defines = @("/DDIST_DIR=$outDirFull")
    if ($Test) {
        if ([string]::IsNullOrWhiteSpace($TestSetup)) {
            $TestSetup = Join-Path $root 'test\fake_setup.exe'
        }
        if (-not (Test-Path -LiteralPath $TestSetup)) {
            throw "Test setup not found: $TestSetup. Build test\fake_setup.nsi first."
        }
        $defines += '/DTEST_MODE'
        $defines += "/DTEST_SETUP=$([System.IO.Path]::GetFullPath($TestSetup))"
        $outFile = Join-Path $outDirFull 'CleanerSouGouIME-test.exe'
    }
    elseif ($Full) {
        if ([string]::IsNullOrWhiteSpace($OriginalInstaller)) {
            throw 'Full build requires -OriginalInstaller <path to sogou_pinyin_guanwang16.11.exe>.'
        }
        if (-not (Test-Path -LiteralPath $OriginalInstaller)) {
            throw "Original installer not found: $OriginalInstaller"
        }
        $defines += '/DEMBED_ORIGINAL'
        $defines += "/DORIGINAL_INSTALLER=$([System.IO.Path]::GetFullPath($OriginalInstaller))"
        $outFile = Join-Path $outDirFull 'CleanerSouGouIME-full.exe'
    }
    else {
        $outFile = Join-Path $outDirFull 'CleanerSouGouIME-lite.exe'
    }

    $defines += "/DOUTPUT_FILE=$outFile"
    $script = Join-Path $root 'src\installer.nsi'

    Write-Host "NSIS: $NsisPath"
    Write-Host "Output: $outFile"
    & $NsisPath /V3 @defines $script
    if ($LASTEXITCODE -ne 0) { throw "makensis exited with code $LASTEXITCODE" }

    if (-not (Test-Path -LiteralPath $outFile)) { throw "Build did not produce $outFile" }
    $size = (Get-Item -LiteralPath $outFile).Length
    Write-Host ("Built {0} ({1:N0} bytes)" -f $outFile, $size)
}
finally {
    Pop-Location
}
