---
title: 从 SDE 到 Fokker–Planck
description: 欠阻尼 Langevin 方程怎样变成概率密度的前向演化方程。
---

# 从 SDE 到 Fokker–Planck

网页工作台里的表示不是彼此独立的规则。它们描述同一个相空间流：一张跟随单条轨迹，
另一张跟随轨迹的概率密度。下面把 SDE → FPE 这条纽带完整写出来；路径积分、
作用量与矩则在后续页面展开。

## 0. 先把对象写清楚

固定一维位置 $x$ 与动量 $p$，质量 $m>0$，噪声幅度 $\sigma>0$。考虑

$$
\begin{aligned}
\mathrm{d}X_t &= \frac{P_t}{m}\,\mathrm{d}t,\\
\mathrm{d}P_t &= b(X_t,P_t)\,\mathrm{d}t+\sigma\,\mathrm{d}W_t,
\end{aligned}
\tag{1}
$$

其中 $W_t$ 是一维标准 Wiener 过程。这里的噪声是加性的：$\sigma$ 不依赖状态，
而且只进入动量方程。漂移场 $b(x,p)$ 由网页中选择的力模型组合而成：

$$
b(x,p)=
\begin{cases}
-\gamma p+F(x), & \text{非保守力输入},\\[2pt]
-\gamma p-\partial_xV(x), & \text{标量势输入}.
\end{cases}
$$

标量势模式保留 $\partial_xV$ 的符号形式，不在浏览器中做代数求导；无论选哪一种，
下游的 FPE、路径积分和作用量都只使用同一个 $b$。

记相空间点 $z=(x,p)$，SDE 的漂移向量为

$$
A(z)=\begin{pmatrix}p/m\\ b(x,p)\end{pmatrix},
\qquad
G=\begin{pmatrix}0\\ \sigma\end{pmatrix}.
\tag{2}
$$

那么 $(1)$ 可以紧凑地写成 $\mathrm{d}Z_t=A(Z_t)\,\mathrm{d}t+G\,\mathrm{d}W_t$。

!!! note "约定"
    全文采用 Itô 积分。由于噪声幅度为常数，Itô 与 Stratonovich 情形在漂移项上
    没有修正差异；这一点在[模型约定](assumptions.md)里有更完整的说明。

## 1. 单条轨迹的 Itô 展开

取一个足够光滑的测试函数 $f(x,p)$，沿轨迹计算 $\mathrm{d}f(X_t,P_t)$。
Itô 公式比普通链式法则多出一个二阶项；在这里只有动量方向有噪声，因此

$$
\begin{aligned}
\mathrm{d}f(X_t,P_t)
&=\left[\frac{P_t}{m}\partial_x f+b\,\partial_p f
+\frac{\sigma^2}{2}\partial_p^2 f\right]\mathrm{d}t
+\sigma\,\partial_p f\,\mathrm{d}W_t\\
&=\mathcal{L}f\,\mathrm{d}t+\sigma\,\partial_p f\,\mathrm{d}W_t,
\end{aligned}
\tag{3}
$$

其中定义了生成元

$$
\mathcal{L}f
=\frac{p}{m}\partial_x f+b(x,p)\,\partial_p f
+\frac{\sigma^2}{2}\partial_p^2 f.
\tag{4}
$$

$\mathcal{L}$ 只作用于空间变量；时间 $t$ 通过 $X_t,P_t$ 进入。取期望后，
随机积分的期望为零，于是

$$
\frac{\mathrm{d}}{\mathrm{d}t}\mathbb{E}\!\left[f(X_t,P_t)\right]
=\mathbb{E}\!\left[\mathcal{L}f(X_t,P_t)\right].
\tag{5}
$$

这一步还没有出现密度。密度会在下一步通过“对测试函数积分”登场。

## 2. 从期望到密度

设 $Z_t$ 的概率密度为 $\rho(x,p,t)$。只要边界项消失（例如 $\rho$ 在相空间
边界上足够快地衰减），期望可以写成

