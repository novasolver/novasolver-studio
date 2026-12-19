# Check your first AI simulation against beam theory

[日本語](QUICKSTART.ja.md) · [简体中文](QUICKSTART.zh-CN.md) · [Try the browser demo](https://novasolver.jp/studio/demo/?lang=en)

Start with a built-in cantilever. Compare the simulated tip displacement with a hand calculation without uploading a CAD file. The solver runs locally. Results and images included in chat reach your AI provider.

## Choose one client

Install the client, Python 3.10+ and [uv](https://docs.astral.sh/uv/getting-started/installation/). The first connection downloads dependencies. Run only the block for your client.

### [Claude Code](../plugins/novasolver-studio/README.md)

Install from the NovaSolver GitHub marketplace. Restart Claude Code and check `/mcp`.

```sh
claude plugin marketplace add https://github.com/novasolver/novasolver-studio.git
claude plugin install novasolver-studio@novasolver
```

### [Codex](../docs/CODEX_MCP.md)

Run `codex mcp list` first. Skip the add command if already configured. Restart Codex and check `/mcp`.

```sh
codex mcp add novasolver-studio -- uvx novasolver-studio==0.8.0 mcp
```

### [Qwen Code](../docs/QWEN_CODE.md)

Run in a test project. Check the server status in the final command.

```sh
qwen extensions install https://github.com/novasolver/novasolver-studio:novasolver-studio --ref main --scope project
qwen extensions list
qwen mcp list
```

## Paste into your assistant

> Run environment_check. Create a fresh cantilever template case. Show material, geometry, loads, units and supports. Validate inputs before running a preview. Compare tip displacement in mm with the analytical reference for that run and show the relative error. Report solver completion, numerical convergence and mesh convergence separately. Mark missing evidence as unchecked. Leave existing cases unchanged.

If you only see a tool list, look for a new case and run ID to confirm execution. Check units, load direction and mesh refinement before drawing conclusions. A preview cannot establish design safety.

[Privacy](PRIVACY.md) · [Desktop downloads](https://github.com/novasolver/novasolver-studio/releases/latest)

## Check the three loads and sections in the [README](../README.md)

Use the force F in N and section height h in mm. For the first case, 1000 N and 20 mm give a theoretical tip deflection d of 0.9831 mm. The signed difference is 100 × (FEM / d − 1), calculated before rounding. Results can vary with the mesh and solver.

```text
L = 200 mm    b = 20 mm    E = 205000 N/mm²    nu = 0.30
G = E / (2 * (1 + nu))     k = 10 * (1 + nu) / (12 + 11 * nu)
A = b * h                 I = b * h³ / 12
d = F * L³ / (3 * E * I) + F * L / (k * G * A)
```
