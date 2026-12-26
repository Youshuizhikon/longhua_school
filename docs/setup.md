# setup.md · 环境配置与执行顺序（已配置完成 2026-12-18）

# setup.md · 环境配置与执行顺序

## 0. 本机实测基线（2026-12-18）
| 项 | 值 |
|---|---|
| GPU | NVIDIA GeForce RTX 4060 Laptop，8 GB 显存，驱动 616.64 |
| 内存 | 16 GB，24 逻辑核 |
| 磁盘 | C: 57.2GB / D: 50.8GB / E: 21GB / F: 36.9GB 空闲 |
| Python | 3.12.7（py 3.12.5） |
| winget | 1.30.320 |
| Blender | **5.3.1**（Steam 版），路径 `F:\SteamLibrary\steamapps\common\Blender\blender.exe` |
| 渲染后端 | **OPTIX**（RTX 4060 Laptop GPU，CUDA 备选），GPU 加速可用 |
| Blender MCP | 未配置；用 `blender --background --python` 等效驱动 |
| 单帧基准 | EEVEE 6.2s / Cycles 8.97s / Workbench 1.46s（960x540，64 采样，测试场景） |

## 1. 安装 Blender（官方源不可达，走镜像）
官方 `download.blender.org` 在本网络返回 403 / Cloudflare 拦截，winget 直接安装会失败。可用镜像（已实测 200）：
- 清华：`https://mirrors.tuna.tsinghua.edu.cn/blender/release/Blender4.5/`
- 南大：`https://mirror.nju.edu.cn/blender/release/Blender4.5/`
- 阿里：`https://mirrors.aliyun.com/blender/release/Blender4.5/`

```powershell
$dst = 'F:\codexworkspace\longhua_school\blender_install'
New-Item -ItemType Directory -Force -Path $dst | Out-Null
$u = 'https://mirrors.tuna.tsinghua.edu.cn/blender/release/Blender4.5/blender-4.5.10-windows-x64.msi'
$f = Join-Path $dst 'blender-4.5.10-windows-x64.msi'
$ProgressPreference = 'SilentlyContinue'
Invoke-WebRequest -Uri $u -OutFile $f -UseBasicParsing
Get-FileHash $f -Algorithm SHA256

# 静默安装（需要管理员）
Start-Process msiexec.exe -ArgumentList '/i', $f, '/qn', '/norestart' -Wait
```

## 2. 把 blender 加入 PATH
```powershell
$bl = (Get-ChildItem 'C:\Program Files\Blender Foundation' -Recurse -Filter blender.exe | Select-Object -First 1).DirectoryName
[Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path','User') + ';' + $bl, 'User')
blender --version
```
所有脚本也可用绝对路径调用，不依赖 PATH。

## 3. 一键环境自检 + 骨架生成
```powershell
cd F:\codexworkspace\longhua_school
powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1
```
或手动分步：
```powershell
blender --background --python scripts\env_check.py -- --out reports\env_check.json --workdir tmp
blender --background --python scripts\scene_bootstrap.py -- --out longhua_school.blend
blender --background longhua_school.blend --python scripts\audit_scene.py -- --out reports\audit.json
```

### 重点看两件事
1. `reports/env_check.json` 里 `cycles.backend` 是否为 **OPTIX**（是则 GPU 加速，渲染速度差一个量级）；
2. `renders` 里 EEVEE 与 Cycles 的**单帧秒数** —— 这是后面算工期、设预算的唯一依据。

## 4. 目录约定
```
longhua_school/
├── longhua_school.blend      主工程（骨架阶段只含集合/预设/占位地面）
├── AGENTS.md                 智能体规则
├── docs/                     PLAN.md / setup.md / photo_brief.md(.csv) / shotlist.md
├── scripts/                  env_check / audit_scene / scene_bootstrap / prototype_teaching / run_all.ps1
├── assets/
│   ├── refs/                 参考图 + INDEX.csv（来源台账）
│   ├── models/  materials/  hdr/
├── reports/                  env_check.json / audit.json
├── render/preview/ frames/ final/
└── tmp/                      临时产物（测试渲染、中间文件）
```

## 5. 等你说「开始做工程」再进入的步骤
- 资料采集：实拍照片进 `assets/refs/`，逐张登记 `INDEX.csv`
- 总平面草图：按卫星图标出建筑轮廓与道路
- 建模顺序：M01 场地 → M02/M03/M04 建筑原型 → M05 宿舍 → M06 风雨操场 → M09 门楼与围墙 → M10 植被实例化 → M12 灯光相机（M07 螺旋连廊已于 2026-12-19 取消）
- 每阶段跑一次 `audit_scene.py`，并出六视角截图作为阶段成果

---

## 6. 已完成的配置（2026-12-18 实测）

| 检查项 | 结果 |
|---|---|
| Blender 可执行文件 | `F:\SteamLibrary\steamapps\common\Blender\blender.exe`（5.3.1） |
| 渲染链路 | ✅ 建场景 → 保存 → 渲染 全通 |
| GPU 加速 | ✅ Cycles = OPTIX / RTX 4060 Laptop GPU |
| 引擎可用性 | EEVEE(5.x 标识为 BLENDER_EEVEE) / CYCLES / WORKBENCH |
| 工程骨架 | ✅ `longhua_school.blend` 已生成（9 个集合、4 相机、3 灯光、8 材质、占位地面，**无任何模型**） |
| 体检脚本 | ✅ `reports/audit.json`：0 warnings，88 KB，加载 0.01s |

### 实测基线（用于后续估算工期）
- Workbench 960x540：**1.5 s/帧** → 预览 1440 帧约 36 分钟
- EEVEE 960x540：**6.2 s/帧**；1080p 预计约 25 s/帧 → 全片约 10 小时（可接受，建议分批）
- Cycles 960x540 64 采样：**9.0 s/帧**（简单测试场景）；真实校园场景会显著变慢，仅用于关键帧

### 两条环境注意事项
1. **内存余量偏低**：检测时 16GB 内存仅剩 3.5GB 可用。正式渲染前请关闭占内存的程序（浏览器多标签、IDE 等），否则 EEVEE 会因内存不足失败或卡死。
2. **磁盘紧张**：F: 仅剩 36.5GB，C: 57GB。1440 帧 1080p PNG 约需 3-6GB，EXR 需 50GB 以上。渲染帧请放 `render/frames/` 并**分批清理**；不要把工程和缓存放 C:。

### 一键复检（换环境或清理后随时可跑）
```powershell
cd F:\codexworkspace\longhua_school
powershell -ExecutionPolicy Bypass -File scripts\run_all.ps1
```

### 遗留物
`F:\codexworkspace\longhua_school\blender_install\blender-4.5.10-windows-x64.msi`（343 MB）是从清华镜像下载的安装包，本机最终使用的是 Steam 版，该文件可自行删除。
