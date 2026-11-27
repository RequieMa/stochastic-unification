---
title: 构建与扩展
description: 项目结构、API、八种表示的扩展方式与测试。
---

# 构建与扩展

这是三件东西的组合：一个纯 Python 的符号模型与 API、一个无需打包的静态前端、
以及一份 Zensical 文档。三者共享同一套约定，但公式不写死在 JavaScript 里。

## 运行

需要 Python 3.12 与 [uv](https://docs.astral.sh/uv/)。

```bash
uv sync
uv run stochastic-unification
```

打开 <http://127.0.0.1:8000>。启动时会检查 `docs/` 与 `zensical.toml` 是否比
`site/` 更新；如有必要，会自动构建文档。文档位于 `/documentation/`。

常用命令：

```bash
# 只启动 API / 网页，不重建文档
uv run stochastic-unification --no-docs-build

# 文档预览：/documentation/
uv run zensical serve -a 127.0.0.1:8001

# 构建静态文档
uv run zensical build

# 测试与静态检查
uv run pytest
uv run ruff check .
```

## 目录结构

```text
.
├── src/stochastic_unification/
│   ├── api.py              # JSON 路由
│   ├── app.py              # FastAPI 组装、静态文件、文档挂载
│   ├── schemas.py          # 前端契约（Pydantic）
│   ├── validation.py       # 用户 LaTeX 输入的安全校验
│   ├── __main__.py         # CLI、文档自动构建
│   └── systems/
│       ├── base.py         # EquationSystem + 注册表
│       └── underdamped.py  # 当前八种表示
├── web/
│   ├── index.html          # 静态页面
│   └── assets/
│       ├── app.js          # 渲染、编辑、模式切换
│       ├── styles.css
│       └── katex/          # 本地 KaTeX，无 CDN 依赖
├── docs/                   # Zensical 源文件
├── tests/
├── zensical.toml
└── pyproject.toml
```

## API

### 列出系统

```http
GET /api/systems
```

```json
{
  "systems": [
    {
      "id": "underdamped-langevin",
      "ordinal": "01",
      "title": "Underdamped Langevin",
      "subtitle": "位置—动量相空间中的随机演化",
      "status": "available"
    }
  ],
  "default_system": "underdamped-langevin",
  "phase": "Phase 01"
}
```

### 取得初始模型

```http
GET /api/systems/underdamped-langevin
```

返回的 `equations` 是带类型的公式行，而不是一整段 HTML。每个 `FormulaSegment`
标成 `math` 或 `drift`；前端只负责渲染这两种片段，不知道 Fokker–Planck、
路径积分或 MSRJD 的数学结构。这样，新增表示时不需要把数学写进 JavaScript。

`drift` 同时描述当前输入和规范漂移：

```json
{
  "mode": "force",
  "input_latex": "F(x)",
  "latex": "-\\gamma p + F(x)",
  "label": "非保守力 F(x)",
  "input_symbol": "F",
  "symbol": "b",
  "arguments": ["x", "p"],
  "modes": [
    {"id": "force", "label": "非保守力 F(x)", "symbol": "F", "default_latex": "F(x)"},
    {"id": "potential", "label": "标量势 V(x)", "symbol": "V", "default_latex": "V(x)"}
  ],
  "edited_from": null
}
```

`latex` 是所有卡片实际使用的规范漂移。`input_latex` 才是编辑器里展示的
\(F\) 或 \(V\)。在标量势模式下：

```json
{
  "mode": "potential",
  "input_latex": "\\frac12 kx^2",
  "latex": "-\\gamma p - \\partial_x\\!\\left[\\frac12 kx^2\\right]",
  "label": "标量势 V(x)"
}
```

### 改写漂移输入

```http
POST /api/systems/underdamped-langevin/render
Content-Type: application/json

{
  "mode": "potential",
  "input_latex": "\\frac12 kx^2",
  "edited_from": "om-action"
}
```

`edited_from` 只记录这次编辑从哪张卡片发起，不参与数学计算；模式切换时会传
`null`。服务端会：

1. 去掉粘贴时可能带上的 `$...$`、`$$...$$`、`\(...\)` 或 `\[...\]` 外壳；
2. 拒绝空表达式、超过 320 字符的输入、未闭合括号、对齐符与环境；
3. 拒绝 `\href`、`\includegraphics`、`\newcommand` 等越界命令；
4. 根据 `mode` 组合规范 $b$，再写进所有 `drift` 片段。

KaTeX 的最终语法检查发生在浏览器的实时预览里；如果服务端接受了结构合法但
KaTeX 不支持的公式，页面会显示可读的错误而不是让公式区域崩溃。

## 前端契约

页面只消费 `EquationView` 列表：

- `role` 用于标记卡片和编辑来源；
- `accent` 选择 `jade` / `ochre`；
- `lines[].segments[]` 中 `kind=drift` 的位置会变成可编辑按钮；
- `drift.modes[]` 控制上方的输入模式与默认值；
- 点击按钮后，编辑器只编辑当前模式的 `drift.input_latex`，提交同一个
  `POST /render`。

当前八张卡片：

```text
sde             Langevin Equation
euler-maruyama  Euler–Maruyama
fpe             Fokker–Planck Equation
path-integral   Path Integral for FPE
om-action       Onsager–Machlup Action
msrjd-action    MSRJD Action
monte-carlo     Monte Carlo for FPE
moments         Moments of x(t)
```

网格是两列响应式布局；卡片高度由同一行中最高的卡片决定。编辑器打开时，网格
切回自然高度，避免另一张卡片被拉出大片空白。

## 新增一组方程

注册表是唯一的扩展入口。一个系统声明元数据、默认输入和渲染逻辑：

```python
from stochastic_unification.schemas import (
    DriftModeView,
    DriftView,
    SystemView,
)
from stochastic_unification.systems.base import (
    EquationSystem,
    equation_card,
    math,
    registry,
)


class MySystem(EquationSystem):
    id = "my-system"
    ordinal = "02"
    title = "My representation"
    display_title = "新的表示"
    subtitle = "一句话描述"
    description = "稍长一点的模型说明。"
    default_mode = "force"
    default_inputs = {"force": "F(x)", "potential": "V(x)"}

    def render(self, input_latex, mode, edited_from=None):
        if mode == "potential":
            drift_latex = rf"-\gamma p-\partial_x\!\left[{input_latex}\right]"
            label = "标量势 V(x)"
            symbol = "V"
        else:
            drift_latex = rf"-\gamma p+{input_latex}"
            label = "非保守力 F(x)"
            symbol = "F"

        card = equation_card(
            id="main",
            role="my-card",
            eyebrow="MODEL · 变体",
            title="My representation",
            accent="jade",  # jade / ochre
            lines=[
                {
                    "label": "主项",
                    "segments": [
                        math(r"\mathcal{M} = "),
                        {"kind": "drift", "latex": drift_latex},
                        math(r" + \cdots"),
                    ],
                }
            ],
        )
        return SystemView(
            id=self.id,
            ordinal=self.ordinal,
            phase="Phase 02",
            title=self.title,
            display_title=self.display_title,
            subtitle=self.subtitle,
            description=self.description,
            equations=[card],
            drift=DriftView(
                mode=mode,
                input_latex=input_latex,
                latex=drift_latex,
                label=label,
                input_symbol=symbol,
                modes=[
                    DriftModeView(
                        id="force",
                        label="非保守力 F(x)",
                        symbol="F",
                        default_latex="F(x)",
                    ),
                    DriftModeView(
                        id="potential",
                        label="标量势 V(x)",
                        symbol="V",
                        default_latex="V(x)",
                    ),
                ],
                edited_from=edited_from,
            ),
            parameters=[],
        )


registry.register(MySystem())
```

然后在 `systems/__init__.py` 中导入该模块，让注册发生。前端会通过
`/api/systems` 发现可用系统并打开默认项，随后渲染该系统返回的 `equations`。
新增卡片如果只使用现有的 `math` / `drift` 片段、`jade` / `ochre` 强调色和
`force` / `potential` 两种输入模式，就不需要改 JavaScript 或 CSS。

如果新系统引入新的可编辑对象、新的模式或新的卡片语义，需要同步扩展：

- `schemas.py` 中的 `DriftMode` 或新增的 segment 类型；
- 前端编辑器与 `serialize` 请求格式；
- 对应 CSS 与来源标签；
- 文档和测试。

## 设计约束

### 一个规范对象

所有表示都由同一个 `drift.latex` 渲染。编辑任意一张含漂移项的卡片，或切换
漂移输入模式，都走同一个 `POST /render`。因此不会出现“SDE 已更新、路径权重
仍是旧公式”的状态。

### 数学在服务端，呈现在前端

公式模板属于 `EquationSystem.render()`；前端只消费 `FormulaLine` 与
`FormulaSegment`。文档独立写作，不从网页运行时抓取内容。这样，网页保持轻量，
数学变更可以通过测试和文档审阅来约束。

### 不做隐式化简

系统不会把 \(-\partial_p(b\rho)\) 展开成
\(-b\partial_p\rho-(\partial_p b)\rho\)，也不会对势函数 \(V\) 求导或化简用户输入。
公式保持可辨认，符号位置不会在化简中丢失。转换的核心是**结构位置**；如果未来
需要展开，应当把它作为明确的展示选项。

### 安全边界

用户输入只进入 KaTeX 渲染槽，不进入 HTML。服务端拒绝会改变文档结构的命令；
前端以 `trust: false` 渲染，并保留可读的错误状态。长度、括号和字符集的检查
在 `validation.py` 中，便于测试和复用。

## 测试

当前测试覆盖：

- 默认模型包含八张卡片，且所有 `drift` 片段来自同一个规范 \(b\)；
- 非保守力与标量势模式分别产生正确的规范漂移；
- 编辑 OM、FPE 等不同来源时响应一致；
- 空输入、未闭合括号、环境、对齐符、越界命令的拒绝；
- `$...$` 外壳的规范化；
- 未知系统、无效模式与静态资源路由；
- 文档未构建时的占位页。

```bash
uv run pytest
```

## 下一阶段

当前结构为后续扩展留了位置，但不应假装已经支持它们。可能的方向包括：

- 过阻尼 / Smoluchowski 极限；
- 高维相空间与一般扩散矩阵；
- 乘性噪声和 Itô–Stratonovich 选择；
- 时间依赖的漂移或外部驱动；
- 更多可观测量表示，例如概率流、线性响应或关联函数；
- 真正的数值 Monte Carlo / Euler–Maruyama 运行器（当前只展示公式）。

每一类扩展都需要新的数学假设、新的校验规则和相应的推导文档。注册表负责发现，
但不替代数学。
