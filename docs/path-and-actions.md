---
title: 路径与作用量
description: Euler–Maruyama、FPE 路径积分、Onsager–Machlup 与 MSRJD 作用量。
---

# 路径、离散与作用量

SDE 描述轨迹，FPE 描述密度。路径积分则换一个角度：不去追踪一条确定的轨迹，
而是给每一条可能路径分配一个权重。Euler–Maruyama 把同一件事离散化；
Onsager–Machlup 与 MSRJD 给出两套常见的路径权重语言。

## 0. 漂移的两种输入

网页的漂移项可以用非保守力或标量势指定：

$$
b(x,p)=-\gamma p+F(x)
\qquad\text{或}\qquad
b(x,p)=-\gamma p-\partial_xV(x).
\tag{1}
$$

下面所有公式里的 $b$ 都指这两者之一。在标量势模式下，页面保留
$\partial_xV$ 的导数符号，不在浏览器中做代数展开；这与项目“不做 CAS”的边界一致。
在一维模型中，任意光滑的 $F(x)$ 都可以写成某个势的负导数，因此这里的
“非保守力”首先是一种输入约定；真正的非保守矢量场需要多维模型。

## 1. Euler–Maruyama

把 $[t_i,t_f]$ 分成 $N$ 步，步长

$$
\Delta t=\frac{t_f-t_i}{N},
\qquad
t_n=t_i+n\Delta t,
\qquad
n=0,\dots,N-1.
\tag{2}
$$

Itô SDE 的显式 Euler–Maruyama 格式为

$$
\begin{aligned}
x_{n+1} &= x_n+\frac{p_n}{m}\,\Delta t,\\
p_{n+1} &= p_n+b(x_n,p_n)\,\Delta t
+\sigma\sqrt{\Delta t}\,\xi_n,
\end{aligned}
\tag{3}
$$

其中 $\xi_n$ 是独立同分布的标准正态变量：

$$
\xi_n\overset{\text{iid}}{\sim}\mathcal N(0,1).
\tag{4}
$$

这里用左端点的 $b(x_n,p_n)$，对应 Itô 约定的显式步进。噪声增量
$\sigma\sqrt{\Delta t}\,\xi_n$ 是 $\sigma\,\mathrm{d}W_t$ 的一阶离散；网页只展示
这个格式，不实际生成轨迹。

## 2. FPE 的路径积分

记从 $(x_i,p_i,t_i)$ 到 $(x_f,p_f,t_f)$ 的转移核为

$$
P\bigl(x_f,p_f,t_f\mid x_i,p_i,t_i\bigr).
\tag{5}
$$

由于噪声只进入动量方向，条件在 $p$ 路径上时，$x$ 路径由

$$
\dot x=\frac{p}{m},
\qquad
x(t_i)=x_i,
\qquad
x(t_f)=x_f
\tag{6}
$$

唯一确定。于是可以写成仅对 $p$ 的路径积分：

$$
P\bigl(x_f,p_f,t_f\mid x_i,p_i,t_i\bigr)
=
\int_{p(t_i)=p_i}^{p(t_f)=p_f}
\mathcal D p\;
e^{-S_{\rm OM}[x,p]}.
\tag{7}
$$

这里的 $S_{\rm OM}$ 是下一节的 Onsager–Machlup 作用量，$x$ 通过 (6) 作为
$p$ 的泛函进入。转移核与初值密度给出 FPE 的解：

$$
\rho(x,p,t)
=
\int_{\mathbb R^2}
\rho_0(x_0,p_0)\,
P(x,p,t\mid x_0,p_0,t_0)\,
\mathrm dx_0\,\mathrm dp_0.
\tag{8}
$$

严格地说，(7) 的路径测度还包含归一化因子与退化方向上的 Jacobian；它们不改变
作用量的形式，只改变整体归一化。这里保留物理中常见的“形式路径积分”写法，
重点放在作用量与公式结构的对应上。

## 3. Onsager–Machlup 作用量

对路径 $p(t)$，定义

