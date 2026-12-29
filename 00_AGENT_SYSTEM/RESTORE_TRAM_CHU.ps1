# -*- coding: utf-8 -*-
# ==============================================================================
# RESTORE_TRAM_CHU.ps1
# Muc dich: Khi cai dat Mini PC / Windows VPS (Buoc 2) hoac may tinh moi,
#           chay script nay 1 lan de khoi phuc toan bo Plugin phuxuan-finance-os,
#           3 Global Skills va GEMINI.md vao %USERPROFILE%\.gemini\.
# ==============================================================================

$ErrorActionPreference = "Stop"

$ScriptDir  = Split-Path -Parent $MyInvocation.MyCommand.Path
$BundleDir  = Join-Path $ScriptDir "sync_bundle"
$PluginDst  = Join-Path $env:USERPROFILE ".gemini\config\plugins\phuxuan-finance-os"
$SkillsDst  = Join-Path $env:USERPROFILE ".gemini\config\skills"
$GeminiDst  = Join-Path $env:USERPROFILE ".gemini\config\GEMINI.md"

if (-not (Test-Path $BundleDir)) {
    Write-Error "Khong tim thay thu muc sync_bundle tai: $BundleDir"
    exit 1
}

Write-Host "=== KHOI PHUC BO NAO AI PHU XUAN LEN MAY TRAM CHU ===" -ForegroundColor Cyan

# 1. Restore plugin phuxuan-finance-os
$PluginSrc = Join-Path $BundleDir "plugins\phuxuan-finance-os"
if (Test-Path $PluginSrc) {
    New-Item -ItemType Directory -Path $PluginDst -Force | Out-Null
    Copy-Item -Path (Join-Path $PluginSrc "*") -Destination $PluginDst -Recurse -Force
    Write-Host "[OK] Da khoi phuc plugin phuxuan-finance-os -> $PluginDst" -ForegroundColor Green
}

# 2. Restore global skills
$SkillsSrc = Join-Path $BundleDir "skills"
if (Test-Path $SkillsSrc) {
    New-Item -ItemType Directory -Path $SkillsDst -Force | Out-Null
    Get-ChildItem $SkillsSrc -Directory | ForEach-Object {
        $dst = Join-Path $SkillsDst $_.Name
        New-Item -ItemType Directory -Path $dst -Force | Out-Null
        Copy-Item -Path (Join-Path $_.FullName "*") -Destination $dst -Recurse -Force
        Write-Host "[OK] Da khoi phuc skill: $($_.Name)" -ForegroundColor Green
    }
}

# 3. Restore GEMINI.md
$GeminiSrc = Join-Path $BundleDir "GEMINI.md"
if (Test-Path $GeminiSrc) {
    New-Item -ItemType Directory -Path (Split-Path -Parent $GeminiDst) -Force | Out-Null
    Copy-Item -Path $GeminiSrc -Destination $GeminiDst -Force
    Write-Host "[OK] Da khoi phuc GEMINI.md -> $GeminiDst" -ForegroundColor Green
}

Write-Host "`n=== HOAN TAT! Hay mo lai Antigravity App de nap plugin phuxuan-finance-os ===" -ForegroundColor Cyan
