import pytest

from stochastic_unification.validation import InvalidInput, normalize_input_latex


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        (r"  F(x)  ", "F(x)"),
        (r"$-k x$", r"-k x"),
        (r"$$\frac{x}{m}$$", r"\frac{x}{m}"),
        (r"\(\sin(kx)\)", r"\sin(kx)"),
        (r"\[\tanh(x)\]", r"\tanh(x)"),
        (r"\left\{x\right\}", r"\left\{x\right\}"),
        (r"\operatorname{diag}(0,\sigma^2)", r"\operatorname{diag}(0,\sigma^2)"),
        (r"x[0] + \frac{f(x)}{m}", r"x[0] + \frac{f(x)}{m}"),
    ],
)
def test_normalizes_accepted_input(raw, expected):
    assert normalize_input_latex(raw) == expected


@pytest.mark.parametrize(
    ("raw", "fragment"),
    [
        ("", "请先输入"),
        ("   ", "请先输入"),
        ("$  $", "请先输入"),
        ("x & y", "对齐符号"),
        ("x \\\\ y", "换行命令"),
        (r"\begin{aligned}x=1\end{aligned}", "LaTeX 环境"),
        (r"\href{https://example.com}{x}", "不支持命令"),
        (r"\includegraphics{x.png}", "不支持命令"),
        ("x^{2", "配对"),
        ("x}", "多余"),
        ("x \\left( y", "配对"),
        ("x\x00y", "控制字符"),
        ("x" * 321, "过长"),
    ],
)
def test_rejects_invalid_input(raw, fragment):
    with pytest.raises(InvalidInput) as error:
        normalize_input_latex(raw)
    assert fragment in str(error.value)


def test_rejects_non_string_input():
    with pytest.raises(InvalidInput):
        normalize_input_latex(None)  # type: ignore[arg-type]


def test_closing_before_opening_is_rejected():
    with pytest.raises(InvalidInput, match="括号不匹配"):
        normalize_input_latex(r"x ( y ]")