$$
S_{\rm OM}[x,p]
=
\int_{t_i}^{t_f}\mathrm dt
\left[
\frac{1}{2\sigma^2}
\bigl(\dot p-b(x,p)\bigr)^2
+\frac{1}{2}\partial_p b(x,p)
\right].
\tag{9}
$$

第一项衡量路径偏离确定性漂移的“代价”；第二项来自路径测度从噪声变量变换到
$p$ 变量时的 Jacobian。符号与连续时间约定有关；这里采用与 Itô SDE
$ \mathrm dp=b\,\mathrm dt+\sigma\,\mathrm dW$ 相匹配的写法，因此散度项前是
正号。不同文献可能通过整体符号、边界项或常数吸收它。

在当前模型里，$b=-\gamma p+f(x)$（$f=F$ 或 $f=-\partial_xV$），所以

$$
\partial_pb(x,p)=-\gamma.
\tag{10}
$$

于是散度项是一个常数 $-\frac{\gamma}{2}(t_f-t_i)$，常常被吸收到路径积分的
归一化里。网页仍然显示一般的 $\partial_p b(x,p)$，以便在更换漂移模型时保持
公式的形式正确。

路径权重为 $e^{-S_{\rm OM}}$；在固定端点下，使 $S_{\rm OM}$ 取极值的路径
给出最可能路径的半经典近似。需要注意的是，布朗路径几乎处处不可微，
(9) 中的 $\dot p$ 应理解为在光滑参考路径或离散极限下的形式表达。

## 4. MSRJD 作用量

MSRJD 方法给 SDE 的路径积分引入响应场。记

$$
\phi=(x,p),
\qquad
\hat\phi=(\hat x,\hat p).
\tag{11}
$$

采用 $Z=\int e^{-S}$ 的形式约定，作用量写成

$$
S_{\rm MSRJD}[\phi,\hat\phi]
=
\int_{t_i}^{t_f}\mathrm dt
\left[
\hat x\left(\dot x-\frac{p}{m}\right)
+\hat p\left(\dot p-b(x,p)\right)
-\frac{\sigma^2}{2}\hat p^2
\right],
\tag{12}
$$

并定义形式配分函数

$$
Z
=
\int
\mathcal D x\,\mathcal D p\,
\mathcal D\hat x\,\mathcal D\hat p\;
e^{-S_{\rm MSRJD}}.
\tag{13}
$$

响应场 $\hat x,\hat p$ 的作用是用函数 delta 约束 SDE；高斯噪声的平均给出
$-\frac{\sigma^2}{2}\hat p^2$。对 $\hat p$ 做形式上的消元，会回到
Onsager–Machlup 的平方项，Jacobian 则贡献散度项。不同教材可能使用虚响应场、
$e^{+S}$ 或整体反号；这些约定之间可以互相变换，关键是不要在同一页混用。
本文采用的是实响应场与 $e^{-S}$ 的形式约定。

!!! warning "形式对象"
    (12)–(13) 是形式路径积分，不在浏览器里数值实现。响应场积分、路径测度与
    Jacobian 的严格定义属于随机分析；本项目只保证公式层面的符号对应。

## 5. 四者怎样对应

| 表示 | 关注对象 | 权重/演化 |
| --- | --- | --- |
| Euler–Maruyama | 单条离散轨迹 | 每步高斯噪声 (3) |
| Path Integral | 端点之间的转移核 | $e^{-S_{\rm OM}}$ |
| Onsager–Machlup | 一条光滑参考路径 | $e^{-S_{\rm OM}}$，见 (9) |
| MSRJD | 轨迹与响应场 | $e^{-S_{\rm MSRJD}}$，见 (12) |

其中 Euler–Maruyama 是最直接的可计算近似，路径积分与作用量更适合分析路径权重、
稀有事件和最可能路径，MSRJD 则把同一动力学写成场论形式，便于做微扰与响应函数计算。
它们不替代彼此：一个强调样本，一个强调路径权重，一个强调场论结构。

下一步可以读 [Monte Carlo 与矩](sampling-and-moments.md)，看怎样从 SDE 样本
回到 FPE 的期望，以及位置分布的矩怎样定义和演化。
