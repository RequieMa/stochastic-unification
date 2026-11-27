# Stochastic Unification

一个符号工作台：把同一个欠阻尼 Langevin 漂移场写成八种互相等价的表示——
SDE、Euler–Maruyama、Fokker–Planck、路径积分、Onsager–Machlup 作用量、
MSRJD 作用量、Monte Carlo 估计，以及位置分布的矩。

点击任意一张卡片里的漂移项，输入非保守力 $F(x)$ 或标量势 $V(x)$，
所有含漂移项的公式会同步重写。项目不运行数值求解器，也不假装能解决任意 FPE
的逆问题；目标是把**符号对应**做准确、做可扩展，并把推导写清楚。

## 快速开始

需要 Python 3.12 与 [uv](https://docs.astral.sh/uv/)。

```bash
uv sync
uv run stochastic-unification
```

打开 <http://127.0.0.1:8000>。推导文档位于 <http://127.0.0.1:8000/documentation/>。
启动时会按需自动构建 Zensical 文档。

常用选项：

```bash
uv run stochastic-unification --reload          # Python 改动自动重载
uv run stochastic-unification --port 8080
uv run stochastic-unification --no-docs-build   # 跳过文档构建
```

## 它做什么

一维相空间 $(x,p)$ 上的规范模型是

```math
\begin{aligned}
\mathrm{d}X_t &= \frac{P_t}{m}\,\mathrm{d}t,\\
\mathrm{d}P_t &= b(X_t,P_t)\,\mathrm{d}t+\sigma\,\mathrm{d}W_t.
\end{aligned}
```

漂移项有两种输入语义：

```math
b(x,p)=-\gamma p+F(x)
\qquad\text{或}\qquad
b(x,p)=-\gamma p-\partial_xV(x).
```

前者直接给出非保守力，后者给出标量势并保留 $-\partial_xV$ 的符号形式。两种模式
共享同一个规范漂移 $b$，因此 SDE、FPE、Euler–Maruyama、路径积分与作用量不会分叉。

对应的 Fokker–Planck 方程是

```math
\partial_t\rho
=-\partial_x\!\left[\frac{p}{m}\rho\right]
-\partial_p\!\left[b\rho\right]
+\frac{\sigma^2}{2}\partial_p^2\rho .
```

## 八种表示

| 卡片 | 内容 |
| --- | --- |
| Langevin Equation | 连续时间 Itô SDE |
| Euler–Maruyama | 显式时间离散 |
| Fokker–Planck Equation | 概率密度前向演化 |
| Path Integral for FPE | 转移核的路径积分表示 |
| Onsager–Machlup Action | 路径权重 $e^{-S_{\rm OM}}$ |
| MSRJD Action | 响应场场论作用量 |
| Monte Carlo for FPE | 用 SDE 样本估计 FPE 期望 |
| Moments of x(t) | 位置边际密度、均值、方差与高阶矩 |

所有公式都由后端同一份规范漂移渲染。网页不执行数值积分、不生成样本、不做 CAS；
Euler–Maruyama 与 Monte Carlo 以公式形式展示。

## 三层结构

| 层 | 技术 | 位置 |
| --- | --- | --- |
| 后端 / API | Python + FastAPI + Pydantic | `src/stochastic_unification/` |
| 前端 | 静态 HTML/CSS/JS + 本地 KaTeX | `web/` |
| 文档 | Zensical + Markdown + KaTeX | `docs/`、`zensical.toml` |

前端不硬编码公式文本。API 返回带类型的公式片段（`math` / `drift`），浏览器只负责
渲染与编辑；新方程系统通过后端注册表接入，见
[构建与扩展](docs/architecture.md)。

## API

```http
GET  /api/systems
GET  /api/systems/underdamped-langevin
POST /api/systems/underdamped-langevin/render
```

请求示例：

```json
{
  "mode": "potential",
  "input_latex": "\\frac12 kx^2",
  "edited_from": "om-action"
}
```

`mode` 为 `force` 或 `potential`。输入会经过长度、括号、环境和危险命令校验；
KaTeX 在浏览器里提供实时预览与最终语法检查。

## 文档与测试

```bash
uv run zensical serve -a 127.0.0.1:8001   # 文档预览：/documentation/
uv run zensical build                     # 构建到 site/
uv run pytest
uv run ruff check .
```

文档包含：

- SDE → FPE 的完整 Itô 推导；
- Euler–Maruyama、路径积分、OM 与 MSRJD 作用量；
- Monte Carlo 估计与位置的矩、矩演化；
- 漂移输入模式、符号约定与边界条件；
- API 取用与新增表示系统的代码路径。

## 当前范围

- 一维位置—动量相空间；
- 常质量、常噪声、加性 Itô 噪声，只进入动量方程；
- 漂移输入为非保守力 $F(x)$ 或标量势 $V(x)$，不做导数展开；
- 八种表示都是符号模板，不包含实际数值模拟。

后续可以加入过阻尼极限、高维扩散、乘性噪声、时间依赖驱动，以及真正运行
Euler–Maruyama / Monte Carlo 的数值模式。注册表已经为这些扩展留出入口，但每个
新系统仍需要自己的数学假设、校验规则与推导文档。

## 第三方资源

[KaTeX](https://katex.org/) 以本地静态资源形式随项目分发（MIT License，见
`web/assets/katex/LICENSE` 与 `docs/assets/katex/LICENSE`）。