$$
\mathbb{E}\!\left[\mathcal{L}f(Z_t)\right]
=\int_{\mathbb{R}^2}\mathcal{L}f(x,p)\,\rho(x,p,t)\,\mathrm{d}x\,\mathrm{d}p.
\tag{6}
$$

另一方面，

$$
\frac{\mathrm{d}}{\mathrm{d}t}\mathbb{E}\!\left[f(Z_t)\right]
=\int_{\mathbb{R}^2}f(x,p)\,\partial_t\rho(x,p,t)\,\mathrm{d}x\,\mathrm{d}p.
\tag{7}
$$

现在把 $\mathcal{L}$ 的导数从 $f$ 移到 $\rho$ 上。做两次分部积分（假设边界项
消失）：

$$
\begin{aligned}
\int f\,\partial_t\rho
&=\int\left[
\frac{p}{m}(\partial_x f)\rho+b(\partial_p f)\rho
+\frac{\sigma^2}{2}(\partial_p^2 f)\rho
\right]\\
&=\int f\left[
-\partial_x\!\left(\frac{p}{m}\rho\right)
-\partial_p(b\rho)
+\frac{\sigma^2}{2}\partial_p^2\rho
\right].
\end{aligned}
\tag{8}
$$

这里用到了 $\partial_p^2 f$ 的两次分部积分。式 $(8)$ 对任意测试函数 $f$ 都成立，
所以方括号内的量必须为零。这就是 Fokker–Planck 方程：

$$
\boxed{
\partial_t\rho
=-\partial_x\!\left[\frac{p}{m}\rho\right]
-\partial_p\!\left[b(x,p)\rho\right]
+\frac{\sigma^2}{2}\partial_p^2\rho
}
\tag{9}
$$

这正是网页 FPE 卡片里的守恒形式。

## 3. 概率流写法

把 $(9)$ 写成守恒律：

$$
\partial_t\rho+\partial_x J_x+\partial_p J_p=0,
\tag{10}
$$

其中

$$
J_x=\frac{p}{m}\rho,
\qquad
J_p=b(x,p)\rho-\frac{\sigma^2}{2}\partial_p\rho.
\tag{11}
$$

$J_x$ 是位置方向的运动学输运，$J_p$ 则包含漂移 $b\rho$ 与噪声带来的扩散修正
$-\frac{\sigma^2}{2}\partial_p\rho$。把 $(11)$ 代回 $(10)$，就得到 $(9)$。

这个写法也解释了为什么 FPE 的漂移项长得像“散度”：它不是单独一个 $b$，
而是概率流 $b\rho$ 的散度 $-\partial_p(b\rho)$。

## 4. 编辑的究竟是哪一个对象

这是整个工具最容易被误解的一点。

网页高亮的是漂移场 $b$，但编辑器里的**输入**不是 $b$ 本身，而是：

- 非保守力模式下的力函数 $F(x)$；
- 标量势模式下的势函数 $V(x)$。

后端把它们组合成同一个规范漂移 $b$ 后再填入所有公式。这样做有三个直接后果：

- 在 FPE 侧点击时，编辑的仍然是 $b$ 的位置，而不是整个 $-\partial_p(b\rho)$；
- 标量势模式只把 $-\partial_xV$ 放进公式，不实际展开 $V$ 的导数；
- 任意一张含漂移项的卡片都能打开同一个编辑器，保存后所有卡片一起更新。

如果 $b$ 依赖 $p$，乘积法则会把它展开为

$$
-\partial_p(b\rho)
=-b\,\partial_p\rho-(\partial_p b)\rho.
\tag{12}
$$

网页选择保留紧凑的 $-\partial_p(b\rho)$，因为把 $b$ 放回这个位置就已经完成了精确的
符号转换。是否展开只是显示选择，不是数学上的不同。这也呼应了项目的范围：
**不做代数化简或求解，只维护对象之间的正确对应。**

