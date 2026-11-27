"""Underdamped Langevin dynamics across trajectory, density and path pictures."""

from __future__ import annotations

from stochastic_unification.schemas import (
    DriftMode,
    DriftModeView,
    DriftView,
    EquationView,
    ParameterView,
    SystemView,
)

from .base import EquationSystem, drift, equation_card, math, registry

MODES = [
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
]


def attach_drift(card: EquationView, latex: str) -> EquationView:
    """Fill the editable slots after the card skeleton has been declared."""

    for line in card.lines:
        for segment in line.segments:
            if segment.kind == "drift":
                segment.latex = latex
    return card


def canonical_drift(mode: DriftMode, input_latex: str) -> str:
    """Place the chosen force model into the shared drift field."""

    if mode == "force":
        if input_latex.startswith("-"):
            return rf"-\gamma p - {input_latex[1:].lstrip()}"
        if input_latex.startswith("+"):
            return rf"-\gamma p + {input_latex[1:].lstrip()}"
        return rf"-\gamma p + {input_latex}"
    if mode == "potential":
        return rf"-\gamma p - \partial_x\!\left[{input_latex}\right]"
    raise ValueError(f"Unsupported drift mode: {mode}")


class UnderdampedLangevin(EquationSystem):
    id = "underdamped-langevin"
    ordinal = "01"
    title = "Underdamped Langevin"
    display_title = "欠阻尼系统"
    subtitle = "位置—动量相空间中的随机演化"
    description = (
        "同一组欠阻尼动力学的轨迹、密度、路径积分、作用量、采样与矩表示。"
        "漂移项可以用非保守力 F(x) 或标量势 V(x) 指定。"
    )
    default_mode: DriftMode = "force"
    default_inputs = {
        "force": "F(x)",
        "potential": "V(x)",
    }

    def render(
        self,
        input_latex: str,
        mode: DriftMode,
        edited_from: str | None = None,
    ) -> SystemView:
        drift_latex = canonical_drift(mode, input_latex)
        mode_label = next(item.label for item in MODES if item.id == mode)
        input_symbol = next(item.symbol for item in MODES if item.id == mode)

        sde = equation_card(
            id="sde",
            role="sde",
            eyebrow="SDE",
            title="Langevin Equation",
            accent="jade",
            lines=[
                {
                    "label": "位置",
                    "segments": [
                        math(r"\mathrm{d}x_t = \frac{p_t}{m}\,\mathrm{d}t"),
                    ],
                },
                {
                    "label": "动量",
                    "segments": [
                        math(r"\mathrm{d}p_t = \bigl("),
                        drift(),
                        math(r"\bigr)\,\mathrm{d}t+\sigma\,\mathrm{d}W_t"),
                    ],
                },
            ],
        )

        euler = equation_card(
            id="euler-maruyama",
            role="euler-maruyama",
            eyebrow="SDE · 离散",
            title="Euler–Maruyama",
            accent="jade",
            lines=[
                {
                    "label": "位置",
                    "segments": [
                        math(r"x_{n+1}=x_n+\frac{p_n}{m}\,\Delta t"),
                    ],
                },
                {
                    "label": "动量",
                    "segments": [
                        math(r"p_{n+1}=p_n+\bigl("),
                        drift(),
                        math(
                            r"\bigr)\,\Delta t+\sigma\sqrt{\Delta t}\,\xi_n"
                        ),
                    ],
                },
                {
                    "label": "噪声",
                    "segments": [
                        math(r"\xi_n\overset{\text{iid}}{\sim}\mathcal N(0,1)"),
                    ],
                },
            ],
        )

        fpe = equation_card(
            id="fpe",
            role="fpe",
            eyebrow="FPE",
            title="Fokker–Planck Equation",
            accent="ochre",
            lines=[
                {
                    "label": "输运",
                    "segments": [
                        math(
                            r"\partial_t\rho=-\partial_x\!\left[\frac{p}{m}\rho\right]"
                        ),
                    ],
                },
                {
                    "label": "漂移 · 扩散",
                    "indent": True,
                    "segments": [
                        math(r"-\partial_p\bigl["),
                        drift(),
                        math(
                            r"\bigr]\rho+\frac{\sigma^2}{2}\,\partial_p^2\rho"
                        ),
                    ],
                },
            ],
        )

        path_integral = equation_card(
            id="path-integral",
            role="path-integral",
            eyebrow="FPE · 路径",
            title="Path Integral for FPE",
            accent="ochre",
            lines=[
                {
                    "label": "转移核",
                    "segments": [
                        math(
                            r"P\bigl(x_f,p_f,t_f\mid x_i,p_i,t_i\bigr)"
                            r"=\int_{p(t_i)=p_i}^{p(t_f)=p_f}\mathcal D p\;"
                            r"e^{-S_{\rm OM}[x,p]}"
                        ),
                    ],
                },
                {
                    "label": "约束",
                    "segments": [
                        math(
                            r"\dot x=\frac{p}{m},\qquad x(t_i)=x_i,"
                            r"\quad x(t_f)=x_f"
                        ),
                    ],
                },
            ],
        )

        onsager_machlup = equation_card(
            id="onsager-machlup",
            role="om-action",
            eyebrow="ACTION",
            title="Onsager–Machlup Action",
            accent="ochre",
            lines=[
                {
                    "label": "平方项",
                    "segments": [
                        math(
                            r"S_{\rm OM}[x,p]=\int_{t_i}^{t_f}dt\;"
                            r"\frac{1}{2\sigma^2}\Bigl(\dot p-\bigl("
                        ),
                        drift(),
                        math(r"\bigr)\Bigr)^2"),
                    ],
                },
                {
                    "label": "散度项",
                    "segments": [
                        math(
                            r"+\frac{1}{2}\int_{t_i}^{t_f}dt\;"
                            r"\partial_p b(x,p)"
                        ),
                    ],
                },
            ],
        )

        msrjd = equation_card(
            id="msrjd",
            role="msrjd-action",
            eyebrow="ACTION",
            title="MSRJD Action",
            accent="ochre",
            lines=[
                {
                    "label": "响应",
                    "segments": [
                        math(
                            r"S_{\rm MSRJD}[\phi,\hat\phi]="
                            r"\int_{t_i}^{t_f}dt\;"
                            r"\hat x\Bigl(\dot x-\frac{p}{m}\Bigr)"
                        ),
                    ],
                },
                {
                    "label": "漂移项",
                    "segments": [
                        math(
                            r"+\int_{t_i}^{t_f}dt\;"
                            r"\hat p\Bigl(\dot p-\bigl("
                        ),
                        drift(),
                        math(r"\bigr)\Bigr)"),
                    ],
                },
                {
                    "label": "噪声项",
                    "segments": [
                        math(
                            r"-\frac{\sigma^2}{2}"
                            r"\int_{t_i}^{t_f}dt\;\hat p^2"
                        ),
                    ],
                },
            ],
        )

        monte_carlo = equation_card(
            id="monte-carlo",
            role="monte-carlo",
            eyebrow="FPE · 采样",
            title="Monte Carlo for FPE",
            accent="jade",
            lines=[
                {
                    "label": "经验测度",
                    "segments": [
                        math(
                            r"\rho_t^N(x,p)=\frac{1}{N}\sum_{i=1}^{N}"
                            r"\delta\bigl(x-x_t^{(i)}\bigr)\,"
                            r"\delta\bigl(p-p_t^{(i)}\bigr)"
                        ),
                    ],
                },
                {
                    "label": "估计量",
                    "segments": [
                        math(
                            r"\mathbb E_{\rho_t}[O]\approx\frac{1}{N}"
                            r"\sum_{i=1}^{N}O\bigl(x_t^{(i)},p_t^{(i)}\bigr)"
                        ),
                    ],
                },
                {
                    "label": "样本",
                    "segments": [
                        math(
                            r"\bigl\{(x_t^{(i)},p_t^{(i)})\bigr\}_{i=1}^{N}"
                            r"\ \text{from Euler–Maruyama}"
                        ),
                    ],
                },
            ],
        )

        moments = equation_card(
            id="moments",
            role="moments",
            eyebrow="OBSERVABLE",
            title="Moments of x(t)",
            accent="jade",
            lines=[
                {
                    "label": "边缘",
                    "segments": [
                        math(
                            r"\rho_x(x,t)=\int_{\mathbb R}\rho(x,p,t)\,dp"
                        ),
                    ],
                },
                {
                    "label": "n 阶矩",
                    "segments": [
                        math(
                            r"M_n(t)=\int_{\mathbb R}x^n\rho_x(x,t)\,dx"
                        ),
                    ],
                },
                {
                    "label": "均值 · 方差",
                    "segments": [
                        math(
                            r"\mu_t=M_1(t),\qquad "
                            r"\operatorname{Var}(x_t)=M_2(t)-\mu_t^2"
                        ),
                    ],
                },
                {
                    "label": "演化",
                    "segments": [
                        math(
                            r"\frac{\mathrm d}{\mathrm dt}\mu_t"
                            r"=\frac{1}{m}\langle p\rangle_t,\qquad "
                            r"\frac{\mathrm d}{\mathrm dt}\operatorname{Var}(x_t)"
                            r"=\frac{2}{m}\operatorname{Cov}(x_t,p_t)"
                        ),
                    ],
                },
            ],
        )

        equations = [
            sde,
            euler,
            fpe,
            path_integral,
            onsager_machlup,
            msrjd,
            monte_carlo,
            moments,
        ]
        for card in equations:
            attach_drift(card, drift_latex)

        return SystemView(
            id=self.id,
            ordinal=self.ordinal,
            phase="Phase 01",
            title=self.title,
            display_title=self.display_title,
            subtitle=self.subtitle,
            description=self.description,
            equations=equations,
            drift=DriftView(
                mode=mode,
                input_latex=input_latex,
                latex=drift_latex,
                label=mode_label,
                input_symbol=input_symbol,
                modes=MODES,
                edited_from=edited_from,
            ),
            parameters=[
                ParameterView(symbol="m", name="质量", note="动量 p = m v"),
                ParameterView(symbol="σ", name="噪声幅度", note="D = σ² / 2"),
                ParameterView(symbol="ρ", name="概率密度", note="ρ(x, p, t)"),
            ],
        )


registry.register(UnderdampedLangevin())

__all__ = ["UnderdampedLangevin", "canonical_drift"]
