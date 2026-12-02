# 07 验收与已知问题（截至 2026-11-29）

## 已观察到的运行结果

| 检查 | 证据与结果 | 边界 |
| --- | --- | --- |
| 内置启动 | 用户拔掉 U 盘重启成功；随后远程检查仅内置系统，AirportItlwm RELEASE UUID 正确 | 不是只验证了 U 盘 |
| 图形 | NootedRed 0.8.10，Metal 3，1GB VRAM，2560×1440 @59Hz；用户明显感到流畅 | 未做游戏/专业软件长期负载 |
| 原生网络 | en1 active；绑定该接口 IPv4/IPv6 HTTPS 返回 200 | 接口名可能变化，先识别 |
| 局域网 | 40 次 ping，0 丢包，平均 1.953ms，最大 15.551ms（前次测试） | 有线已断开后测无线；非长期 SLA |
| 后续网络 | 次日 20 次 ping，0 丢包，平均 7.337ms，最大 109.175ms | 存在单次较高延迟，不能声称无抖动 |
| 下载 | 10MiB=10485760 字节，2.169628 秒，4832975 B/s | 约 4.8MB/s，是该外网测试结果，不是 AX210 的吞吐上限 |
| 无线切换 | 关/开 Wi-Fi 后自动重连，含 2 秒关闭的整段测试约 16.69 秒，HTTPS 正常 | 无线方案刚切换时有历史失败 |
| 日用启动日志 | 最终 RELEASE 那次未发现 fatal 固件错误或 panic；无 DebugEnhancer | 不代表今后永不出错 |
| 有线 | RTL 驱动和有线联网曾验证正常 | 最后默认无线，网线已拔 |
| SSD | NV1 SMART Verified，500GB 物理盘与 APFS 正常枚举 | 无完整写满/耐久测试 |
| 内存 / 温度 | 检查时可用约 63%、swap 0，无系统热/性能警告 | 是空闲时刻快照 |
| 音频 | DP 立体声 48kHz，内置输入/输出 44.1kHz 枚举 | 未远程实际录音、试听插孔 |
| 蓝牙 | 控制器 USB、Powered On，固件 v12490c12490 | 报 Apple vendor 是兼容层显示，不是原生 Apple 硬件；未配对测试 |
| USB | 两个宿主控制器及本机 UTBMap 生效 | 每个物理端口仍需用户插拔验收 |

## 仍然存在或尚未证实的问题

**系统睡眠后的原生 Wi-Fi 自动重连没有完全解决。** 原生 DEBUG 测试中实际 Idle Sleep 后键盘唤醒，网络曾断开，手动连接恢复。pmset 记录到 Idle Sleep 和随后 FullWake；当时未发现新的固件 fatal/panic，但不能因此宣称睡眠无线已经正常。

按用户偏好现在 `sleep=0`、`displaysleep=10`，避免自动整机睡眠。手动睡眠在最终 RELEASE 上仍未完整重测。此设置是折中，不是修复睡眠驱动。

刚切换原生方案的早期启动曾在开机约 219 秒、254 秒出现两次固件 fatal，约 327 秒才成功连接。用户也报告了最初几次连不上、再重启后正常。次日新的启动与最终 RELEASE 验证没有复现 fatal。保留历史事实；如果再发生优先用日志对照，必要时回退 itlwm。

以下不在本次验收范围：AirDrop/Handoff/通用剪贴板、定位、6GHz、蓝牙所有设备、休眠、双屏/热插拔、DRM、FileVault、所有 AMD 应用兼容性。原生菜单可用不代表全部 Apple 连续互通功能可用。

## 自查命令

```sh
sw_vers
uname -r
system_profiler SPDisplaysDataType
sudo kmutil showloaded | grep -iE 'itlwm|NootedRed|DebugEnhancer'
ioreg -r -c itlwm -w0
networksetup -listallhardwareports
pmset -g custom
pmset -g therm
sysctl vm.swapusage
```

原生驱动检查到 AirportItlwm；旧方案检查 itlwm 并要求 ioreg 真正有服务。不要把系统 Wi-Fi 面板无法扫描当作 itlwm 故障，因为 itlwm 本就通过 HeliPort 管理。需要传输测试时确认接口名后再 `curl --interface enX ...`，不能照抄 en1。

建议用户补测：所有 USB2/USB3 端口、蓝牙键鼠/耳机、耳机口与麦克风、DP 音频、冷启动数次、显示器熄屏后无线、几小时正常使用。每次只改一组变量，保存工作 U 盘。升级 macOS、BIOS、OpenCore 或无线驱动前先备份当前全套。

`tools/collect_diagnostics.command` 仅收集版本、驱动、服务存在性和电源状态，不收集完整 IORegistry、SSID、IP、MAC、密码或序列号；分享日志前仍应人工检查。

## 2026-12-01 运行复测

内置盘已验证 `revcpu=0` 使「关于本机」恢复。微信收藏在 `0.8.10` 和 `0.9.0` 均复现过 GPU 重置，后续暂未复现。详见[运行故障记录](runtime-troubleshooting.md)。
