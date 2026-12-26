# run_all.ps1 — 环境自检 + 场景体检（骨架生成默认不覆盖已有工程）
#
# 用法：
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1                  # 环境自检 + 体检
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -ForceBootstrap  # 重建骨架（覆盖 .blend，先自动备份 .bak）
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -AuditOnly       # 只跑体检
#   powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1 -SkipEnv         # 跳过环境自检，只跑体检
#
# 坑（2026-12-18 实测）：本文件必须保存为「带 BOM 的 UTF-8」。Windows PowerShell 5.1 读无 BOM 的 UTF-8 会按 GBK 解码，
# 含中文的脚本会直接解析失败（run_all.ps1 0.5s 退出、ParserError: The string is missing the terminator）。

param(
    [string]$Blender = $env:BLENDER_EXE,
    [switch]$ForceBootstrap,
    [switch]$AuditOnly,
    [switch]$SkipEnv
)

$ErrorActionPreference = 'Continue'
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root
$Blend = Join-Path $Root 'longhua_school.blend'

if (-not $Blender) {
    $cands = @(
        (Get-Command blender -ErrorAction SilentlyContinue | Select-Object -First 1).Source,
        (Get-ChildItem 'C:\Program Files\Blender Foundation' -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Select-Object -First 1).FullName,
        (Get-ChildItem 'F:\SteamLibrary\steamapps\common\Blender' -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Select-Object -First 1).FullName,
        (Get-ChildItem 'C:\Program Files (x86)\Steam\steamapps\common\Blender' -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Select-Object -First 1).FullName,
        (Get-ChildItem "$env:LOCALAPPDATA\Programs" -Recurse -Filter blender.exe -ErrorAction SilentlyContinue | Select-Object -First 1).FullName
    ) | Where-Object { $_ }
    $Blender = $cands | Select-Object -First 1
}

if (-not $Blender -or -not (Test-Path $Blender)) {
    Write-Host '[FAIL] 未找到 blender.exe。请安装后设置 $env:BLENDER_EXE 指向它。' -ForegroundColor Red
    exit 1
}
Write-Host '[OK] Blender: ' $Blender

New-Item -ItemType Directory -Force -Path reports, tmp, render\preview, render\frames, render\final | Out-Null

if (-not $AuditOnly -and -not $SkipEnv) {
    Write-Host '[1/3] 环境检测与渲染链路验证 ...' -ForegroundColor Cyan
    & $Blender --background --python scripts\env_check.py -- --out reports\env_check.json --workdir tmp
    if ($LASTEXITCODE -ne 0) { Write-Host '[FAIL] env_check 退出码 ' $LASTEXITCODE -ForegroundColor Red; exit 1 }
} else {
    Write-Host '[1/3] 跳过环境检测' -ForegroundColor Yellow
}

if (-not $AuditOnly) {
    if ($ForceBootstrap -or -not (Test-Path $Blend)) {
        if (Test-Path $Blend) {
            Copy-Item $Blend ($Blend + '.bak') -Force
            Write-Host '[2/3] 已备份现有工程到 longhua_school.blend.bak' -ForegroundColor Yellow
        }
        Write-Host '[2/3] 生成工程骨架 ...' -ForegroundColor Cyan
        & $Blender --background --python scripts\scene_bootstrap.py -- --out longhua_school.blend --force
        if ($LASTEXITCODE -ne 0) { Write-Host '[FAIL] bootstrap 退出码 ' $LASTEXITCODE -ForegroundColor Red; exit 1 }
    } else {
        Write-Host '[2/3] 已有工程，跳过骨架生成（要覆盖请加 -ForceBootstrap）' -ForegroundColor Yellow
    }
} else {
    Write-Host '[2/3] 跳过骨架生成' -ForegroundColor Yellow
}

if (Test-Path $Blend) {
    Write-Host '[3/3] 场景体检 ...' -ForegroundColor Cyan
    & $Blender --background $Blend --python scripts\audit_scene.py -- --out reports\audit.json
    if ($LASTEXITCODE -ne 0) { Write-Host '[FAIL] audit 退出码 ' $LASTEXITCODE -ForegroundColor Red; exit 1 }
} else {
    Write-Host '[3/3] 没有 .blend，跳过体检' -ForegroundColor Yellow
}

Write-Host '[DONE] 报告目录: ' (Join-Path $Root 'reports') -ForegroundColor Green
