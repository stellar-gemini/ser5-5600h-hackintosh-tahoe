# 10 组装脱敏 EFI 模板

两套模板提供 OpenCore 配置、ACPI 表和本例 USB 映射。配置包含 Ryzen 5 5600H 的 6 核补丁和修复「关于本机」的 `revcpu=0`。

| 模板 | Wi-Fi | 对应的 NootedRed |
| --- | --- | --- |
| AirportItlwm | Tahoe alpha 版，使用 macOS Wi-Fi 菜单 | `0.9.0` Nightly 的 RELEASE 构建，SHA‑256 见清单 |
| itlwm_HeliPort | itlwm 2.3.0，使用 HeliPort | `0.8.10` 正式版 |

1. 从自己的工作 EFI 复制一套基础副本，或按[安装指南](03-installation.md)和[工具说明](02-tools.md)生成 OpenCore 1.0.9 RELEASE 基础 EFI。按 `manifests/kext-versions.json` 准备驱动。现有安装也可使用旧版归档作基础。两种无线驱动各自使用对应的副本。
2. 确认 DSDT 与本例兼容。运行 `python3 tools/check_dsdt.py /path/to/original/DSDT.aml` 核对长度、校验值和两处匹配。详见 [GPP4 修复](04-ax210-repair.md)。
3. 将模板的 `EFI/OC/config.plist`、ACPI 表和 UTBMap 合并到副本。USB 接线有差异时重新映射。用独立的标识或已有工作配置进行个性化。
4. AirportItlwm 模板对应的 NootedRed 从[官方 Nightly](https://git.chefkiss.dev/api/packages/AppleHax/generic/NootedRed/nightly/Artifacts.zip) 下载。解压 `Artifacts.zip` 中的 `NootedRed-0.9.0-RELEASE.zip`，将整个 `NootedRed.kext` 放到 `EFI/OC/Kexts`。备用方案用[官方 0.8.10](https://git.chefkiss.dev/AppleHax/NootedRed/releases/tag/v0.8.10)。这两个构建的二进制由上游发布。Nightly 地址会滚动更新，文件哈希不同即代表其他构建。
5. 对照 ZIP 内的 `SHA256_FILES.json` 检查完整参考 EFI，运行 `tools/validate_efi.py` 和 OpenCore 1.0.9 的 `ocvalidate`，再从 U 盘试启动。只有内置 AirportItlwm 方案的本次改动经过实机验证。itlwm 模板通过了离线校验。

个性化会改变 `config.plist` 的哈希。模板 ZIP 附件本身可用同一 Release 的 `SHA256SUMS.txt` 校验。实际部署和后续诊断见[运行故障记录](runtime-troubleshooting.md)。
