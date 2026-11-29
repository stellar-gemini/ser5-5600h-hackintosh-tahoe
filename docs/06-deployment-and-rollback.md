# 06 正式部署与回退

## 两套方案

| 包 | 无线驱动 | 操作入口 | 角色 |
| --- | --- | --- | --- |
| AirportItlwm Sanitized | Tahoe 2.4.0-alpha RELEASE / 7204c69 | 系统 Wi-Fi 菜单 | 当前内置硬盘默认 |
| itlwm_HeliPort Sanitized | itlwm 2.3.0 | HeliPort 1.5.0 | 备用、回退、U 盘救援 |

两套共用 NootedRed、6 核 AMD 补丁、本机 USB 映射、GPP4 电源修复和工作声卡/蓝牙/有线配置。**同一份配置只启用其中一种 Wi-Fi 驱动**。本次原生方案未安装 OCLP 根补丁，不要为了名字叫 AirportItlwm 就自行加补丁；本次特定 Tahoe alpha 驱动与旧版通用教程有差别。

## 本次真实部署过程

1. 从内置盘读取当前完整 EFI 的文件清单与哈希，把缺失/变化文件取回，与现有本地缓存逐个比对。以真实工作基线制作两套完整 EFI。
2. 换入同版 OpenCore 1.0.9 RELEASE 四件；原生方案换入同提交 RELEASE 无线驱动；保留全部已验证 ACPI/CPU 配置和本机 PlatformInfo。
3. 清理测试组件，逐项核对 Kernel/Add 与文件，运行同版 ocvalidate。两套均返回 0，无配置错误。
4. 在 Mac 桌面创建 `SER5_Formal_EFI_20261129_*` 备份目录：保存旧内置 EFI、旧 U 盘 EFI、旧 ESP 原始镜像、旧 Windows 引导目录、诊断文件和部署报告。备份留在 ESP 之外。
5. 本机 ESP 约 104.9MB，旧文件占用接近 80%。先备份再把已不用的 Microsoft 目录归档到桌面，重新确认剩余空间足够容纳新 EFI 和旧 EFI。
6. 新完整 EFI 先暂存到同一 ESP；校验文件清单和哈希。旧 EFI 改名保留，新 EFI 再改名就位。再次比对，只有外部备份和新副本都确认后才移除旧暂存副本。不是在复制到一半时先删除唯一可启动 EFI。
7. 内置使用 AirportItlwm；U 盘使用 itlwm 救援版，并将该 U 盘 LauncherOption 改为 Disabled。恢复镜像文件保留，诊断目录单独归档。
8. 最后 ESP 使用约 47%，空余约 52MiB。用户拔掉 U 盘正常重启，再检查 AirportItlwm RELEASE UUID、NootedRed、boot-args、网络和错误日志，确认运行的确实是硬盘新版本。

整个部署没有重新分区、格式化 ESP 或抹掉 APFS。现在仓库中的脱敏包是上述工作副本的派生归档；硬盘当前实际个性化 EFI 未被此次脱敏处理覆盖。

## 远程操作的工作方式

当时由 Windows 经局域网 SSH 操作 Mac，用户负责重启并手动选择 UEFI U 盘。先在 macOS“系统设置 → 通用 → 共享”开启远程登录，限定允许的账号；客户端使用 `ssh 用户名@Mac当前地址`。有线换成无线后地址可能变化，先在 Mac 核对，不能把连不上旧地址误当作机器死机。归档不保留真实地址或密码，也不在命令行参数里存密码。

每次试启动后都重新读取 `sw_vers`、`sysctl kern.boottime`、`nvram boot-args`、`kmutil showloaded`，核对预期驱动 UUID，再做网络测试。曾发生 U 盘中途重启后自动回落硬盘的情况，因此“进入桌面了”需要与实际运行配置交叉核对。SSH 部署不会替用户确认 BIOS 选项，也不能远程观察物理接口是否真有声音。

## 使用下载包恢复本机

1. 在另一位置解压模板，按[组装说明](10-public-efi.md)准备完整 EFI。不要直接覆盖工作盘。
2. 从自己的桌面旧备份取出 config.plist，用 `personalize_efi.py` 复制自己的身份字段。该脚本拒绝空身份、不覆盖旧备份，不打印身份值。
3. 运行 `validate_efi.py`，再用包中同版 ocvalidate 检查。静态校验不等于已经启动通过。
4. 把完整 EFI 放到救援 U 盘根目录；在 BIOS 手动选 UEFI U 盘，进入系统后核对实际驱动。必要时让 U 盘 LauncherOption=Disabled。
5. 确认可启动、图形和联网正常后，按下述 ESP 操作部署到内置盘。保留原救援介质和外部备份。

## 手动挂载 ESP 的核对方法

```sh
diskutil list
diskutil info diskXs1
sudo diskutil mount diskXs1
```

`diskXs1` 是占位符，必须替换为当前列出的**内置物理盘 EFI 分区**。本次内置物理盘当时为 disk0，ESP=disk0s1；APFS disk1 是合成容器，不是要写 EFI 的分区。U 盘曾为 disk2，重插后也会变化。按 internal/external、容量、分区类型确认后再复制。挂载后的卷名也可能是 EFI、EFI 1 或 NO NAME，不能一律写死 `/Volumes/EFI`。

在 Finder 确认挂载目标，先把当前 EFI 完整复制到桌面带时间的目录，验证大小和文件数；确保 ESP 空间足够，再复制新整套 EFI。避免同时保留两层 EFI，也不要把压缩包本身当成可引导目录。未完成备份和试启动前不执行删除、格式化或清空 NVRAM。

## 原生无线出问题时回退

1. 插入已经验证的 itlwm 救援 U 盘，从其 UEFI 项进入系统。
2. 如 HeliPort 没自动打开，手动启动；用它联网，或临时接有线。
3. 备份当前内置 AirportItlwm EFI（保留以便继续排查）。
4. 用带自己身份信息的 **完整 itlwm_HeliPort/EFI** 替换内置 EFI，重新验证配置和文件。
5. 重启后确认 `com.zxystd.itlwm` 和真实 itlwm 服务、接口、热点、HTTPS，而不是只看模块名字。确认成功后再拔 U 盘测试硬盘启动。

日用包的 LauncherOption=Full 适合硬盘，USB 救援建议 Disabled。切换方案后短暂连接失败曾发生过；不要因此同时加载两个 kext。若反复发生，先抓日志再决定回退。
