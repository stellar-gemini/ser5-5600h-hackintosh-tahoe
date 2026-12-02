# 08 问题时间线与经验

| 阶段 | 现象 | 判断/处理 | 结果 |
| --- | --- | --- | --- |
| 11-26 工具准备 | Python 下载 iasl 证书失败，继而找不到 ZIP | 补 CA + 官方离线二进制，不关闭 TLS 校验 | 工具继续运行 |
| 配置生成 | 工具判定设备支持到 Tahoe | 只作为初筛；USB 映射、6 核补丁另核对 | 基础 EFI 形成 |
| 11-27 恢复启动 | 滚字后自动重启，末屏多为 launchd/preboot 日志 | 使用诊断对照；停用 NootedRed、去掉错误 USB 驱动 | 进入恢复环境 |
| 安装 | 键鼠、NV1、联网正常 | APFS 安装，不保留旧 Windows | 系统安装完成 |
| 首次设置 | 自动更新页面转圈，鼠标能动但按钮不可用 | 等待后强制重启（本次历史操作） | 进入桌面 |
| 无显卡加速 | 白色背景、14MB、No Kext Loaded | 安装后恢复 NootedRed | Metal 3、1GB，流畅度改善 |
| 内置启动 | BIOS 只有旧 Windows Boot Manager | 核对内置 ESP 全套 EFI，OpenShell 注册 OpenCore | 可脱离 U 盘启动 |
| 11-28 旧无线 | HeliPort 报 itlwm 未运行，但 kmutil 列出模块 | 分清加载与 attach；核对 PCI、IOBSD、断电、日志 | 一般重连手段未解决 |
| 初试原生 | 有开关但立即关闭，wrapper power=0 | DEBUG + DebugEnhancer 抓到 MSI 控制器错误 | 缩小到设备初始化层 |
| ACPI 分析 | AX210 缺 MSI 能力，GPP4 有 GPIO 关/开序列 | 导出 DSDT，制作精确重命名及伴随 SSDT | 同一 itlwm 固件、服务和接口恢复 |
| 测试启动回落 | 手选 U 盘，中途重启，最后进了桌面 | 按 boot-args、二进制 UUID 发现仍是旧硬盘方案 | 重新构建可确认的 USB 测试 |
| 原生重试 | 加相同 GPP4 补丁后能连接 | 验证接口、IPv4/IPv6、下载和开关重连 | 两种方案均可使用 |
| 11-29 稳定化 | 初期有两次无线固件 fatal，后续新启动未复现 | 如实保留历史；不把一次成功当作长期稳定 | 准备 RELEASE 日用包 |
| 睡眠 | 真实系统睡眠后无线需手动重连 | 用户选择禁自动睡眠、仅显示器熄屏 | 明确记录为折中 |
| 正式部署 | 清理测试文件，ESP 较小 | 外部完整备份、暂存、哈希校验、整套替换 | SSD 默认 Airport，USB 旧方案救援 |
| 最终验收 | 拔 U 盘重启 | 核对 RELEASE UUID、NootedRed、无线 HTTPS 与日志 | 用户确认内置启动正常 |

## 重要的诊断边界

1. 末屏最后一行不一定是死因。尤其 AMFI non-fatal、error 25、ARM 工具提示，应结合后续行为和明确驱动错误。
2. OpenCore 日志只覆盖引导的一部分；定位无线需要 DEBUG 驱动的完整 dmesg。DEBUG 测完要清理。
3. 进入桌面不等于测试 EFI 启动成功。自动重启可能回落到另一个启动项；UUID 与 boot-args 是更可靠的追踪依据。
4. PCI 设备存在和模块加载不等于控制器成功初始化；MSI、固件、服务、接口、热点和实际传输应逐层检查。
5. 本次最初 UEFI PCI 采集脚本没得到有效输出；最终证据来自 SysReport/DSDT 和驱动日志。不能声称拿到了不存在的完整 PCI 寄存器转储。
6. 正式包与上传包不同：真实本地 EFI 带本机身份，上传版脱敏并附恢复脚本。二者配置身份字段与 WiFiConfig 哈希自然不同，其余变化见清单。

## 2026-11-30 至 2026-12-01

- 抓取微信收藏触发的 GPU reset，确认 GFX 队列与微信 Metal 辅助进程有关。Nightly 可启动，首次 DP 测试仍复现。
- Metal 验证、普通启动和重启后复测均未再复现。
- 「关于本机」的 APFS 哈希故障与 CPU 名称替换相符。内置 EFI 应用 `revcpu=0` 后重启验证。详见[运行故障记录](runtime-troubleshooting.md)。
