# -*- coding: utf-8 -*-
# ==============================================================================
# AUTO_PULL_GITHUB.ps1
# Muc dich: Tu dong keo cac thay doi moi tu GitHub (Cloud PhuXuan-Cloud-247)
#           ve DUNG cac thu muc project tren Desktop (C:\Users\QUOC TU\Documents\antigravity).
# An toan:  Chi pull khi origin/main co commit moi; dung --rebase --autostash
#           de khong bao gio lam mat file dang sua do tren Desktop.
# ==============================================================================

$ErrorActionPreference = "Continue"

$Root    = "C:\Users\QUOC TU\Documents\antigravity"
$LogFile = Join-Path $Root "00_AGENT_SYSTEM\auto_pull.log"

function Write-Log($msg) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    Add-Content -Path $LogFile -Value "[$ts] $msg" -Encoding UTF8
}

# Giu file log gon (< 500 dong)
if ((Test-Path $LogFile) -and ((Get-Item $LogFile).Length -gt 200KB)) {
    Get-Content $LogFile -Tail 100 | Set-Content $LogFile -Encoding UTF8
}

Set-Location $Root

# 1. Fetch im lang (bo qua neu mat mang)
$fetchOut = git fetch origin main 2>&1
if ($LASTEXITCODE -ne 0) {
    Write-Log "SKIP (khong ket noi duoc GitHub): $fetchOut"
    exit 0
}

$localHead  = (git rev-parse HEAD 2>$null).Trim()
$remoteHead = (git rev-parse origin/main 2>$null).Trim()

if (-not $localHead -or -not $remoteHead) {
    Write-Log "SKIP (khong doc duoc HEAD)"
    exit 0
}

if ($localHead -eq $remoteHead) {
    # Da dong bo 100%, khong can lam gi
    exit 0
}

# Kiem tra xem remote co commit moi ma local chua co khong
$behind = (git rev-list --count "HEAD..origin/main" 2>$null).Trim()
if ([int]$behind -le 0) {
    # Local dang di truoc remote (chua push), khong pull de tranh xung dot
    exit 0
}

Write-Log "PHAT HIEN $behind commit moi tren Cloud/GitHub ($localHead -> $remoteHead). Dang keo ve Desktop..."

# Kiem tra xem sync_bundle co thay doi khong
$changedFiles = git diff --name-only "$localHead..$remoteHead" 2>$null
$bundleChanged = $changedFiles | Where-Object { $_ -like "00_AGENT_SYSTEM/sync_bundle/*" }

# 2. Keo an toan voi --rebase --autostash
$pullOut = git pull --rebase --autostash origin main 2>&1
if ($LASTEXITCODE -eq 0) {
    $newHead = (git rev-parse --short HEAD 2>$null).Trim()
    Write-Log "[OK] Da keo thanh cong ve Desktop (HEAD=$newHead). Files cap nhat: $($changedFiles.Count)"

    # 3. Neu Cloud co cap nhat plugin/skills trong sync_bundle -> tu khoi phuc vao .gemini
    if ($bundleChanged) {
        Write-Log "Phat hien cap nhat trong sync_bundle -> Chay RESTORE_TRAM_CHU.ps1..."
        powershell -ExecutionPolicy Bypass -File (Join-Path $Root "00_AGENT_SYSTEM\RESTORE_TRAM_CHU.ps1") | Out-Null
        Write-Log "[OK] Da dong bo lai plugin/skills ve Desktop."
    }
} else {
    Write-Log "[CANH BAO] Pull gap xung dot, dang huy rebase de bao toan file tren Desktop: $pullOut"
    git rebase --abort 2>$null | Out-Null
}
