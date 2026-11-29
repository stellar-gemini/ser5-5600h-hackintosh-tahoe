# 03 制作 U 盘与安装过程

## 1. 生成基础 EFI

在 Windows 安装 Python，启动 OpCore-Simplify，选择硬件报告并导出，核对 CPU 5600H、核显、AX210、Realtek 有线和 NV1。选择 macOS Tahoe 的基础配置。工具的兼容性列表用于初筛，不能替代启动和功能测试。

首轮无线建议用 **itlwm + HeliPort**，可通过以太网式接口工作，减少原生无线框架适配变量；其扫描/连接由 HeliPort 管理。在工具问是否扫描现有 Wi-Fi 配置时，如选择扫描，SSID 和密码可能写进 kext，分享 EFI 前务必删除。本归档已删除整个 WiFiConfig。

声卡布局当时先使用默认 4；数字是 AppleALC 的 codec 布局标识，不是音量或型号排名。没有声音时根据声卡及实际插孔试布局，不要一次更换许多项。

## 2. USB 映射

用 USBToolBox 在 Windows 逐个插拔 USB2/USB3 设备，核对每个端口的伴随关系与蓝牙内部连接。一般 USB2 外部口类型 0、USB3 Type-A 类型 3、内部蓝牙类型 255；Type-C 根据物理接线和工具提示选类型，不能把所有口设为 255。

生成 `UTBMap.kext`，放进 `EFI/OC/Kexts`。已有 `USBToolBox.kext` 不需要重复拷贝。用 ProperTree 打开 config.plist，按 Ctrl+R 做 OC Snapshot，选择**同一套 EFI 下的 OC 文件夹**，检查 `Kernel → Add` 中两项都启用，USBToolBox 排在 UTBMap 前面，再 Ctrl+S 保存。有 kext 文件但没有 Add 项不代表已加载。检查一致且没有修改时无需额外保存。

## 3. AMD 6 核补丁

ProperTree 可 Ctrl+F 搜索 `cpuid_cores_per_package`，在 Kernel/Patch 展开对应项，核对 Replace（Data，十六进制）。本机四项为：

| 适用内核 | Replace |
| --- | --- |
| 17–18（10.13–10.14） | B80600000000 |
| 19–20（10.15–11） | BA0600000000 |
| 21–22.3（12–13.2） | BA0600000090 |
| 22.4–25（13.3+，含本次 Tahoe） | BA06000000 |

06 是物理核心数。其余 AMD 补丁也必须覆盖实际内核，本次保留了 26.4+ 非单调时间 panic 修复和原工作 PAT 选项。参照 [AMD Vanilla](https://github.com/AMD-OSX/AMD_Vanilla)，不要只修改四个数就假定任何系统都能启动。

## 4. U 盘目录

按 [Dortania 恢复介质说明](https://dortania.github.io/OpenCore-Install-Guide/installer-guide/windows-install.html) 在 Windows 准备 FAT32 U 盘，使用工具包 OpenCore/Utilities/macrecovery 中的脚本下载恢复文件。具体机型/board-id 下载参数应按该版本的说明选择；不要把某一次旧参数说成永久对应最新 Tahoe。

本机能工作的结构是：

```text
U盘根目录/
  EFI/BOOT/BOOTx64.efi
  EFI/OC/OpenCore.efi
  EFI/OC/config.plist
  EFI/OC/ACPI/...
  EFI/OC/Drivers/...
  EFI/OC/Kexts/...
  com.apple.recovery.boot/BaseSystem.dmg
  com.apple.recovery.boot/BaseSystem.chunklist
```

不要嵌套成 EFI/EFI。完整 EFI 必须同时有 BOOT 和 OC。Rufus 格式化会清除所选 U 盘，先按容量确认设备。

## 5. 本机恢复环境的特殊处理

初始启用 NootedRed 的恢复启动滚字后自动重启。本机只有在诊断配置 `02_No_NootedRed` 中**先停用 NootedRed**后才进入恢复界面；同时移除了存在依赖问题的 GenericUSBXHCI。对这台机器，先完成安装再恢复 NootedRed 是已经走通的路径，不代表显卡不受支持。

OpenCore 菜单中的 `32 GB (dmg)` 是本次恢复条目，选择它回车；Windows 是旧系统入口，Reset NVRAM 不是安装器。其他机器条目名称可能不同。

看到语言选择或含“磁盘工具 / 重新安装 macOS / Safari / 从时间机器恢复”的图形界面才算进入恢复环境。先确认键鼠、网络和 NV1；终端运行 `sw_vers` 核对恢复版本。菜单栏“实用工具”可打开终端，主恢复窗口可打开 Safari 检查网络。

`AMFI [non-fatal]`、`fsctl ... error 25`、Preboot 信息或 ARM 专用工具提示不能单独判定为失败原因；判断依据是后续是否进入界面、有无 panic 或明确驱动错误。保存完整重启前视频有助于定位，但 OpenCore 文本日志通常不包含全部 macOS 内核日志。

## 6. 安装到 NV1

本次不保留 Windows。磁盘工具选择“显示所有设备”，按型号和 500GB 容量确认**内置物理 NV1**，备份完成后再抹掉目标盘为 GUID + APFS，随后重新安装 macOS 到该卷。抹掉会永久删除目标盘数据；不要照抄 disk0 编号操作其他机器。

安装会自动重启多次。继续从 U 盘 OpenCore 引导，根据安装阶段选择 `macOS Installer` 或目标 Macintosh HD；不要反复选择最初恢复 dmg 重新安装。10MB/s 下载 15GB 纯传输约 25 分钟，实际还有校验、解压、写盘和多次重启，不能把预计倒计时当作硬性时限。

## 7. 首次设置

停用核显加速时，鼠标与动画明显卡顿是可能的，但不能因此忽略死锁。本机“自动更新 Mac”页面长时间转圈、无法点击，最后用户强制重启后进入桌面。它是本次实际处理经过，不能据此建议安装写盘期间随意断电。

先确认已进入安装好的系统，再按下一章恢复图形加速；白色桌面但图标可见、显存仅 14MB 是当时无加速状态。
