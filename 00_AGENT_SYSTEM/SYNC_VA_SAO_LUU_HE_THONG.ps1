# -*- coding: utf-8 -*-
# ==============================================================================
# SYNC_VA_SAO_LUU_HE_THONG.ps1
# Muc dich: Dong goi Plugin phuxuan-finance-os + Global Skills + GEMINI.md
#           vao 00_AGENT_SYSTEM\sync_bundle de day len GitHub Private an toan.
# ==============================================================================

$ErrorActionPreference = "Stop"

$Root       = "C:\Users\QUOC TU\Documents\antigravity"
$BundleDir  = Join-Path $Root "00_AGENT_SYSTEM\sync_bundle"
$PluginSrc  = Join-Path $env:USERPROFILE ".gemini\config\plugins\phuxuan-finance-os"
$SkillsSrc  = Join-Path $env:USERPROFILE ".gemini\config\skills"
$GeminiMd   = Join-Path $env:USERPROFILE ".gemini\config\GEMINI.md"

Write-Host "=== DONG GOI BO NAO AI PHU XUAN VAO sync_bundle ===" -ForegroundColor Cyan

if (Test-Path $BundleDir) {
    Remove-Item $BundleDir -Recurse -Force
}
New-Item -ItemType Directory -Path (Join-Path $BundleDir "plugins\phuxuan-finance-os") -Force | Out-Null
New-Item -ItemType Directory -Path (Join-Path $BundleDir "skills") -Force | Out-Null

# 1. Copy plugin phuxuan-finance-os
if (Test-Path $PluginSrc) {
    Copy-Item -Path (Join-Path $PluginSrc "*") -Destination (Join-Path $BundleDir "plugins\phuxuan-finance-os") -Recurse -Force
    Write-Host "[OK] Da sao luu plugin: phuxuan-finance-os" -ForegroundColor Green
}

# 2. Copy global skills (chi cac skill tu tao cua anh)
$TargetSkills = @(
    "kiem-tra-hoan-thien-ket-qua",
    "chuyen-gia-chung-khoan-co-so-phai-sinh",
    "quy-chuan-font-chu-times-new-roman"
)
foreach ($sk in $TargetSkills) {
    $src = Join-Path $SkillsSrc $sk
    if (Test-Path $src) {
        $dst = Join-Path $BundleDir "skills\$sk"
        New-Item -ItemType Directory -Path $dst -Force | Out-Null
        Copy-Item -Path (Join-Path $src "*") -Destination $dst -Recurse -Force
        Write-Host "[OK] Da sao luu global skill: $sk" -ForegroundColor Green
    }
}

# 3. Copy global GEMINI.md (neu co)
if (Test-Path $GeminiMd) {
    Copy-Item -Path $GeminiMd -Destination (Join-Path $BundleDir "GEMINI.md") -Force
    Write-Host "[OK] Da sao luu quy tac toan cuc: GEMINI.md" -ForegroundColor Green
}

# 4. Don sach __pycache__ va *.pyc trong sync_bundle
Get-ChildItem $BundleDir -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue | Remove-Item -Recurse -Force
Get-ChildItem $BundleDir -Recurse -File -Filter "*.pyc" -ErrorAction SilentlyContinue | Remove-Item -Force

$FileCount = (Get-ChildItem $BundleDir -Recurse -File).Count
Write-Host "=== HOAN TAT! Tong so file trong sync_bundle: $FileCount ===" -ForegroundColor Cyan
