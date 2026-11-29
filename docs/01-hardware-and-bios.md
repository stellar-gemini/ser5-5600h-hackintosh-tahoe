# 01 硬件、BIOS 与适用范围

## 本机清单

| 部件 | 型号 / 识别结果 | 说明 |
| --- | --- | --- |
| 主机 | 零刻 Beelink SER5，Ryzen 5 5600H | 6 个物理核心、12 线程；不要把 CPU 核心补丁写成 12 |
| 内存 | 单条 8GB | UMA 预留 1GB；可用内存受到显存预留影响 |
| 核显 | AMD Cezanne / Vega，1002:1638 | 驱动名称显示 RX Renoir 不代表换了硬件 |
| 显示器 | DisplayPort，2560×1440 @59Hz | 系统将接口显示为 Thunderbolt/DisplayPort，不表示主机具备 Thunderbolt |
| 有线 | Realtek RTL8168 / RTL8111 系列 | RealtekRTL8111 驱动，实际联网正常 |
| 无线 | Intel AX210，8086:2725 | 子系统 8086:0024，rev 1a；PCI 路径见后文 |
| 蓝牙 | AX210 配套 USB 蓝牙 | Intel 固件与 BlueToolFixup；枚举成功不等于所有蓝牙功能都通过 |
| 硬盘 | KINGSTON SNVS500G，NV1 500GB | SM2263XT、DRAM-less；SMART Verified |
| SMBIOS | MacBookPro16,2 | 本次沿用的工作配置；并非在真 MacBook 上安装 |
| 音频 | ALC269 系列布局列表；当前 layout-id 4 | DP 输出和内置音频设备可枚举；实体接口仍需试听 |

## BIOS

开机按 Delete 进入 BIOS；不同版本可能显示不同菜单。UMA 常见路径：`Advanced → AMD CBS → NBIO Common Options → GFX Configuration`。本机最后使用 **1GB**，不是 Auto。不要在只有 8GB 总内存时随意预留 4GB 显存。

准备安装时核对 UEFI 引导、关闭 Secure Boot、关闭 CSM（如有），存储使用 AHCI（如有选择）；记录修改前的值。这里没有保存完整 BIOS 设置导出，除 UMA 和实际 UEFI 启动结果外，不能声称所有开关都逐项读取验证过。没有对应菜单时不要刷来历不明的解锁 BIOS。

本机并未刷写 BIOS。AX210 修复通过 OpenCore 注入 ACPI 完成。

## 固件约束

无线卡在 `\_SB.PCI0.GPP4`，对应 `PciRoot(0x0)/Pci(0x2,0x2)/Pci(0x0,0x0)`。用于制作补丁的原始 DSDT：

- 长度：21619 字节。
- SHA-256：`e2cb1f6dff6f645c0020ba2ce6e875e7d3abe4e92e71c5514eb08e4256111107`。
- OEM Table ID 原始字节：`41204D2049200000`。

BIOS 升级后应重新导出 DSDT 并核对，不可仅凭 SER5/5600H 型号就套用。仓库提供的验证脚本可以先检查长度、哈希和两个精确匹配序列。

## 系统版本

初始恢复环境读取为 26.6.2 / 25G83；安装后的系统读取为 26.7.3 / 25G342，Darwin 25.6.0。两者不同并不表示安装失败，应以目标系统中的 `sw_vers` 为准。本文记录此案例实际输出，不把工具显示的“Up to Tahoe 26”当作全部硬件功能保证。
