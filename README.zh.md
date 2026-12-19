# NovaSolver Studio

**让 AI 比较设计方案，也让它说明哪些结论还缺少证据。**

在本机免费进行结构、传热和流体仿真。NovaSolver Studio 是开源软件，可独立使用，也可通过 MCP 连接 AI 助手。

[English](README.md) · [日本語](README.ja.md) ·
**[在浏览器中试用（无需安装）](https://novasolver.jp/studio/demo/?lang=zh)** ·
[下载 Windows / Linux 版](https://github.com/novasolver/novasolver-studio/releases/latest) ·
[novasolver.jp/zh/studio](https://novasolver.jp/zh/studio/)（GitHub 访问不稳定时，安装包也可从该页面下载）

[**连接 Claude Code、Codex 或 Qwen Code**](docs/QUICKSTART.zh-CN.md)

## 演示｜AI 如何比较三种支架方案

[观看 40 秒视频](https://novasolver.jp/studio/video/novasolver-studio-design-loop-zh.mp4)　AI 在 SolidCraft 中建模，用 Studio 分析了三种方案。由于均未通过网格收敛检查，AI 暂未判定任何方案合格。

[![AI 在 SolidCraft 中建模支架并在 Studio 中分析，因网格检查未通过而没有判定为合格](assets/readme/design-loop.gif)](https://novasolver.jp/studio/video/novasolver-studio-design-loop-zh.mp4)

## 动手试试｜载荷翻倍后，加高梁能让挠度恢复原值吗？

**接近原值。** 载荷翻倍时，自由端挠度也翻倍。将截面高度增加 5 mm 后，挠度与初始值的差异缩小到 3% 以内。

| 载荷 (N) | 高度 (mm) | FEM (mm) | 理论值 (mm) | 相对偏差 |
|---:|---:|---:|---:|---:|
| 1000 | 20 | 0.9755 | 0.9831 | -0.77% |
| 2000 | 20 | 1.9511 | 1.9661 | -0.77% |
| 2000 | 25 | 1.0031 | 1.0110 | -0.77% |

通过 MCP 运行 Studio 0.8.0 内置线性有限元求解器得到的预览结果。钢制悬臂梁长 200 mm、宽 20 mm，参考值来自铁木辛柯梁理论。本例未检查网格收敛性及设计安全性。

<details>
<summary>展开并复制给 AI 的提示词</summary>

[**连接 Claude Code、Codex 或 Qwen Code**](docs/QUICKSTART.zh-CN.md)

```text
用默认模板新建钢制悬臂梁，固定 x0 面，长度 200 mm，宽度 20 mm。
在 x1 面施加向下（−Z）的总力。
分别建立三个算例，（载荷，截面高度）为（1000 N，20 mm）、（2000 N，20 mm）、（2000 N，25 mm）。
先验证每个算例的输入，再运行预览。
用 mm 对比自由端挠度和理论值，列出带正负号的百分比偏差，并说明哪些检查尚未完成。
保留已有算例不变。
```

</details>

## 演示｜加密齿轮网格并对照手算结果

![AI 设置齿轮轮齿算例、求解、三次加密网格并与手算比较](assets/readme/studio-demo.gif)

*AI 对轮齿进行仿真，加密网格并与手算结果对比。GCI 1.5% 仅表示此例的网格敏感性。*

## 特点

- 用三级网格和 GCI 估计结果对网格尺寸的敏感性。内置示例还可与解析解或文献值对照。载荷、约束和设计安全性需另行检查。
- **在本机求解。** 使用云端 AI 时，对话和工具返回的信息会发送给 AI 服务商。仅数值模式可排除图片。 [docs/PRIVACY.md](docs/PRIVACY.md)
- **免费使用正规求解器。** 结构和传热用 CalculiX，流动和水冷用 OpenFOAM®，内置 FEM 数秒出结果。界面支持中文、日文、英文。
- **37 个类型化的 MCP 工具，不执行 shell。** AI 只填写算例表，求解器输入由 Studio 生成；AI 的修改实时显示在界面中，可以撤销。

## 验证示例

| 算例 | 对比对象 | Studio |
|---|---|---|
| 悬臂梁端部挠度 | 梁理论（弯曲＋剪切） | −0.9% |
| 圆柱与平板接触压力 | Hertz 线接触 | −0.04%（0.7） |
| 球体阻力 | Schiller–Naumann | +0.3%（OpenFOAM®） |
| 水冷板 | 热平衡 | 0.03% |

完整的验证列表（含容差和网格收敛列）随每个版本以 `docs/VALIDATION.md` 发布。

## 功能

结构（线性静力、模态、塑性和大变形非线性、屈曲、接触、疲劳）、热传导与热应力、静电场、直流电流与焦耳热，
内部流动、外部流动、水冷（共轭传热）。可导入 STEP / IGES / BREP / STL。另有 [Blender 插件](integrations/blender/)、
3D 打印强度检查（PLA/PETG/ABS，按打印方向计算考虑层间薄弱的安全系数并给出最佳方向）、ParaView VTU / CSV / 可打印 HTML 报告导出，以及带 `.nscase` 文件关联的安装程序。

安装与 MCP 客户端设置见 [README（英文）](README.md#use-it-from-an-ai-assistant-mcp--ai-アシスタントから使う)。

许可证：GPL-3.0。OpenFOAM® 是 OpenCFD Ltd. 的注册商标，本软件未经 OpenCFD 认可。
