# 用 AI 复核一次悬臂梁仿真

[日本語](QUICKSTART.ja.md) · [English](QUICKSTART.en.md) · [浏览器演示（英文）](https://novasolver.jp/studio/demo/?lang=en)

无需上传 CAD 文件。使用内置悬臂梁模板，比较仿真结果和理论值。算例保存在本机。发送到聊天中的数值和图片会传给模型服务商。

## 选择一个客户端

先安装对应的客户端、Python 3.10+ 和 [uv](https://docs.astral.sh/uv/getting-started/installation/)。首次连接需要下载依赖。仅运行下方与你的客户端对应的一组命令。

### [Claude Code](../plugins/novasolver-studio/README.md)

从 NovaSolver 的 GitHub 市场安装。重启 Claude Code 后检查 `/mcp`。

```sh
claude plugin marketplace add https://github.com/novasolver/novasolver-studio.git
claude plugin install novasolver-studio@novasolver
```

### [Codex](../docs/CODEX_MCP.md)

先运行 `codex mcp list`。如果已经配置，请跳过添加命令。重启 Codex 后检查 `/mcp`。

```sh
codex mcp add novasolver-studio -- uvx novasolver-studio==0.8.0 mcp
```

### [Qwen Code](../docs/QWEN_CODE.md)

在测试项目中运行，查看最后一条命令返回的服务器状态。

```sh
qwen extensions install https://github.com/novasolver/novasolver-studio:novasolver-studio --ref main --scope project
qwen extensions list
qwen mcp list
```

## 发送给助手

> 先运行 environment_check。用 cantilever 模板新建算例，列出材料、尺寸、载荷、单位和约束。验证输入后运行 preview。比较同一次运行的梁端位移和理论值，列出相对误差。分别报告求解状态、数值收敛和网格收敛。缺少证据时标明未检查。不要修改已有算例。

如果只看到工具列表，请确认返回了新的算例和运行编号。检查单位、载荷方向和网格细化结果。预览不能证明设计安全。

[隐私说明](PRIVACY.md) · [下载桌面版](https://github.com/novasolver/novasolver-studio/releases/latest)

## 复核 [README](../README.zh.md) 中的三个算例

载荷 F 用 N，截面高度 h 用 mm。第一组为 1000 N 和 20 mm，理论挠度 d 为 0.9831 mm。相对偏差为 100 × (FEM / d − 1)，用舍入前的数据计算。求解器和网格会影响结果。

```text
L = 200 mm    b = 20 mm    E = 205000 N/mm²    nu = 0.30
G = E / (2 * (1 + nu))     k = 10 * (1 + nu) / (12 + 11 * nu)
A = b * h                 I = b * h³ / 12
d = F * L³ / (3 * E * I) + F * L / (k * G * A)
```