| 你在哪里点击 | 你输入的 | 系统写入的 $b$ | 其他公式 |
| --- | --- | --- | --- |
| SDE、FPE、Euler–Maruyama、OM、MSRJD 的漂移项 | $F(x)$ | $-\gamma p+F(x)$ | FPE、路径权重、采样定义等同步使用同一个 $b$ |
| 同一位置，模式切到标量势 | $V(x)$ | $-\gamma p-\partial_xV(x)$ | 不展开导数，所有含 $b$ 的位置一起更新 |

路径积分卡片本身不重复写 $b$，而是引用 $S_{\rm OM}$；它的具体权重由 OM 卡片
中的漂移项决定。

## 5. 反方向唯一吗？

从 SDE 到 FPE 是唯一的：给定漂移 $A$ 与扩散矩阵 $GG^{\mathsf T}$，
密度方程由生成元的伴随唯一确定。

反过来则没有这么简单。即便只考虑形如 $(1)$ 的方程，若给定一个 FPE，要恢复
SDE，至少还需要：

1. 选择噪声矩阵 $G$ 的形式（噪声进入哪个方向、是否乘性）；
2. 固定 Itô 或 Stratonovich 解释；
3. 处理 $b$ 的积分常数与边界条件；
4. 排除不属于该 ansatz 的 FPE（例如位置方向也有扩散的方程）。

因此，转换器不是任意 FPE 的逆问题求解器。它固定一个明确的欠阻尼 ansatz，
把 $b$ 作为规范对象、把 $F$ 或 $V$ 作为规范输入，从而让各表示在实践中保持一致。
以后扩展新系统时，也必须声明自己的规范输入，而不是假装所有 FPE 都能唯一地反推成
同一个 SDE。

## 6. 用一个稳态解核对符号

取标量势情形。这正是网页的 “标量势 V(x)” 模式：

$$
b(x,p)=-\gamma p-\partial_xV(x),
\qquad
\sigma^2=2\gamma m k_BT,
\tag{13}
$$

其中 $\gamma>0$ 是摩擦系数，$V$ 是势能。此时 Gibbs–Boltzmann 密度

$$
\rho_\infty(x,p)
\propto\exp\!\left[-\frac{1}{k_BT}
\left(\frac{p^2}{2m}+V(x)\right)\right]
\tag{14}
$$

应当满足 $\partial_t\rho_\infty=0$。用概率流检查：记 $\beta=1/(k_BT)$，

$$
J_x=\frac{p}{m}\rho_\infty,
\qquad
J_p=-V'(x)\rho_\infty.
\tag{15}
$$

这里用到了 $\partial_p\rho_\infty=-\beta(p/m)\rho_\infty$，以及
$\sigma^2/2=\gamma m k_BT$。于是

$$
\partial_xJ_x+\partial_pJ_p
=-\beta V'\frac{p}{m}\rho_\infty
+\beta V'\frac{p}{m}\rho_\infty=0.
\tag{16}
$$

这个检查同时验证了 $(9)$ 中扩散系数的位置、$-\partial_p(b\rho)$ 的符号，
以及位置力 $-\partial_xV$ 的方向。若把摩擦项或噪声系数写错，$(16)$ 通常不会自动归零。

## 小结

整条链条可以压缩成三行：

$$
\text{SDE drift } b
\;\longrightarrow\;
\text{generator }\mathcal{L}
\;\longrightarrow\;
\text{adjoint equation }(9).
$$

本页给出中间那一步。工作台还把同一个 $b$ 送进 Euler–Maruyama、路径积分、
Onsager–Machlup 作用量、MSRJD 作用量、Monte Carlo 与矩的定义；这些扩展表示在
[路径与作用量](path-and-actions.md)与 [Monte Carlo 与矩](sampling-and-moments.md)
中展开。

下一步可以读[模型约定](assumptions.md)，看看这些公式依赖哪些正则性与边界条件；
或者读[构建与扩展](architecture.md)，了解怎样把这套结构扩展到新的方程族。
