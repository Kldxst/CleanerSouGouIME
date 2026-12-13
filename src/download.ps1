#requires -Version 5.1
<#
    Download and verify the official Sogou Pinyin installer.

    The primary URL is the one published by the official download page at the
    time this project was built. Signed CDN URLs can expire, so the script also
    tries to scrape https://shurufa.sogou.com/windows for the current link.
#>
[CmdletBinding()]
param(
    [string]$Url = '',
    [Parameter(Mandatory = $true)][string]$OutFile,
    [int]$MinSizeMB = 150,
    [switch]$VerifyOnly,
    [switch]$AllowCustomHost,
    [switch]$SkipSignatureCheck
)

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$script:AllowedDomains = @('sogou.com', 'gtimg.com', 'qq.com')
$script:DefaultCdnUrl = 'https://ime-sec.gtimg.com/202612121718/905026619088b769767b9b5a2215b946/pc/sogou_pinyin_guanwang16.11.exe'

function Write-Info([string]$Message) { Write-Host "[download] $Message" }

function Test-AllowedUrl {
    param([string]$TargetUrl, [switch]$RequireOfficialHost)
    if ([string]::IsNullOrWhiteSpace($TargetUrl)) { return $false }
    $uri = $null
    if (-not [System.Uri]::TryCreate($TargetUrl, [System.UriKind]::Absolute, [ref]$uri)) {
        Write-Info "invalid URL format: $TargetUrl"
        return $false
    }
    if ($uri.Scheme -ine 'https') {
        Write-Info "only https URLs are allowed: $TargetUrl"
        return $false
    }
    if ($RequireOfficialHost -or -not $AllowCustomHost) {
        $hostName = $uri.DnsSafeHost
        $matched = $false
        foreach ($domain in $script:AllowedDomains) {
            if ($hostName -ieq $domain -or $hostName.EndsWith('.' + $domain, [System.StringComparison]::OrdinalIgnoreCase)) {
                $matched = $true
                break
            }
        }
        if (-not $matched) {
            Write-Info "host not in official whitelist ($($script:AllowedDomains -join ', ')): $hostName"
            return $false
        }
    }
    return $true
}

function Get-Downloader {
    $wc = New-Object System.Net.WebClient
    $wc.Headers.Add('User-Agent', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36')
    return $wc
}

function Get-OfficialUrl {
    $wc = Get-Downloader
    try {
        $html = $wc.DownloadString('https://shurufa.sogou.com/windows')
        $matches = [regex]::Matches($html, 'https://[^"''<>\s]+/sogou_pinyin_guanwang[0-9\.]+\.exe')
        foreach ($m in $matches) {
            if (Test-AllowedUrl -TargetUrl $m.Value -RequireOfficialHost) {
                return $m.Value
            }
        }
        return $null
    } finally {
        $wc.Dispose()
    }
}

function Test-Installer([string]$Path) {
    if (-not (Test-Path -LiteralPath $Path)) {
        Write-Info "file not found: $Path"
        return $false
    }
    $item = Get-Item -LiteralPath $Path
    if ($item.Length -lt ($MinSizeMB * 1MB)) {
        Write-Info "file too small: $($item.Length) bytes (minimum $MinSizeMB MB)"
        return $false
    }
    $fs = $null
    try {
        $fs = [System.IO.File]::OpenRead($Path)
        $head = New-Object byte[] 2
        $read = $fs.Read($head, 0, 2)
        if ($read -lt 2 -or $head[0] -ne 0x4D -or $head[1] -ne 0x5A) {
            Write-Info 'not a PE/MZ executable'
            return $false
        }
    } catch {
        Write-Info "PE check failed: $($_.Exception.Message)"
        return $false
    } finally {
        if ($fs) { $fs.Dispose() }
    }

    if (-not $SkipSignatureCheck) {
        try {
            $sig = Get-AuthenticodeSignature -FilePath $Path
            if (-not $sig -or $sig.Status -ne [System.Management.Automation.SignatureStatus]::Valid) {
                $status = if ($sig) { $sig.Status } else { 'None' }
                Write-Info "Authenticode signature invalid: $status"
                return $false
            }
            $subject = if ($sig.SignerCertificate) { $sig.SignerCertificate.Subject } else { '' }
            if ($subject -notmatch '(?i)(Sogou|搜狗|Tencent|腾讯)') {
                Write-Info "unexpected Authenticode signer: $subject"
                return $false
            }
            Write-Info "signature ok: $subject"
        } catch {
            Write-Info "signature check failed: $($_.Exception.Message)"
            return $false
        }
    }

    try {
        $vi = $item.VersionInfo
        Write-Info "version: $($vi.FileVersion), size: $($item.Length)"
        if ($vi.FileVersion -and $vi.FileVersion -notlike '16.*') {
            Write-Info "warning: expected 16.x, got $($vi.FileVersion)"
        }
    } catch { }
    return $true
}

if ($VerifyOnly) {
    if (Test-Installer $OutFile) {
        Write-Info 'verify ok'
        exit 0
    }
    Write-Info 'verify failed'
    exit 1
}

$urls = New-Object System.Collections.Generic.List[string]
if (-not [string]::IsNullOrWhiteSpace($Url)) {
    if (-not (Test-AllowedUrl -TargetUrl $Url)) {
        Write-Info "rejected untrusted download URL: $Url"
        exit 1
    }
    $urls.Add($Url)
}
if (-not $urls.Contains($script:DefaultCdnUrl)) {
    $urls.Add($script:DefaultCdnUrl)
}

$lastError = $null
foreach ($u in $urls) {
    $wc = $null
    try {
        Write-Info "trying: $u"
        $wc = Get-Downloader
        $wc.DownloadFile($u, $OutFile)
        if (Test-Installer $OutFile) {
            Write-Info 'download ok'
            exit 0
        }
        $lastError = 'downloaded file failed verification'
        if (Test-Path -LiteralPath $OutFile) { Remove-Item -LiteralPath $OutFile -Force -ErrorAction SilentlyContinue }
    } catch {
        $lastError = $_.Exception.Message
        Write-Info "failed: $lastError"
    } finally {
        if ($wc) { $wc.Dispose() }
    }
}

$wc = $null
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
        $lastError = 'fallback file failed verification'
    } else {
        Write-Info 'no official installer link found on official page'
    }
} catch {
    $lastError = $_.Exception.Message
    Write-Info "fallback failed: $lastError"
} finally {
    if ($wc) { $wc.Dispose() }
}

Write-Info "download failed: $lastError"
if (Test-Path -LiteralPath $OutFile) { Remove-Item -LiteralPath $OutFile -Force -ErrorAction SilentlyContinue }
exit 1
