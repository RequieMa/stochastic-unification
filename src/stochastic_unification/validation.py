"""Small, dependency-free validation layer for user supplied LaTeX.

The browser is the final rendering authority (KaTeX reports syntax errors in
the live preview). This module only rejects input that is empty, oversized,
structurally unbalanced, or able to escape the intended inline formula slot.
"""

from __future__ import annotations

import re

MAX_INPUT_LENGTH = 320
MAX_BRACE_DEPTH = 24

# Commands that either create document structure or rely on KaTeX's ``trust``
# mode. User expressions are display-only, so none of these belong here.
BLOCKED_COMMANDS = frozenset(
    {
        "begin",
        "end",
        "href",
        "url",
        "htmlclass",
        "htmlid",
        "htmlstyle",
        "htmldata",
        "includegraphics",
        "input",
        "include",
        "usepackage",
        "def",
        "gdef",
        "edef",
        "newcommand",
        "renewcommand",
        "providecommand",
        "class",
        "style",
        "cssid",
        "tag",
        "label",
        "ref",
        "eqref",
        "hyperref",
        "verb",
        "raisebox",
        "smash",
        "vspace",
        "hspace",
        "kern",
        "mkern",
    }
)

_WRAPPER_PAIRS = (
    ("$$", "$$"),
    ("$", "$"),
    (r"\(", r"\)"),
    (r"\[", r"\]"),
)
_CONTROL_WORD = re.compile(r"\\([A-Za-z]+)")
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")
_CLOSERS = {"(": ")", "[": "]", "{": "}"}


class InvalidInput(ValueError):
    """An expression that cannot safely be placed in the formula."""


def _strip_outer_math(value: str) -> str:
    """Accept pasted ``$...$`` / ``\\(...\\)`` wrappers, return the body."""

    stripped = value.strip()
    for opening, closing in _WRAPPER_PAIRS:
        if (
            stripped.startswith(opening)
            and stripped.endswith(closing)
            and len(stripped) >= len(opening) + len(closing) + 1
        ):
            return stripped[len(opening) : -len(closing)].strip()
    return stripped


def _validate_balanced(value: str) -> None:
    escaped = False
    stack: list[tuple[str, int]] = []
    for index, char in enumerate(value):
        if escaped:
            escaped = False
            continue
        if char == "\\":
            escaped = True
            continue
        if char in _CLOSERS:
            stack.append((char, index))
            if len(stack) > MAX_BRACE_DEPTH:
                raise InvalidInput("公式的嵌套层级过深，请拆分成更简单的表达式。")
        elif char in ")]}":
            if not stack:
                raise InvalidInput(f"公式中存在多余的右括号“{char}”。")
            opening, _ = stack.pop()
            if _CLOSERS[opening] != char:
                raise InvalidInput(
                    f"括号不匹配：左侧为“{opening}”，却以“{char}”闭合。"
                )
    if stack:
        opening, _ = stack[-1]
        raise InvalidInput(f"公式中缺少与“{opening}”配对的右括号。")


def _validate_commands(value: str) -> None:
    for match in _CONTROL_WORD.finditer(value):
        command = match.group(1)
        if command.lower() in BLOCKED_COMMANDS:
            raise InvalidInput(f"不支持命令 \\{command}，输入请使用行内数学表达式。")


def normalize_input_latex(raw: str) -> str:
    """Return a safe, single-line LaTeX expression or raise ``InvalidInput``."""

    if not isinstance(raw, str):
        raise InvalidInput("输入必须是 LaTeX 字符串。")

    value = raw.replace("\r\n", "\n").replace("\r", "\n").strip()
    if not value:
        raise InvalidInput("请先输入一个表达式。")
    if len(value) > MAX_INPUT_LENGTH:
        raise InvalidInput(f"表达式过长（上限 {MAX_INPUT_LENGTH} 字符）。")
    if _CONTROL_CHARS.search(value):
        raise InvalidInput("表达式中包含不可见的控制字符。")

    value = _strip_outer_math(value)
    if not value:
        raise InvalidInput("请先输入一个表达式。")

    # The expression is placed inline inside an equation. Environments,
    # alignment tabs and hard line breaks would break that slot.
    if "\n" in value or "\t" in value:
        raise InvalidInput("请把表达式写成单行 LaTeX。")
    if "&" in value:
        raise InvalidInput("表达式中不能使用对齐符号“&”。")
    if "\\\\" in value:
        raise InvalidInput("表达式中不能使用换行命令“\\\\”。")
    if value.startswith("\\begin") or value.endswith("\\end"):
        raise InvalidInput("表达式必须是行内的，不能使用 LaTeX 环境。")

    _validate_commands(value)
    _validate_balanced(value)
    return value
