# ShellCrash 规则管理器

图形化管理 ShellCrash 的**自定义策略组**和**自定义规则**——Windows 单文件 exe，双击即用，不用敲命令。

![platform](https://img.shields.io/badge/Windows-10%2F11-2563eb) ![remote](https://img.shields.io/badge/远端-免 python3-059669)

> 这是「ShellCrash 部署器」的配套独立项目，部署器见 [spt11cn/fnos-shellcrash](https://github.com/spt11cn/fnos-shellcrash)。
> 两个程序互不冲突，都只监听本机回环地址。

## 它能做什么

- **安装目录扫描**：自动识别 ShellCrash 装在哪里（默认 `/etc/ShellCrash`），支持手动切换
- **内核当前状态**：运行状态、版本、运行时长、内存 / CPU、代理模式、活跃连接、累计流量、TUN、监听端口、转发与 DNS 模式
- **自定义策略组**：新建 / 删除 select / url-test / fallback / load-balance 策略组，成员可从全部节点下拉选择
- **自定义规则**：添加 / 按行号删除 / 直接编辑整个 `yamls/rules.yaml`，按 `# ===== 分组 =====` 分类显示
- **规则类型不限**：`DOMAIN-SUFFIX` / `DOMAIN-KEYWORD` / `IP-CIDR` / `GEOIP` / `RULE-SET` 都能直接写，`no-resolve` 之类的参数原样保留
- **三道防错校验**：① 加规则时校验目标策略组/节点是否真实存在（还会提示名字最接近的那个），并拦掉 `#`、逗号这类会让内核判废配置的字符；② 规则列表里目标不存在的条目标红并写明原因；③ 删除或改名策略组前，先列出还在引用它的规则，确认后才动手
- **自动备份 + 写入校验**：每次改动前生成带时间戳的 `.bak`，写入后核对字节数
- **一键重启内核**：改完点一下即可生效

## 兼容性

| 设备 | 状态 |
|---|---|
| 飞牛 fnOS（Debian 系，openssh + sudo） | ✅ 支持 |
| iStoreOS / OpenWrt（dropbear，root 免密） | ✅ 已实测（iStoreOS 24.10.2） |
| 小米路由器（官方固件，dropbear，只提供 ssh-rsa 主机密钥） | ✅ 已实测（3.5.1 版 paramiko 已适配） |

**远端不需要 python3、不需要 base64、不需要 curl。** 程序只通过 SSH 执行 `cat` / `printf` / `sed` / `awk` / `sh start.sh`，
外置控制器（默认 `127.0.0.1:9999`）走 SSH `direct-tcpip` 隧道直连，JSON 解析全在 Windows 本地完成。

## 下载

- 本仓库 [`dist/ShellCrashRuleManager.exe`](dist/ShellCrashRuleManager.exe)
- 或到 [Releases](https://github.com/spt11cn/shellcrash-rule-manager/releases) 取最新版（当前 **v2.10**）

校验（可选）：

```cmd
certutil -hashfile ShellCrashRuleManager.exe SHA256
```

v2.10 的 SHA256：`1632fd009d4e815d8445ae52b41f260fae26c8c41646b5d6596a0d13a013a8ce`

## 使用

1. 双击 `ShellCrashRuleManager.exe`，弹出**独立窗口**（基于系统自带 WebView2，不再打开浏览器）
2. 填设备 IP、用户名、密码 → **连接**（OpenWrt / iStoreOS 免密设备密码留空即可）
3. 自动扫描安装目录 → 核对路径是否识别正确（**按目录里的配置文件识别，不看目录名**；错了可在下拉切换或手动填路径）
4. 管理策略组 / 规则，改完点「重启内核使…生效」
5. **关闭窗口即自动退出程序**，不用手动结束进程，也不残留后台进程
6. **重复双击 exe 只会把已有窗口提到前台**，不会开第二个实例

> 窗口模式依赖系统 WebView2 Runtime，Win10 21H2 之后与 Win11 一般自带；缺失时程序会自动回退成浏览器模式，不影响使用。

详细说明见 [`使用说明.md`](使用说明.md)。

## 常见问题：域名规则写了，游戏 / 自建服务还是走直连

`DOMAIN-SUFFIX` 这类规则**只匹配域名**。很多客户端（游戏尤其）是先从接口拿到 `1.2.3.4:31000` 这种**裸 IP:端口**再直连，
这种连接不会命中任何域名规则，最后落到 `MATCH`（漏网之鱼 → 本地直连），代理等于没生效。

给裸 IP 的服务加一条 IP 规则即可（加在 `rules.yaml` 最上面，优先级最高）：

```yaml
- IP-CIDR,148.66.3.117/32,传奇4,no-resolve
- IP-CIDR,172.233.1.168/32,传奇4,no-resolve
```

> `no-resolve` 表示纯 IP 流量不做反查，避免额外 DNS 请求；`/32` 是单个 IP，网段就写 `10.0.0.0/8`。
> 加完记得**重启内核**，再用内核的「活跃连接」或延迟对比确认真的走上了对应策略组。

## 目录结构

```
gui_app.py        本地 HTTP 服务 + 页面 + SSH 执行 + 文件读写 + 控制器隧道
build.py          PyInstaller 打包脚本，产出 dist/ShellCrashRuleManager.exe
使用说明.md        完整使用手册
dist/             打包好的 Windows 单文件 exe
```

## 自己构建

```bash
pip install -r requirements.txt
python build.py
```

## 注意

- 策略组与规则的改动都要**重启内核**才生效；改前会自动备份到同目录 `*.bak.时间戳`。
- **策略组名不要带 `#`，也不要以空格开头结尾。** YAML 里 `#` 前有空格就会被当成注释，留着没空格又会让规则里的组名和实际组名对不上；
  改名或删组后不会自动改引用它的规则，内核下次启动会报 `proxy [xxx] not found` 并退回基础配置启动（详情在 `/tmp/ShellCrash/error.yaml`）。
- 程序只监听 `127.0.0.1`；勾选「记住密码」时用 Windows DPAPI 加密存到 `%APPDATA%\ShellCrashRuleManager\config.json`，换电脑或换 Windows 账号都解不开。

## License

MIT
