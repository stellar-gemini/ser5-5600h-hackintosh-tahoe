# 09 归档、脱敏与来源

## 归档范围

包含完整安装与排障文档、两套脱敏 EFI 配置模板、ACPI 源码与编译产物、精确补丁、逐文件哈希、版本表和上游工具下载清单。

真实运行基线来自 2026-11-29 的正式工作 EFI；对它的文件和配置做复制后脱敏，**不写回正在使用的硬盘或 U 盘**。本地原始备份还在 Mac 桌面 `SER5_Formal_EFI_20261129_*` 下，包含原始身份、原 EFI、ESP 镜像和历史诊断。

上传派生包清除：PlatformInfo/Generic 的 SystemSerialNumber、MLB、SystemUUID、ROM；移除 itlwm/Info.plist 中整个 WiFiConfig；蓝牙缓存控制器 NVRAM 数据归零。保持机型、CPU、USB、图形、声卡及 GPP4 补丁。具体差异和验证结果见 `manifests/sanitization.json`。

检查还扫描原身份值和已保存无线密码在待上传文件中的意外残留。未上传 SSH 账号密码、内网地址、原始完整日志、原始 ESP 镜像。这是 GitHub 的公开快照，后续新增内容也应检查隐私。

## 校验与复现

- `manifests/kext-versions.json`：从最终 EFI 的 Info.plist 读取，不靠手工猜版本。
- `manifests/efi-settings.json`：记录安全、启动和补丁设置摘要，身份不在其中。
- 每个 EFI ZIP 内 `SHA256_FILES.json`：组装用的完整 EFI 参考哈希；个性化之后 config 的哈希会变化。
- Release `SHA256SUMS.txt`：对最终上传资产校验。
- `ocvalidate`：用 1.0.9 同版程序对两套上传配置校验；没有借此宣称脱敏的空身份配置已在机器启动。
- `validate_efi.py`：检查路径、依赖顺序、互斥无线、6 核补丁和 GPP4 配套；不能替代固件匹配和真实启动。

## 重要安全设置事实

工作基线为 SecureBootModel=Disabled、Vault=Optional、DmgLoading=Signed，csr-active-config=`030A0000`（小端 0xA03，部分 SIP 限制关闭），ScanPolicy=0。归档保留实际工作值，未为了“看起来安全”改动造成另一套未经验证的配置。本次没有验证 FileVault 或更严格 SIP/Vault 设置；未来调整需要单独试启动。OpenCore 的 ExposeSensitiveData=6 是工作基线值，不意味着所有日志适合公开。

## 第三方版权和可追溯性

工具由其原始发布页提供。项目许可证保存在 `licenses/`，来源见该目录索引。第三方二进制沿用各项目许可证，仓库不会把它们重新声明为自有作品。GPL/BSD 等组件的对应源代码项目和版本入口列在 `manifests/component-sources.json`；固件 blob/Apple 来源组件继续受各自权利条款约束。公开再分发前应按实际组件条款复核，不将本案例当作 Apple 授权安装支持。

本机有些 kext 是由工具生成的工作基线带来，只能确认版本、当前字节和工具的来源索引，没有给每个文件编造“均独立对照发布者签名”的结论。各个 EFI 驱动、ACPI 和资源的哈希均可追踪；OpenCore RELEASE 四件和 AirportItlwm 资产已明确固定版本。

参考主来源：[OpenCore 配置手册](https://dortania.github.io/docs/latest/Configuration.html)、[AMD Vanilla](https://github.com/AMD-OSX/AMD_Vanilla)、[NootedRed](https://github.com/ChefKissInc/NootedRed)、[itlwm](https://github.com/OpenIntelWireless/itlwm)、[itlwm 安装说明](https://openintelwireless.github.io/itlwm/Installation.html)、[itlwm 排障](https://openintelwireless.github.io/itlwm/Troubleshooting.html)、[Tahoe alpha 资产](https://github.com/laobamac/itlwm/releases/tag/v2.4.0-alpha)。链接对应项目可能后续变化，本仓库的版本和哈希为本次固定记录。

## GitHub 归档

GitHub 使用单独的初始提交与项目身份。已复查文档、配置、EFI 文件和发布包，移除源站链接及 ACPI 表中的个人标识。仅修改 SSDT OEM ID 和对应 ACPI 校验和，AML 方法保持原样。

## 2026-12-01 更新

两处发布使用相同的脱敏模板。本次模板基于 2026-11-29 的公开配置，应用已验证的 CPU 名称修复。对应 Nightly 来源与哈希见清单，驱动从上游取得。原始日志、共享缓存内容和系统身份信息均不进入更新归档。
