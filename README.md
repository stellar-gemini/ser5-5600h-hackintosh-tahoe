# 零刻 SER5 5600H · macOS Tahoe 安装与排障档案

本仓库记录 2026-11-26 至 2026-12-01 在一台 SER5 上完成的安装、恢复环境重启排查、显卡加速、AX210 MSI 故障修复，以及正式 EFI 部署与回退。以实际检查和用户反馈为依据；硬件或 BIOS 不同的 SER5 需要重新核对。

## 当前结果

| 项目 | 本次结果 |
| --- | --- |
| 系统 | macOS 26.7.3 / 25G342；Darwin 25.6.0，x86_64 |
| 硬件 | Ryzen 5 5600H，6 核 12 线程；8GB 内存；UMA 1GB |
| 显卡 | 内置 NootedRed 0.9.0 Nightly RELEASE；Metal 3；1 GB VRAM |
| 默认硬盘引导 | OpenCore 1.0.9 RELEASE，AirportItlwm 原生菜单方案 |
| 备用方案 | itlwm 2.3.0 + HeliPort；U 盘保留此方案救援 |
| 无线关键修复 | GPP4 定向 ACPI 电源补丁，恢复 AX210 MSI 初始化 |
| 微信收藏 | 两版均曾触发 GPU 重置，后续暂未复现 |
| 关于本机 | `revcpu=0` 修复 CPU 名称补丁引起的崩溃 |
| 启动验证 | 已拔掉 U 盘，从内置硬盘正常重启，驱动和 Wi-Fi HTTPS 再次确认 |
| 电源策略 | 自动系统睡眠关闭；10 分钟熄屏；手动睡眠后无线重连仍有已知问题 |

**AirportItlwm 采用 laobamac 的 Tahoe v2.4.0-alpha / 7204c69 的 RELEASE 构建。RELEASE 表示编译类型，该分支本身仍是 alpha；它不是上游稳定正式版。** 系统版本是本机实测值，不构成对未来 Tahoe 更新的兼容承诺。

## 阅读顺序

1. [硬件、BIOS 与版本边界](docs/01-hardware-and-bios.md)
2. [工具包、下载来源与证书修复](docs/02-tools.md)
3. [从 Windows 制作 U 盘并安装](docs/03-installation.md)
4. [AX210 故障证据、根因定位与 GPP4 补丁](docs/04-ax210-repair.md)
5. [显卡加速、安静启动和内置引导](docs/05-postinstall.md)
6. [正式部署、两种 Wi-Fi 方案与回退](docs/06-deployment-and-rollback.md)
7. [验收结果、已知问题与后续检查](docs/07-validation.md)
8. [问题时间线和排查经验](docs/08-timeline.md)
9. [脱敏、来源、许可证与校验](docs/09-provenance.md)
10. [组装脱敏 EFI 模板](docs/10-public-efi.md)

11. [微信收藏与「关于本机」排障](docs/runtime-troubleshooting.md)

## 下载与恢复

从 [2026-12-01 发布](https://github.com/stellar-gemini/ser5-5600h-hackintosh-tahoe/releases/tag/archive-2026.12.01) 下载两套更新的脱敏 EFI 模板与校验清单。按[模板组装说明](docs/10-public-efi.md)补齐组件和身份信息。安装工具见[工具说明](docs/02-tools.md)，历史已发布附件见 [2026-11-29 归档](https://github.com/stellar-gemini/ser5-5600h-hackintosh-tahoe/releases/tag/archive-2026.11.29)。

先按[模板组装说明](docs/10-public-efi.md)准备完整 EFI。再从自己的旧备份取出工作配置，把身份信息写回组装好的 EFI，验证后先用 U 盘试启动：

```sh
python3 tools/personalize_efi.py --source /path/to/working/EFI/OC/config.plist --target /path/to/assembled/EFI/OC/config.plist
python3 tools/validate_efi.py /path/to/assembled/EFI
```

脚本只复制 PlatformInfo 身份字段，不复制旧驱动、旧补丁或无线密码。另一台机器应自行生成身份信息和 USB 映射；GPP4 补丁只适用于本文核对过的固件表。文件哈希见 `manifests/` 和 Release 的 `SHA256SUMS.txt`。

第三方软件保留原作者权利和各自许可证；本仓库不包含 Apple 系统镜像、用户账号密码、原始 ESP 镜像或未经清理的诊断日志。实际运行检查与离线配置校验的区别见验收文档。
