---
title: Monte Carlo 与矩
description: 从 SDE 样本估计 FPE 的期望，以及位置分布的各阶矩。
---

# Monte Carlo 与矩

FPE 给出完整的概率密度，但在实际计算中，我们往往只关心少数几个数：
某个可观测量的期望、位置的均值、方差，或者更高阶的矩。Monte Carlo 从 SDE
样本侧逼近这些量；矩的语言则把密度投影到一组低维统计量上。

## 1. 从 SDE 样本到 FPE 的期望

设从初始密度 $\rho_0$ 独立抽取 $N$ 条轨迹，用 Euler–Maruyama 推进到时刻 $t$：

$$
\bigl(x_t^{(i)},p_t^{(i)}\bigr)_{i=1}^{N}.
\tag{1}
$$

对应的经验测度是

$$
\rho_t^N(x,p)
=
\frac{1}{N}
\sum_{i=1}^{N}
\delta\bigl(x-x_t^{(i)}\bigr)\,
\delta\bigl(p-p_t^{(i)}\bigr).
\tag{2}
$$

对任意测试函数 $O(x,p)$，FPE 的期望用样本平均估计：

$$
\mathbb E_{\rho_t}[O]
=
\int O(x,p)\,\rho(x,p,t)\,\mathrm dx\,\mathrm dp
\;\approx\;
\frac{1}{N}
\sum_{i=1}^{N}
O\bigl(x_t^{(i)},p_t^{(i)}\bigr)
\;\equiv\;
\widehat{\mathbb E}_N[O].
\tag{3}
$$

这就是网页 “Monte Carlo for FPE” 卡片的内容。它不是直接在网格上解 FPE，
而是利用 FPE 与 SDE 的等价性，用轨迹样本表示密度的弱作用。若 $O$ 的方差有限，
标准误差通常按 $N^{-1/2}$ 缩小。

!!! note "实现边界"
    网页只展示估计量与样本格式，不实际生成轨迹。Euler–Maruyama 卡片给出
    离散格式；真正运行时还需要初始采样、随机数生成、步长选择和统计误差控制。

## 2. 位置分布的矩

这里 $p$ 是动量，因此不把概率密度也记作 $p$。相空间密度是 $\rho(x,p,t)$，
位置边缘密度定义为

$$
\rho_x(x,t)
=
\int_{\mathbb R}\rho(x,p,t)\,\mathrm dp.
\tag{4}
$$

位置的第 $n$ 阶原点矩为

$$
M_n(t)
=
\langle x^n\rangle_t
=
\int_{\mathbb R}x^n\,\rho_x(x,t)\,\mathrm dx.
\tag{5}
$$

均值与方差分别是

$$
\mu_t
=
M_1(t),
\qquad
\operatorname{Var}(x_t)
=
M_2(t)-\mu_t^2.
\tag{6}
$$

更高阶的矩，例如偏度，可以用标准化中心矩表示：

$$
\operatorname{Skew}(x_t)
=
\frac{\bigl\langle (x_t-\mu_t)^3\bigr\rangle}
{\operatorname{Var}(x_t)^{3/2}}.
\tag{7}
$$

网页上的 “Moments of x(t)” 卡片展示 (4)–(6) 以及下面的演化方程；一般 $n$ 阶矩
覆盖了“均值、方差……”这一族对象。

## 3. 矩的演化

由 SDE 的 $x$ 方程 $\mathrm dx_t=(p_t/m)\mathrm dt$ 和 Itô 公式（这里只有
$p$ 方向有噪声，$x$ 是有限变差项），

$$
\mathrm d(x_t^n)
=
\frac{n}{m}x_t^{n-1}p_t\,\mathrm dt
\qquad(n\ge 1).
\tag{8}
$$

在边界项消失的假设下取期望：

$$
\frac{\mathrm d}{\mathrm dt}M_n(t)
=
\frac{n}{m}
\bigl\langle x_t^{n-1}p_t\bigr\rangle.
\tag{9}
$$

特别地，均值满足

$$
\frac{\mathrm d}{\mathrm dt}\mu_t
=
\frac{1}{m}\langle p\rangle_t,
\tag{10}
$$

而方差的导数可以用协方差表示：

$$
\frac{\mathrm d}{\mathrm dt}\operatorname{Var}(x_t)
=
\frac{2}{m}\operatorname{Cov}(x_t,p_t).
\tag{11}
$$

(9) 暴露出一个重要的闭合问题：$x$ 的 $n$ 阶矩依赖 $x^{n-1}p$ 的混合矩。
仅凭位置的低阶矩无法一般地解出高阶矩；漂移 $b$ 正是通过联合分布
$\rho(x,p,t)$ 以及这些混合矩进入演化的。因此，网页的矩卡片不假装给出一个
有限维封闭系统，而是展示定义和精确的层级关系。

## 4. 与 Monte Carlo 的关系

Monte Carlo 很自然地给出矩估计。令

$$
\hat\mu_N
=
\frac{1}{N}\sum_{i=1}^{N}x_t^{(i)},
\qquad
\widehat{\operatorname{Var}}_N(x_t)
=
\frac{1}{N}\sum_{i=1}^{N}
\bigl(x_t^{(i)}-\hat\mu_N\bigr)^2,
\tag{12}
$$

则 $\hat\mu_N$ 与 $\widehat{\operatorname{Var}}_N$ 分别是 (6) 中均值和方差的
样本版本。更高阶矩可以把 $x^n$ 或 $(x-\hat\mu_N)^n$ 放进 (3) 的估计量里。

矩方法与 Monte Carlo 方法的适用场景不同：

- 若只关心少数低阶矩，并且有合适的闭合近似，可以直接研究矩方程；
- 若关心完整分布或强非线性、非高斯行为，Monte Carlo 通常更直接；
- 若关心最可能路径或稀有事件，路径积分与作用量更合适。

三种视角都从同一个 $b$ 出发，但输出的是不同层次的信息。

## 5. 定义小结

| 对象 | 定义 |
| --- | --- |
| 边缘密度 | $\rho_x(x,t)=\int\rho(x,p,t)\,\mathrm dp$ |
| $n$ 阶矩 | $M_n(t)=\int x^n\rho_x(x,t)\,\mathrm dx$ |
| 均值 | $\mu_t=M_1(t)$ |
| 方差 | $\operatorname{Var}(x_t)=M_2(t)-\mu_t^2$ |
| 矩演化 | $\dot M_n=\frac{n}{m}\langle x^{n-1}p\rangle$ |

这些式子不含对用户输入的直接求导或化简，只把 $b$ 的效果留给联合分布
$\rho(x,p,t)$。这正是“转换公式”和“求解模型”之间的边界。
