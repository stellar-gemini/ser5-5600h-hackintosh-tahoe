# 02 工具与准备

## 工具下载

按下方清单从上游获取固定版本的 OpCore-Simplify、ProperTree、USBToolBox、OpenCore、Rufus、HeliPort 和 Python。

工具下载自上游，解压对应档案再使用。具体原始 URL、固定版本、字节数和 SHA-256 见 `manifests/tool-sources.json`。需要补下载时可运行：

```sh
python3 tools/download_tools.py manifests/tool-sources.json ./downloads
```

脚本只下载、校验文件，不执行下载到的程序；HTTPS 证书验证始终开启。旧的首轮工具包内是 OpenCore 1.0.8，最终部署已更换为匹配的 1.0.9 RELEASE。请按清单下载 1.0.9，保留其同版本工具。

| 工具 | 用途 | 入口 / 官方来源 |
| --- | --- | --- |
| OpCore-Simplify | 导出硬件报告、生成基础 EFI | [项目](https://github.com/lzhoang2801/OpCore-Simplify)，本次提交 6241330430f1 |
| USBToolBox Windows | 枚举并映射 USB 端口 | [tool](https://github.com/USBToolBox/tool) |
| USBToolBox.kext | 配合 UTBMap 使用 | [kext](https://github.com/USBToolBox/kext) |
| ProperTree | 修改 plist、执行 OC Snapshot | [项目](https://github.com/corpnewt/ProperTree)，提交 51ed53dbe3c9 |
| OpenCore 1.0.9 RELEASE | 引导、macrecovery、OpenShell、ocvalidate | [本次使用的 lzhoang2801 分支](https://github.com/lzhoang2801/OpenCorePkg/releases/tag/1.0.9)；[上游](https://github.com/acidanthera/OpenCorePkg) |
| GenSMBIOS | 为另一台机器生成身份信息 | [官方项目](https://github.com/corpnewt/GenSMBIOS)，本机恢复优先保留自己的旧身份 |
| HeliPort 1.5.0 | 管理 itlwm 热点和连接 | [官方项目](https://github.com/OpenIntelWireless/HeliPort)；AirportItlwm 不用它 |
| DebugEnhancer 1.1.1 | 故障期间获取完整驱动日志 | [官方项目](https://github.com/acidanthera/DebugEnhancer)，不属于正式 EFI |
| ACPICA iasl/acpidump | 编译/反编译与导出 ACPI | [20251212 发布](https://github.com/open-acpica/acpica/releases/tag/20251212) |
| Rufus 4.16 | 在 Windows 准备 U 盘文件系统 | [发布](https://github.com/pbatard/rufus/releases/tag/v4.16) |

## 首轮证书错误及修复

原错误先是 `SSL: CERTIFICATE_VERIFY_FAILED ... unable to get local issuer certificate`，iasl 下载重试 3 次失败，随后解压阶段报找不到 ZIP。缺少 ZIP 是下载失败的后果。

本次做法：预放置 ACPICA 官方 iasl.exe/acpidump.exe，并随启动器使用 certifi 2026.11.20 的 CA 集合。公开版可按上游链接手动取得 ACPICA 的 iasl.exe、acpidump.exe 和 certifi 的 cacert.pem，放到下述对应路径。启动工具前，在当前终端设置 SSL_CERT_FILE 和 REQUESTS_CA_BUNDLE，指向 cacert.pem。

```text
OpCore-Simplify.bat
Scripts/iasl.exe
Scripts/acpidump.exe
ssl_fix/cacert.pem
```

原启动器只对子进程设置 `SSL_CERT_FILE` 和 `REQUESTS_CA_BUNDLE`，不改系统证书、不禁用主机名或证书验证。如果网络有 HTTPS 检查代理，其企业根证书问题需要另查，不能用“永久关闭 TLS 校验”解决。需要时从 ACPICA 与 certifi 的上游发布下载相同版本。

## 其他准备

备份硬盘数据；准备至少 16GB（本机 32GB）U 盘和有线网络。USB 映射尽量在 Windows 还存在时完成；保留能启动的救援 U 盘。Apple 恢复文件通过 OpenCore 的 macrecovery 从 Apple 获取，不使用来历不明的整盘镜像。工具不包含 macOS 安装镜像。
