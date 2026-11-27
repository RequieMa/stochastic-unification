---
title: 概览
description: 同一个欠阻尼 Langevin 漂移场的八种表示。
---

<p class="su-kicker">Stochastic Unification · 符号工作台</p>

# 一组动力学，多种表示

<p class="su-lede">
同一个欠阻尼 Langevin 漂移场，可以写成随机微分方程、概率密度的前向方程、
Euler–Maruyama 离散格式、路径积分、两类作用量、Monte Carlo 估计，
以及位置分布的各阶矩。这里的任务不是数值求解，而是把这些公式放在同一张纸上，
并保证它们指向同一个漂移场。
</p>

<div class="su-equation-pair" markdown>
<div>
<p class="su-label">Underdamped SDE</p>

$$
\begin{aligned}
\mathrm{d}X_t &= \frac{P_t}{m}\,\mathrm{d}t,\\
\mathrm{d}P_t &= b(X_t,P_t)\,\mathrm{d}t+\sigma\,\mathrm{d}W_t.
\end{aligned}
$$

</div>
<div>
<p class="su-label">Fokker–Planck</p>

$$
\partial_t\rho
=-\partial_x\!\left[\frac{p}{m}\rho\right]
-\partial_p\!\left[b\rho\right]
+\frac{\sigma^2}{2}\,\partial_p^2\rho.
$$

</div>
</div>

## 工作台里有什么

| 卡片 | 表示的内容 |
| --- | --- |
| **Langevin Equation** | 连续时间 SDE，描述单条轨迹 |
| **Euler–Maruyama** | Itô SDE 的显式时间离散 |
| **Fokker–Planck Equation** | 概率密度 $\rho(x,p,t)$ 的前向演化 |
| **Path Integral for FPE** | 转移核的路径积分表示 |
| **Onsager–Machlup Action** | 路径权重 $e^{-S_{\rm OM}}$ 中的作用量 |
| **MSRJD Action** | 引入响应场后的场论作用量 |
| **Monte Carlo for FPE** | 用 SDE 样本估计 FPE 的期望 |
| **Moments of x(t)** | 位置边缘分布 $\rho_x(x,t)$ 的均值、方差与高阶矩 |

八张卡片共享同一个漂移场。点击任何一张卡片里的高亮漂移项，都会打开同一个
规范输入的编辑器；保存后，所有含漂移项的公式同步重写。

## 漂移项的两种输入

当前模型把摩擦项和位置力分开，位置力有两种指定方式：

<div class="su-equation-pair" markdown>
<div>
<p class="su-label">Nonconservative force</p>

$$
b(x,p)=-\gamma p+F(x)
$$

</div>
<div>
<p class="su-label">Scalar potential</p>

$$
b(x,p)=-\gamma p-\partial_xV(x)
$$

</div>
</div>

网页上的 “非保守力 / 标量势” 切换只改变输入语义，不改变下面的数学链条：
FPE、路径积分、作用量与矩始终使用同一个 $b$。标量势模式不会在浏览器里展开
$\partial_xV$；页面保留导数符号，以免把任意 LaTeX 变成不可控的代数运算。

!!! note "一维模型中的命名"
    在一维中，任意光滑的 $F(x)$ 都可以形式上写成某个 $V(x)$ 的负导数。
    “非保守力”在这里表示**输入方式**：直接给出力函数，而不要求先构造势。
    到了多维、真正的非保守矢量场，这个区别才具有更实质的动力学含义。

## 范围和约定

- 一维位置—动量相空间，常质量 $m$，常噪声幅度 $\sigma$；
- 加性 Itô 噪声，只进入动量方程；
- 概率密度归一化，边界项在无穷远处衰减；
- 所有路径积分与作用量都采用文档中明确写出的符号约定；
- 网页不运行数值积分、不生成样本，也不展开或化简用户输入的代数式。

完整假设见[模型约定](assumptions.md)。若想先看 SDE 怎样变成 FPE，从
[SDE → FPE](derivation.md) 开始；路径积分与作用量在
[路径与作用量](path-and-actions.md)；Monte Carlo 和矩在
[Monte Carlo 与矩](sampling-and-moments.md)。

## 阅读路径

<div class="su-index" markdown>
<a class="su-index-card" href="derivation/">
<small>Derivation</small>
<strong>SDE → FPE 的推导 →</strong>
</a>
<a class="su-index-card" href="path-and-actions/">
<small>Path picture</small>
<strong>Euler、路径积分与作用量 →</strong>
</a>
<a class="su-index-card" href="sampling-and-moments/">
<small>Observables</small>
<strong>Monte Carlo 与矩 →</strong>
</a>
<a class="su-index-card" href="architecture/">
<small>Engineering</small>
<strong>构建与扩展 →</strong>
</a>
</div>

## 一句话总结

SDE 给出轨迹，FPE 给出密度；路径积分与作用量给出路径权重；Euler–Maruyama 与
Monte Carlo 给出可计算的近似；矩则把密度投影成一组可读的数字。它们不是八个
彼此独立的世界，而是同一个漂移场的八种语言。
