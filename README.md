# wrtbox

OpenWrt 25.12 / ImmortalWrt 25.12 的 sing-box APK Feed。

下面的 Feed 配置命令只会写入 Feed 并执行 `apk update`，不会安装、升级或降级 sing-box。

## 目录

- [推荐使用顺序](#推荐使用顺序)
- [MiChongs 频道](#michongs-频道)
- [获取 Feed](#获取-feed)
  - [Pages 直连](#pages-直连)
  - [GitHub Raw 直连](#github-raw-直连)
  - [gh-proxy 获取脚本](#gh-proxy-获取脚本)
- [安装、升级和降级](#安装升级和降级)
- [常用命令](#常用命令)
- [脚本行为](#脚本行为)
- [支持架构](#支持架构)

## 推荐使用方式

### MiChongs 频道

`michongs` 提供 [MiChongs/sing-box](https://github.com/MiChongs/sing-box/releases) 的 Smart + eBPF 内核。核心包只包含 `/usr/bin/sing-box`，不提供独立的启动脚本。打包时校验 GitHub 发布文件摘要及上游 `SHA256SUMS`，再使用 wrtbox 的密钥签名。

| OpenWrt 架构 | 上游构建 | 设备示例 |
| --- | --- | --- |
| `aarch64_generic` | `linux-arm64-musl-ebpf` | R2S |
| `x86_64` | `linux-amd64-ebpf` | N100 |

从打包修订版 `-r1` 起，MiChongs 与官方核心包声明相同的依赖。安装或升级核心时，APK 会自动补齐 `ca-bundle`、`firewall4`、`kmod-inet-diag`、`kmod-nft-queue` 和 `kmod-tun`。请确保系统软件源提供与当前内核匹配的模块。仅切换频道或刷新索引不会安装依赖。

带 eBPF 的构建也可以运行普通 TUN 配置。使用 eBPF 入站仍需满足 [MiChongs 的内核要求](https://michongs.github.io/sing-box/zh-Hans/docs/manual/misc/ebpf-kernel-requirements/)。

切换频道后先检查候选版本。最后一个参数也可换成 `auto`、`direct` 或 `server`。

```sh
wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- michongs ghproxy
apk policy sing-box
```

三个频道的软件包都叫 `sing-box`。切换 Feed 只刷新索引，其他软件源或已有版本约束可能影响安装结果。首次安装可用 `apk add sing-box`。已安装时先用 `apk upgrade --simulate sing-box` 检查，确认选中 MiChongs 后再运行 `apk upgrade sing-box`。如果当前安装的官方版本更高，普通升级不会自动降级。切回官方内核前请先移除配置中的 Smart、eBPF 等专属功能。

频道包含预发布版，按版本号选取两个架构都具备 eBPF 包和校验清单的版本。例如 `v1.15.0-beta.4-xiaobaf14g.3` 打包为 `1.15.0_beta4_p3-r1`，其中 `_p3` 表示 MiChongs 第三次修订，`-r1` 是 wrtbox 的打包修订号。需要归档时在 `archive-feed` 工作流中填入不带 `v` 的完整上游版本，如 `1.15.0-beta.4-xiaobaf14g.3`。

## 获取 Feed

始终优先使用 `ghproxy`：

```sh
wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- stable ghproxy
```

这条命令会配置 Feed 并执行 `apk update`，不会安装或升级 sing-box。

### 安装或更新

首次安装：

```sh
apk add sing-box
```

更新：

```sh
apk upgrade sing-box
```

如果 `ghproxy` 不可用：

首次安装使用 `server` 获取 Feed：

```sh
wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- stable server
```

然后安装：

```sh
apk add sing-box
```

sing-box 已经运行后，使用 `direct` 获取 Feed：

```sh
wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- stable direct
```

然后更新：

```sh
apk upgrade sing-box
```

使用 `auto` 时，脚本会按以下顺序选择：

```text
ghproxy → direct（sing-box 已运行）→ server（首次安装）
```

## 获取 Feed

Feed 脚本的来源有三种，三种方式执行的脚本功能相同。命令中的 `stable`、`beta` 或 `michongs` 选择 sing-box 发布频道，`auto`、`server`、`ghproxy`、`direct` 选择 APK 下载来源。

### Pages 直连

#### Stable

- `auto`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- stable auto
  ```

- `server`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- stable server
  ```

- `ghproxy`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- stable ghproxy
  ```

- `direct`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- stable direct
  ```

#### Beta

- `auto`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- beta auto
  ```

- `server`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- beta server
  ```

- `ghproxy`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- beta ghproxy
  ```

- `direct`

  ```sh
  wget -O - https://wrtbox.pages.dev/feed.sh | ash -s -- beta direct
  ```

### GitHub Raw 直连

#### Stable

- `auto`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable auto
  ```

- `server`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable server
  ```

- `ghproxy`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable ghproxy
  ```

- `direct`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable direct
  ```

#### Beta

- `auto`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta auto
  ```

- `server`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta server
  ```

- `ghproxy`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta ghproxy
  ```

- `direct`

  ```sh
  wget -O - https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta direct
  ```

### gh-proxy 获取脚本

这里的 `gh-proxy.com` 只用于获取 `feed.sh`；脚本执行后，APK 下载来源仍由最后的 `auto`、`server`、`ghproxy` 或 `direct` 参数决定。

#### Stable

- `auto`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable auto
  ```

- `server`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable server
  ```

- `ghproxy`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable ghproxy
  ```

- `direct`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- stable direct
  ```

#### Beta

- `auto`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta auto
  ```

- `server`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta server
  ```

- `ghproxy`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta ghproxy
  ```

- `direct`

  ```sh
  wget -O - https://gh-proxy.com/https://raw.githubusercontent.com/Oterea/wrtbox/main/scripts/feed.sh | ash -s -- beta direct
  ```

## 安装、升级和降级

配置 Feed 后，单独执行安装或升级命令。

安装或解除版本约束：

```sh
apk add sing-box
```

升级：

```sh
apk upgrade sing-box
```

降级到归档版本：

```sh
apk add sing-box=1.14.3-r0
```

### 注意事项：从归档版本恢复升级

安装指定版本后，`sing-box` 会保留版本约束。之后如果要升级到最新版，先执行下面的命令解除约束：

```sh
apk add sing-box
```

然后再执行：

```sh
apk upgrade sing-box
```

也可以在 LuCI 软件包页面点击“更新列表”，再点击安装或升级。

## 常用命令

更新所有 Feed 索引：

```sh
apk update
```

查看 sing-box 当前安装版本和可用版本：

```sh
apk policy sing-box
```

查看已安装的 sing-box 包：

```sh
apk list -I 'sing-box*'
```

查看 sing-box 详细信息：

```sh
apk info -a sing-box
```

模拟升级，不修改系统：

```sh
apk upgrade --simulate -v sing-box
```

查看当前启用的 Feed：

```sh
cat /etc/apk/repositories.d/customfeeds.list
```

查看 sing-box 的版本约束：

```sh
grep -n 'sing-box' /etc/apk/world
```

查看 APK 下载过程：

```sh
apk fetch -vv -o /tmp/apk-test sing-box
```

## 归档版本

归档 Feed：

```text
https://wrtbox-archive.pages.dev/openwrt-25.12/1.14.3/aarch64_generic/packages.adb
```

指定安装：

```sh
apk add sing-box=1.14.3-r0
```

安装指定版本后，如需恢复升级，请先按[注意事项](#注意事项从归档版本恢复升级)解除版本约束。

## 脚本行为

脚本文件：

```text
scripts/feed.sh
```

脚本只修改 `/etc/apk/repositories.d/customfeeds.list` 中属于 wrtbox 的行：

```text
wrtbox.pages.dev
wrtbox.czuouo.workers.dev
```

启用或注释的 wrtbox 行都会被识别并重写，其他 Feed 不修改。

## 支持架构

```text
aarch64_generic
x86_64
```
