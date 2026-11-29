# 04 AX210：从“驱动已加载”到真正工作

## 故障现象与无效线索

itlwm 2.3.0 出现在 `kmutil showloaded`，HeliPort 却提示“itlwm 未运行”，系统没有对应无线以太网接口。先断电拔电源约 30 秒也未恢复。无线卡本身能枚举为 8086:2725，IOBSD 资源存在，这些只说明设备和系统资源可见。

切到 AirportItlwm 2.4.0 DEBUG 后，原生 Wi-Fi 开关出现但点不开或立即关闭。IORegistry 有 IOPCIEDeviceWrapper，`CurrentPowerState=0`，但没有正常工作的无线控制器。PowerState 0 是控制器停止之后观察到的状态，不能只凭它就把原因归为“电源未开”。没有 dmesg 输出也不证明驱动没有错误。

**模块加载、PCI 匹配、控制器成功 attach、接口创建、扫描热点、连接和实际传输，是不同层级。** HeliPort 只管理 itlwm；加载 AirportItlwm 后不应该再用 HeliPort 判断其状态。

## 有效日志

按 [OpenIntelWireless 排障文档](https://openintelwireless.github.io/itlwm/Troubleshooting.html)，诊断期间使用 DEBUG 驱动，Lilu 后添加 DebugEnhancer 1.1.1，临时加入 `-dbgenhiolog`，必要时 `-v debug=0x100`。修改后核对实际启动的 kext UUID/boot-args，防止 U 盘启动失败、自动重启后回落到硬盘旧配置而误判。

关键日志为：

```text
can't find MSI interrupt controller
attach failed
```

系统存在 MSI 控制器，其他设备使用正常，但 AX210 当时只有 io-apic-1，`Capability Offsets={}`，没有正确的 MSI 能力。盲目重装 HeliPort、断开网线、修改网络服务顺序不能修复这一层问题。

## 固件表发现

通过 OpenCore SysReport 导出并反编译 DSDT。无线桥 GPP4 下：

```asl
OperationRegion (GI90, SystemMemory, 0xFED81500, 0x0400)
// WFIR 是 GI90 中偏移 0x168 的 DWord 字段
// 原 _PS3: WFIR = 0x00840000
// 原 _PS0:
WFIR = 0x00840000
Sleep (0x05DC) // 1500 ms
WFIR = 0x00C50000
```

推断：该桥的固件关/开 GPIO 序列影响了 macOS 早期 PCI 能力枚举。证据是更改这组 ACPI 行为后，同一张卡、同一 itlwm 二进制恢复 MSI 和接口。尚无硬件电气测量，不能把具体复位机理当作已经被芯片数据手册证实。

## 精确补丁

`acpi/gpp4-patches.json` 保存从正式配置提取的两个 OpenCore ACPI/Patch 项，`SSDT-WLAN-PWR.dsl` / `.aml` 保存伴随 SSDT。

- 仅匹配 DSDT，TableLength=21619，OEM Table ID=`41204D2049200000`，Count=1。
- `_PS0 → XPW0`，Find=`5F50533008700C00008400574649525B220BDC05700C0000C50057464952`，Replace 仅把最前面四字节改为 `58505730`。
- `_PS3 → XPW3`，Find=`5F50533308700C0000840057464952`，Replace 最前四字节为 `58505733`。
- 原始表中对应名称偏移为 6838 和 6821；名字等长，没有更改 AML 包长度。并非全局重命名所有 `_PS0/_PS3`。

伴随 SSDT 在 Darwin 下 `_PS0` 直接写原固件的最终开值 `0x00C50000` 并等待 100ms，`_PS3` 不执行原关闭序列；非 Darwin 调用保留下来的 XPW0/XPW3。两项重命名和 SSDT **必须配套**，不能只取其中一项；不在别的桥上盲目写该地址。本机未刷 BIOS、未修改驱动二进制，也没有安装 OCLP 根补丁。

升级 BIOS 或移植前，先运行：

```sh
python3 tools/check_dsdt.py /path/to/original/DSDT.aml
```

脚本要求本次 DSDT 的完整哈希、长度和唯一字节序列一致。失败就停止使用现成补丁并重新分析；仅设备 ID 一样还不够。

## 前后对比

| 检查 | 修复前 | 修复后 |
| --- | --- | --- |
| PCI 设备 | 可见 AX210 | 仍是同一设备 |
| 模块 | itlwm 已加载 | 同一 itlwm 2.3.0 已加载 |
| MSI | 找不到 MSI interrupt controller | IOPCIMSIMode=Yes，能力枚举恢复 |
| 固件 / 服务 | attach 失败，无 itlwm 服务 | 固件 68 加载，有真实 itlwm 服务 |
| 接口 | 没有无线接口 | 本次为 en1 |
| HeliPort | 未运行提示 | 能看到热点，用户连接成功 |
| AirportItlwm | 开关无法保持 | 配合同一 ACPI 修复，可开关、连接及传输 |

## 二进制追踪

| 驱动 | UUID | 用途 |
| --- | --- | --- |
| itlwm 2.3.0 | FAE98834-9B62-3927-8CEF-498A2C085A26 | 前后对照及救援方案 |
| AirportItlwm DEBUG alpha 7204c69 | A2C55D47-88B3-3626-AA3E-116F6999B14A | 找到 MSI 错误并验证原生方案 |
| AirportItlwm RELEASE alpha 7204c69 | D55ACF5B-B4DA-33E4-B874-EE57CA9F2ED8 | 最终硬盘部署，拔 U 盘重启验证 |

来源为 [laobamac/itlwm v2.4.0-alpha](https://github.com/laobamac/itlwm/releases/tag/v2.4.0-alpha)，资产名明确 Tahoe 与 DEBUG/RELEASE。资产标识提交为 `7204c69d1bfa7f5cc0f7864e08fb03e55d0ec29e`；release 页面 target_commitish 与资产后缀不一定相同，按实际资产和二进制哈希记录。该仓库归档时已 archived，后续维护状态需要另查。

相近硬件也有 [SER5 项目](https://github.com/Hgd-spec/Hackintosh-Beelink-SER5PRO-5600H) 和 [itlwm issue 1015](https://github.com/OpenIntelWireless/itlwm/issues/1015) 记录。它们是旁证；本次采用的是自己的 DSDT 和日志分析，并非凭别人的结论宣布 AX210 不可用。
