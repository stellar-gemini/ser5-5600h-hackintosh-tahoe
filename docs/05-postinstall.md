# 05 安装后完善

## 恢复 NootedRed

在已经安装好的系统上，备份工作 EFI，重新启用 NootedRed，保持 Lilu 依赖顺序、UMA 1GB 和已验证配置。先从 U 盘试启动，确认后再部署硬盘。不要在最初无法进入的恢复环境重复启用它来碰运气。

```sh
sw_vers
system_profiler SPDisplaysDataType
```

本机前后变化：14MB、`No Kext Loaded`、白桌面和明显卡顿 → `AMD Radeon RX Renoir Graphics`、1GB VRAM、`Metal Support: Metal 3`、2560×1440 @59Hz，用户反馈明显流畅。这里的名称和接口文字来自系统，不代表硬件变成独立 RX 卡或具备雷电接口。

## 安静启动

故障期间 DEBUG OpenCore、-v、debug=0x100、DebugEnhancer 和 SysReport 有助于诊断，但不需要常驻日用配置。正式版：

| 项目 | 最终值 |
| --- | --- |
| OpenCore | 1.0.9 RELEASE；BOOTx64/OpenCore/OpenRuntime/OpenCanopy 四件匹配 |
| boot-args | `keepsyms=1`，保留本次声卡配置所用符号；去掉 -v、debug=0x100、-dbgenhiolog |
| Misc/Debug | Target=0、DisplayLevel=0、AppleDebug=False、ApplePanic=False、SysReport=False |
| 启动界面 | OpenCanopy External，显示选择器，5 秒倒计时 |
| 测试组件 | 去掉 DebugEnhancer、测试 Shell/脚本、失效 GenericUSBXHCI 和无电池机不需要的 SMCBatteryManager |

移除的是明确测试或已停用组件；其余工作基线中保留了 SMCLightSensor/ALS、BrightnessKeys 等。没有宣称每个保留组件都是所有 SER5 必需。

旧日志与 SysReport 归档到 Mac 桌面备份目录；Target=0 后不继续向 U 盘写 OpenCore 日志。已经存在的日志不会因关闭日志设置而自行消失。

## Windows Boot Manager 残留与内置启动

磁盘已经安装 macOS 但 BIOS 仍只显示 Windows Boot Manager，可能是旧 NVRAM 入口残留，而不是系统没装好。先确认内置 ESP 中已经有完整 `EFI/BOOT` 和 `EFI/OC`。不能只复制 config.plist。

本次用 OpenShell：

```text
map -r
```

按设备路径区分 NVMe 上的 ESP 与 USB，进入对应 FS 并 `ls EFI\OC` 确认 OpenCore.efi。**本次内部为 FS0，U 盘为 FS7，但编号会变化。** 核对后本次执行：

```text
bcfg boot add 0 FS0:\EFI\OC\OpenCore.efi "OpenCore"
```

此处 FS0 仅是本次实测示例。正式硬盘配置 `LauncherOption=Full`，`RequestBootVarRouting=True`；U 盘救援配置改为 LauncherOption=Disabled，避免给救援介质注册另一个默认入口。BIOS 将 OpenCore 放到前面，然后拔掉 U 盘验证。

旧 Microsoft 引导文件经过备份后才从本机 ESP 移走以腾出空间，不等同于删除固件启动变量。不要仅为隐藏菜单就盲删 bcfg 编号，也不要在还保留 Windows 的机器照做。本次用户已明确不保留 Windows。

## 省电设置

用户选择“关闭自动睡眠，只让显示器熄屏”。本机只改了交流电自动系统睡眠：

```sh
sudo pmset -c sleep 0
pmset -g custom
```

显示器熄屏仍为 10 分钟，其余值保持原状。恢复本机原先 10 分钟自动系统睡眠：`sudo pmset -c sleep 10`。这属于 macOS 设置，EFI 不携带；重装后要重新核对。屏幕熄灭不一定是整机睡眠，按 `pmset -g log` 中的 Sleep/FullWake 判断。

## HeliPort 自动启动

HeliPort 是菜单栏程序，通常不弹普通主窗口。itlwm 模式下它负责热点列表；系统网络设置中会显示类似以太网接口。AirportItlwm 模式用 macOS 原生 Wi-Fi 菜单，不运行 HeliPort。

仓库提供 `tools/local.ser5.heliport.plist`，在 Aqua 登录时仅检测到真实 itlwm 服务才执行 `open -g -a /Applications/HeliPort.app`。安装到 `~/Library/LaunchAgents/` 后可用 launchctl 加载。它不检测“kext 文件是否存在”，也不把单纯 kmutil 列出模块当作网卡已工作。
