#requires -Version 5.1
<#
    Download the official Sogou Pinyin installer.

    The primary URL is the one published by the official download page at the
    time this project was built. Signed CDN URLs can expire, so the script also
    tries to scrape https://shurufa.sogou.com/windows for the current link.
#>
[CmdletBinding()]
param(
    [string]$Url = '',
    [Parameter(Mandatory = $true)][string]$OutFile,
    [int]$MinSizeMB = 150
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Write-Info([string]$Message) { Write-Host "[download] $Message" }

function Get-Downloader {
    $wc = New-Object System.Net.WebClient
    $wc.Headers.Add('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36')
    return $wc
}

function Get-OfficialUrl {
    $wc = Get-Downloader
    $html = $wc.DownloadString('https://shurufa.sogou.com/windows')
    $matches = [regex]::Matches($html, 'https://[^"''<>\s]+/sogou_pinyin_guanwang[0-9\.]+\.exe')
    if ($matches.Count -gt 0) { return $matches[0].Value }
    return $null
}

function Test-Installer([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) { return $false }
    $item = Get-Item -LiteralPath $Path
    if ($item.Length -lt ($MinSizeMB * 1MB)) {
        Write-Info "file too small: $($item.Length) bytes"
        return $false
    }
    try {
        $fs = [System.IO.File]::OpenRead($Path)
        $head = New-Object byte[] 2
        [void]$fs.Read($head, 0, 2)
        $fs.Close()
        if ($head[0] -ne 0x4D -or $head[1] -ne 0x5A) {
            Write-Info 'not a PE/MZ executable'
            return $false
        }
    } catch {
        Write-Info "PE check failed: $($_.Exception.Message)"
        return $false
    }
    try {
        $vi = $item.VersionInfo
        Write-Info "version: $($vi.FileVersion), size: $($item.Length)"
        if ($vi.FileVersion -and $vi.FileVersion -notlike '16.11*') {
            Write-Info "warning: expected 16.11.x, got $($vi.FileVersion)"
        }
    } catch { }
    return $true
}

$urls = @()
if (-not [string]::IsNullOrWhiteSpace($Url)) { $urls += $Url }
$urls += 'https://ime-sec.gtimg.com/202612121718/905026619088b769767b9b5a2215b946/pc/sogou_pinyin_guanwang16.11.exe'

$lastError = $null
foreach ($u in $urls) {
    try {
        Write-Info "trying: $u"
        $wc = Get-Downloader
        $wc.DownloadFile($u, $OutFile)
        if (Test-Installer $OutFile) {
            Write-Info 'download ok'
            exit 0
        }
    } catch {
        $lastError = $_.Exception.Message
        Write-Info "failed: $lastError"
    }
}

try {
    Write-Info 'trying official page fallback...'
    $fallback = Get-OfficialUrl
    if ($fallback) {
        Write-Info "fallback url: $fallback"
        $wc = Get-Downloader
        $wc.DownloadFile($fallback, $OutFile)
        if (Test-Installer $OutFile) {
            Write-Info 'download ok'
            exit 0
        }
    } else {
        Write-Info 'no 16.11 link found on official page'
    }
} catch {
    $lastError = $_.Exception.Message
    Write-Info "fallback failed: $lastError"
}

Write-Info "download failed: $lastError"
if (Test-Path -LiteralPath $OutFile) { Remove-Item -LiteralPath $OutFile -Force -ErrorAction SilentlyContinue }
exit 1
