# 10 组装公开 EFI 模板

两套下载都提供脱敏的 OpenCore 配置、ACPI 表和本例 USB 映射。配置使用 Ryzen 5 5600H 的 6 核补丁。请用对应方案按下文组装完整的 EFI 后再试启动。

1. 根据[工具下载](02-tools.md)获取 OpenCore 1.0.9 RELEASE 和对应工具。从匹配的工作备份复制出一套 EFI，或按[安装指南](03-installation.md)生成相同硬件的基础 EFI，再按 manifests/kext-versions.json 准备对应驱动。AirportItlwm 方案使用清单锁定的 Tahoe 版本，itlwm 方案使用 itlwm 2.3.0。
2. 确认 DSDT 与本例兼容。运行 python3 tools/check_dsdt.py /path/to/original/DSDT.aml 核对长度、校验值和两处匹配。详见 [GPP4 修复](04-ax210-repair.md)。
3. 对照模板的 SHA256_FILES.json 准备缺少的文件。将模板内的 EFI/OC/config.plist、ACPI 表和 UTBMap 合并到你自己的副本。USB 接线有差异时重新映射。用独立的标识或已有的个人工作配置进行个性化。
4. 使用 tools/validate_efi.py 和 OpenCore 1.0.9 的 ocvalidate 检查组合，再从 U 盘试启动。启动验证成功后才替换内置 EFI。

SHA256_FILES.json 对应完整参考文件树，模板 ZIP 附件本身可用 Release 的 SHA256SUMS.txt 核对。工具按清单指向的上游版本分别下载。
