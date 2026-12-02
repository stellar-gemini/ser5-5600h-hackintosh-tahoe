# 微信收藏花屏与「关于本机」排障

本次复测使用零刻 SER5、Ryzen 5 5600H、Renoir/Cezanne Vega 核显和 macOS Tahoe 26.7.3 (25G342)。系统从内置 OpenCore 1.0.9 RELEASE 启动。本文的两个故障分别有各自的日志证据。

| 问题 | 当前结果 |
| --- | --- |
| 微信 4.2.1 打开收藏时卡死和花屏 | `0.8.10` 和 `0.9.0` 均有 GPU 重置报告。后来在验证模式、普通启动及整机重启后均正常，暂未再复现，根因未定位到具体渲染命令。 |
| 「关于本机」和系统设置「关于」打不开 | 已将 `revcpu=0` 写入内置 EFI 并重启验证。只停用 RestrictEvents 的 CPU 名称替换。 |

## 微信收藏的 GPU 故障

### 复现与定位

1. HDMI 和 DP 都报告过收藏窗口卡死与花屏。先用 `kmutil showloaded` 核实实际加载的 NootedRed，再按复现时间检查系统 `.gpuRestart` 和内核日志。
2. 将内置 EFI 的 NootedRed 从正式版 `0.8.10` 换成 `0.9.0` Nightly 的 RELEASE 构建。重启后核对驱动 UUID 和官方二进制相同，系统继续显示 Metal 3 和 1 GB 显存。
3. `0.9.0` 用 DP 测试时，在约 71 秒内新增 8 份 `.gpuRestart`。8 份都记录 `Restart Channel: 13 GFX`，首笔未完成的提交来自 `WeChatAppEx Helper (GPU)`，`SubmitContext = Metal`。`0.8.10` 的对照资料也指向 GFX 和同一个微信辅助进程。
4. 首份报告还记录了匹配该提交的 `VMID`、`R/W = RD` 和 `Memory Client ID = 8 (TCP)`，对应 GPU 虚拟内存的着色器读取。内核记录 `FenceNotRetired`、一次整颗 GPU 重置和后续引擎重置。该读取故障没有在每一份报告中重复出现，现有数据无法确定具体的着色器或资源，也无法确认与上游的双源混合问题相同。[AMDGPU 故障字段说明](https://docs.kernel.org/gpu/amdgpu/debugging.html) · [NootedRed 上游 #158](https://github.com/ChefKissInc/NootedRed/issues/158)

### Metal 着色器验证和对照

完全退出微信后，用一个终端标签页先抓取日志。以下命令在桌面生成本地日志。开始前先保存工作，测试曾触发整屏卡死。

```sh
log stream --style compact --level debug --predicate '
(process BEGINSWITH[c] "WeChat" AND
 (subsystem CONTAINS[c] "metal" OR eventMessage CONTAINS[c] "shader" OR eventMessage CONTAINS[c] "validation"))
OR
(process == "kernel" AND
 (eventMessage CONTAINS[c] "GPU Hang" OR eventMessage CONTAINS[c] "GPU Reset"))
' | tee "$HOME/Desktop/WeChat-Metal.log"
```

在另一个标签页用 `open --env` 仅为本次启动启用验证。等待微信界面出现，然后在同一标签页检查 GPU 子进程收到的参数。

```sh
open -a /Applications/WeChat.app \
  --env MTL_SHADER_VALIDATION=1 \
  --env MTL_SHADER_VALIDATION_ABORT_ON_FAULT=1

gpu_pid=$(ps -axo pid=,comm= | awk '/WeChatAppEx Helper \(GPU\)$/ { print $1; exit }')
if [ -n "$gpu_pid" ]; then
  ps -Eww -p "$gpu_pid" -o command= | grep -o 'MTL_SHADER_VALIDATION=1'
else
  echo '微信 GPU 子进程还未启动'
fi
```

参数到达 GPU 子进程后，打开同一个收藏窗口。测试结束后到第一个标签页按 `Ctrl+C`。退出微信，从 Dock 启动即可恢复普通模式。之前只向微信主进程传递 `--disable-gpu` 的尝试没有证明 GPU 辅助进程停用了硬件加速，未纳入对照结论。[Apple Metal Shader Validation](https://developer.apple.com/documentation/xcode/validating-your-apps-metal-shader-usage)

这台机器在验证模式下打开收藏正常，日志无着色器验证错误或新增 `.gpuRestart`。退出微信后普通启动正常，整机重启后普通启动也正常。最后一次确认 GPU 子进程没有验证参数，驱动仍是同一份 `0.9.0`。同一驱动文件在首次 DP 复现时已经加载，因此本次记录仅能确认故障暂未复现。

### 版本核对与快速读取报告

```sh
kmutil showloaded | grep -i NootedRed
ls -lt /Library/Logs/DiagnosticReports/*.gpuRestart 2>/dev/null | head
```

内置 AirportItlwm 方案的 `0.9.0` 可从官方 `Artifacts.zip` 取得。解开其中的 `NootedRed-0.9.0-RELEASE.zip`，用 `manifests/AirportItlwm-files.json` 核对整个 kext 的文件哈希。Nightly 地址会随项目构建更新，哈希不同时视为另一个构建。itlwm 备用方案沿用已归档的 `0.8.10`。[官方 Nightly](https://git.chefkiss.dev/api/packages/AppleHax/generic/NootedRed/nightly/Artifacts.zip) · [0.8.10 正式版](https://git.chefkiss.dev/AppleHax/NootedRed/releases/tag/v0.8.10)

## 「关于本机」的 CPU 名称补丁故障

### 复现、归因与修复

1. 「关于本机」打开时启动 `System Information`，随后进程崩溃。系统设置的 `AboutExtension` 同样崩溃。两个报告都显示 `EXC_BAD_ACCESS (SIGBUS)` 和 `FS pagein error: 94 Bad message`，栈经过 `AppleSystemInfo` 的 `ASI_CopyCurrentRAMDescriptionWithType`，故障地址映射到 `AppleSystemInfo + 0x4246`。
2. APFS 记录 `os.dmgs1` 中偏移 `277446656` 的 16 KB 压缩数据读入后哈希不匹配。Preboot 在线文件系统验证通过，SSD 的 SMART 报告为 Verified。随后只读提取 `dyld_shared_cache_x86_64h` 的对应块，计算的 SHA‑256 完全等于 APFS 期望值。离线模拟 RestrictEvents 将 `6-Core Intel Core i5` 替换为 `AMD Ryzen 5 5600H`，所得 SHA‑256 完全等于崩溃日志中被拒绝的值。这为本机的 CPU 名称补丁归因提供了字节级证据。[RestrictEvents 补丁源码](https://github.com/acidanthera/RestrictEvents/blob/9265e787bbd288ef6f7d5cee2cb77e751377b4ef/RestrictEvents/RestrictEvents.cpp#L144)
3. 备份内置 EFI 的 `OC/config.plist`。在 `NVRAM → Add → 7C436110-AB2A-4BBB-A880-FE41995C9F82 → boot-args` 追加 `revcpu=0`，并确认 `NVRAM → Delete` 会在启动时更新 `boot-args`。使用 OpenCore 1.0.9 的 `ocvalidate` 校验，通过后重启。此启动参数优先于 Lilu 厂商 NVRAM 中已有的 `revcpu=1`，只停用 CPU 显示名称替换。[RestrictEvents 启动参数](https://github.com/acidanthera/RestrictEvents#boot-arguments)
4. 重启后核实 `kern.bootargs` 包含 `revcpu=0`。OpenCore 从硬盘启动，`System Information` 正常运行并出现可见窗口，复测没有新增崩溃报告或对应的哈希错误。处理器显示可能回到系统默认标签，`sysctl -n machdep.cpu.brand_string` 仍返回真实的 Ryzen 5 5600H。

原 `revpatch=sbvmm,cpuname` 配置仍在。`revcpu=0` 覆盖的是 CPU 名称替换。`sbvmm` 让软件更新和安装进程按 VMM 模型查询 OTA，本次没有实际安装系统更新。[`sbvmm` 实现源码](https://github.com/acidanthera/RestrictEvents/blob/9265e787bbd288ef6f7d5cee2cb77e751377b4ef/RestrictEvents/SoftwareUpdate.cpp#L146)

公开案例中，一台 Tahoe i5‑12400 机器记录了同类堆栈、APFS 哈希错误和 `revpatch=sbvmm,cpuname`。该报告没有公开单独关闭 `cpuname` 的对照。Acidanthera 也记录过其他用户态补丁伴随的哈希告警。[Tahoe 同类报告的镜像](https://t.me/s/r_hackintosh/40667) · [Acidanthera Issue #2046](https://github.com/acidanthera/bugtracker/issues/2046)

### 验证与回退

```sh
sysctl -n kern.bootargs
sysctl -n machdep.cpu.brand_string
open -a '/System/Library/CoreServices/Applications/About This Mac.app'
log show --last 10m --style compact --predicate \
  'process == "kernel" AND (eventMessage CONTAINS[c] "hash mismatch" OR eventMessage CONTAINS[c] "error 94")'
```

回退可恢复变更前备份的 `config.plist`，也可从 `boot-args` 删除本次加入的 `revcpu=0` 后重启。开启旧名称补丁可能重新触发同一崩溃。两套发布模板都加入 `revcpu=0`，AirportItlwm 内置方案实机验证，itlwm 模板做离线校验。实际救援 U 盘仍保留原引导配置。
