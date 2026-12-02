"""On-screen calculations whose arithmetic is checked before anything renders.

A business breakdown lives or dies on its sums. A scene may show a ``calc``
card (``పాలు 24 L × ₹62 = −₹1,488``) and the closing scene may be a ``ledger``
that totals the day. Every row's expression is evaluated from its own numbers
and must equal the amount it shows (to the rupee, or to the shown decimals); a
ledger's rows must add up to its total. A wrong sum is a script error, not a
frame someone notices later.

``in_tally`` rows are cash-box moves: they read with a sign (``−₹1,488``,
``+₹6,000``) and, in the script check, must add up to the scene's tally change.
Other rows (a per-cup cost, a share, a monthly figure) read without a sign.
"""

from __future__ import annotations

import html
import math
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass

from video_editor_core.fonts import font_stack
from video_editor_core.icons import (
    COIN_DELAY_SECONDS,
    COIN_LAND_SECONDS,
    check_style,
    icon_html,
    icon_motion_css,
    icon_sticker_css,
    icon_svg,
)
from video_editor_core.tally_chip import MINUS, indian_format

_TOKEN = re.compile(r"\d[\d,]*(?:\.\d+)?|[×x*÷/+\-−]")
_OPERATORS = {"×": "*", "x": "*", "*": "*", "÷": "/", "/": "/", "+": "+", "-": "-", "−": "-"}

_ROW_KEYS = frozenset({"label", "expr", "amount", "unit", "in_tally", "icon", "coin", "cue"})

#: A row stays on screen at least this long, even when its amount is the
#: scene's last word.
MIN_ROW_HOLD_SECONDS = 1.6

#: The card fades in this long before its first row, so the box never sits empty.
CARD_LEAD_SECONDS = 0.08

#: Seconds a row takes to slide in.
ROW_ENTRY_SECONDS = 0.35


@dataclass(frozen=True)
class CalcRow:
    label: str
    expr: str
    amount: float
    unit: str = "₹"
    in_tally: bool = True
    icon: str = ""
    #: A gold coin drops into the row's icon when its amount lands (sticker look).
    coin: bool = False
    #: Words that land the row's result (first spoken match after the row above);
    #: overrides the search for the spoken amount.
    cue: str = ""


def evaluate(expr: str) -> float | None:
    """The value of ``expr`` from its numbers and operators; ``None`` without an operator.

    Units and words are ignored (``24 L × ₹62`` is ``24 * 62``). ``×``/``÷``
    bind tighter than ``+``/``−``.
    """
    numbers: list[float] = []
    operators: list[str] = []
    expect_number = True
    for token in _TOKEN.findall(expr):
        if token[0].isdigit():
            if not expect_number:
                return None
            numbers.append(float(token.replace(",", "")))
            expect_number = False
        elif token == "x" and expect_number:
            continue
        else:
            if expect_number:
                return None
            operators.append(_OPERATORS[token])
            expect_number = True
    if len(numbers) == 1 and not operators:
        # A bare figure must still equal the amount it sits beside.
        return numbers[0]
    if not operators or len(numbers) != len(operators) + 1:
        return None
    # Fold * and / first, then + and -.
    terms = [numbers[0]]
    signs: list[str] = []
    for operator, number in zip(operators, numbers[1:], strict=True):
        if operator == "*":
            terms[-1] *= number
        elif operator == "/":
            if number == 0:
                return None
            terms[-1] /= number
        else:
            signs.append(operator)
            terms.append(number)
    total = terms[0]
    for sign, term in zip(signs, terms[1:], strict=True):
        total = total + term if sign == "+" else total - term
    return total


def _decimals(amount: float) -> int:
    """Shown places: none for whole amounts, at least 2 (paise) for fractional ones."""
    text = f"{amount}"
    return 0 if float(amount).is_integer() else max(2, len(text.split(".", 1)[1]))


def _plain(value: float, decimals: int) -> str:
    """Indian-grouped, unsigned, with ``decimals`` places."""
    whole = int(abs(value))
    text = indian_format(whole)
    if decimals:
        fraction = f"{abs(value):.{decimals}f}".split(".", 1)[1]
        text = f"{text}.{fraction}"
    return text


def _matches(value: float, row: CalcRow) -> bool:
    target = abs(row.amount)
    if row.unit == "%":
        return abs(value * 100 - target) <= 0.5
    decimals = _decimals(row.amount)
    if decimals:
        return round(value, decimals) == round(target, decimals)
    return abs(value - target) <= 0.5


def parse_calc(raw: object, *, icon_style: str = "line") -> list[CalcRow]:
    """Read a ``calc`` prop (a list of rows) and check every row's arithmetic.

    A row ``icon`` must exist in the ``icon_style`` set.
    """
    if not isinstance(raw, Sequence) or isinstance(raw, str):
        raise ValueError(f"calc must be a list of rows, got {raw!r}")
    rows: list[CalcRow] = []
    for item in raw:
        if not isinstance(item, Mapping):
            raise ValueError(f"calc row must be a mapping, got {item!r}")
        unknown = sorted(str(key) for key in item if key not in _ROW_KEYS)
        if unknown:
            # Usually a comma inside an unquoted flow-mapping value
            # (`expr: ₹3,081 ÷ 5` splits into `expr: ₹3` and a stray key).
            raise ValueError(
                f"calc row {item.get('label')!r} has unknown key(s) {unknown}; "
                "quote values that contain commas"
            )
        amount = item.get("amount")
        if isinstance(amount, bool) or not isinstance(amount, int | float):
            raise ValueError(f"calc row needs a numeric `amount`, got {amount!r}")
        cue = item.get("cue")
        if cue is not None and (not isinstance(cue, str) or not cue.strip()):
            raise ValueError(
                f"calc row {item.get('label')!r}: `cue` must be the words that land "
                f"its result, got {cue!r}"
            )
        row = CalcRow(
            label=str(item.get("label") or "").strip(),
            expr=str(item.get("expr") or "").strip(),
            amount=amount,
            unit=str(item.get("unit", "₹")),
            in_tally=bool(item.get("in_tally", True)),
            icon=str(item.get("icon") or "").strip(),
            coin=bool(item.get("coin", False)),
            cue=(cue or "").strip(),
        )
        if row.icon:
            icon_svg(row.icon, icon_style)  # IconError (a ValueError) names the available icons
        value = evaluate(row.expr)
        if value is not None and not _matches(value, row):
            decimals = max(_decimals(row.amount), 0 if float(value).is_integer() else 2)
            shown = f"{value * 100:.0f}%" if row.unit == "%" else _plain(value, decimals)
            wanted = f"{abs(row.amount):g}%" if row.unit == "%" else _plain(row.amount, decimals)
            raise ValueError(f"calc row {row.label!r}: {row.expr} = {shown}, not {wanted}")
        rows.append(row)
    return rows


def format_amount(row: CalcRow) -> str:
    """``−₹1,488`` / ``+₹6,000`` for tally rows, ``₹6.67`` / ``42%`` otherwise."""
    if row.unit == "%":
        return f"{row.amount:g}%"
    body = f"{row.unit}{_plain(row.amount, _decimals(row.amount))}"
    if not row.in_tally:
        return f"{MINUS}{body}" if row.amount < 0 else body
    return f"{MINUS}{body}" if row.amount < 0 else f"+{body}"


def ledger_total_error(rows: Sequence[CalcRow], total: float) -> str | None:
    """Why ``total`` is not the sum of ``rows``, or ``None`` when it is."""
    added = sum(row.amount for row in rows)
    if math.isclose(added, total, abs_tol=0.5):
        return None
    return f"ledger rows add up to ₹{_plain(added, 0)}, not ₹{_plain(total, 0)}"


def _icon_css(
    selector: str,
    key: str,
    style: str,
    motion: bool,
    css_class: str,
    line_em: float,
    unit: float,
) -> str:
    """Sticker sizing (1.5x the line icon) and the icon animations for a card or ledger."""
    if style == "line" and not motion:
        return ""
    css = ""
    if style == "sticker":
        em = line_em * 1.5
        css += (
            icon_sticker_css(selector)
            + f"      {selector} .{css_class}-icon.is-sticker {{ width: {em:.2f}em; height: {em:.2f}em;\n"
            f"        --ico: {em:.2f}em; margin-right: 0.25em; vertical-align: -0.5em; }}\n"
        )
    if motion:
        css += icon_motion_css(selector, key, ring_px=max(3.0, 4.0 * unit))
        if css_class == "calc":
            # The row's reveal clips (overflow hidden); a popping sticker and its
            # coin must not be clipped, and nothing sits below a row that is
            # still growing, so the clip goes.
            css += (
                f"      {selector} .calc-row {{ overflow: visible; }}\n"
                f"      {selector} .sk-coin-body {{ --cf: -105%; }}\n"
            )
    return css


def _tone(row: CalcRow) -> str:
    if not row.in_tally:
        return "calc-plain"
    return "calc-neg" if row.amount < 0 else "calc-pos"


def row_icon_markup(
    name: str,
    css_class: str,
    *,
    style: str = "line",
    motion: bool = False,
    coin: bool = False,
    coin_at: float | None = None,
) -> str:
    """The inline icon left of a row label, or ``""``; a bad name raises ``IconError``.

    A ``coin`` row drops its coin ``COIN_DELAY_SECONDS`` after ``coin_at`` (the
    moment its amount lands) and records the landing in ``data-coin-at``.
    """
    if not name:
        return ""
    sticker = " is-sticker" if style == "sticker" else ""
    markup = icon_html(name, style, motion=motion, coin=coin and motion)
    if coin and motion and coin_at is not None:
        landing = coin_at + COIN_DELAY_SECONDS + COIN_LAND_SECONDS
        markup = markup.replace('data-coin="1"', f'data-coin-at="{landing:.3f}"')
        markup = markup.replace(
            '<span class="sk-ico', f'<span style="--cs:{coin_at + COIN_DELAY_SECONDS:.3f}s" class="sk-ico', 1
        )
    return f'<span class="{css_class}-icon{sticker}">{markup}</span>'


def _row_markup(
    row: CalcRow,
    css_class: str,
    delay: float,
    result_at: float | None = None,
    *,
    style: str = "line",
    motion: bool = False,
) -> str:
    """One row: label, expression, ``=`` and amount, each in its own shared column.

    The card is one grid and every row a ``subgrid``, so the ``=`` and amount
    columns line up across rows (they drifted row by row before, Swiggy v9).
    """
    icon = row_icon_markup(
        row.icon,
        css_class,
        style=style,
        motion=motion,
        coin=row.coin,
        coin_at=delay if result_at is None else result_at,
    )
    label = f'<span class="{css_class}-label">{icon}{html.escape(row.label)}</span>'
    expr = (
        f'<span class="{css_class}-expr">{html.escape(row.expr)}</span>' if row.expr else ""
    )
    equals = f'<span class="{css_class}-eq">=</span>' if row.expr else ""
    amount = (
        f'<span class="{css_class}-amount {_tone(row)}">'
        f"{html.escape(format_amount(row))}</span>"
    )
    row_style = f"animation-delay: {delay:.2f}s" + (f"; --d: {delay:.2f}s" if motion else "")
    if result_at is None or math.isclose(result_at, delay, abs_tol=1e-9):
        return (
            f'<div class="{css_class}-row" style="{row_style}">'
            f"{label}{expr}{equals}{amount}</div>"
        )
    return (
        f'<div class="{css_class}-row" style="{row_style}">'
        f"{label}{expr}"
        f'<span class="{css_class}-result" style="animation-delay: {result_at:.2f}s">'
        f"{equals}{amount}</span></div>"
    )


def _reveal_pairs(
    reveal_at: Sequence[float | Sequence[float]], count: int
) -> list[tuple[float, float]]:
    """Normalise per-row reveal times to ``(expr_at, result_at)`` pairs.

    Older callers pass one float per row; that moment is both when the
    expression appears and when the result lands.
    """
    pairs: list[tuple[float, float]] = []
    for position in range(count):
        entry = reveal_at[position] if position < len(reveal_at) else 0.3
        if isinstance(entry, int | float):
            at = float(entry)
            pairs.append((at, at))
        else:
            expr_at, result_at = entry
            pairs.append((float(expr_at), float(result_at)))
    return pairs


def render_calc_card(
    rows: Sequence[CalcRow],
    *,
    index: int,
    width: int,
    reveal_at: Sequence[float | Sequence[float]],
    icon_style: str = "line",
    icon_motion: bool | None = None,
) -> tuple[str, str]:
    """A compact dark card that appears with its first row and grows as rows are added.

    Each row's label and expression land first, then its ``=`` and amount. The
    box fades in ``CARD_LEAD_SECONDS`` before row 0; until a row's moment it
    takes no height (``max-height: 0``), so the box never shows reserved space.
    """
    unit = max(0.5, width / 1920.0)
    style = check_style(icon_style)
    motion = (style == "sticker") if icon_motion is None else bool(icon_motion)
    times = _reveal_pairs(reveal_at, len(rows))
    body = "".join(
        _row_markup(row, "calc", expr_at, result_at, style=style, motion=motion)
        for row, (expr_at, result_at) in zip(rows, times, strict=True)
    )
    card_at = max(0.0, (min(expr_at for expr_at, _ in times) if times else 0.3) - CARD_LEAD_SECONDS)
    markup = (
        f'<div class="calc calc-{index}" style="animation: calc_card_{index} '
        f'{CARD_LEAD_SECONDS:.2f}s ease-out {card_at:.2f}s both">{body}</div>'
    )
    selector = f".calc-{index}"
    row_height = 64 * unit
    row_gap = 10 * unit
    css = (
        f"      {selector} {{ display: inline-grid; opacity: 0;\n"
        "        grid-template-columns: max-content max-content max-content max-content;\n"
        f"        column-gap: {16 * unit:.0f}px;\n"
        f"        padding: {16 * unit:.0f}px {24 * unit:.0f}px; border-radius: {14 * unit:.0f}px;\n"
        "        background: rgba(12, 14, 18, 0.80); color: #fff;\n"
        f"        font-family: {font_stack(None)};\n"
        f"        box-shadow: 0 {4 * unit:.0f}px {18 * unit:.0f}px rgba(0, 0, 0, 0.35); }}\n"
        f"      @keyframes calc_card_{index} {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}\n"
        f"      {selector} .calc-row {{ display: grid; grid-column: 1 / -1;\n"
        "        grid-template-columns: subgrid; align-items: baseline; overflow: hidden;\n"
        f"        animation: calc_grow_{index} {ROW_ENTRY_SECONDS}s ease-out both; }}\n"
        f"      @keyframes calc_grow_{index} {{\n"
        "        from { opacity: 0; max-height: 0; margin-top: 0; transform: translateY(8px); }\n"
        f"        to {{ opacity: 1; max-height: {row_height:.0f}px; margin-top: {row_gap:.0f}px;\n"
        "          transform: none; } }\n"
        f"      {selector} .calc-row:first-child {{ margin-top: 0 !important; }}\n"
        # The result wrapper has no box (``display: contents``) so its ``=`` and
        # amount sit in the shared columns; they take its delay and reveal.
        f"      {selector} .calc-result {{ display: contents; }}\n"
        f"      {selector} .calc-result > * {{ animation: calc_result_{index} {ROW_ENTRY_SECONDS}s\n"
        "        ease-out both; animation-delay: inherit; }\n"
        # No opacity here: HyperFrames drops a child with its own opacity
        # animation inside the animated, clipped row (chai-stall pilot).
        f"      @keyframes calc_result_{index} {{ from {{ visibility: hidden;\n"
        "        transform: translateY(6px); } to { visibility: visible; transform: none; } }\n"
        f"      {selector} .calc-label {{ grid-column: 1; justify-self: start;\n"
        f"        font-size: {34 * unit:.0f}px; font-weight: 600; }}\n"
        f"      {selector} .calc-icon {{ display: inline-block; width: 1.2em; height: 1.2em;\n"
        "        margin-right: 0.35em; vertical-align: -0.2em; }\n"
        f"      {selector} .calc-icon .typo-icon-svg {{ display: block; width: 100%; height: 100%; }}\n"
        f"      {selector} .calc-expr {{ grid-column: 2; justify-self: end; font-size: {32 * unit:.0f}px;\n"
        "        color: rgba(255, 255, 255, 0.82);\n"
        "        font-variant-numeric: tabular-nums; }\n"
        f"      {selector} .calc-eq {{ grid-column: 3; font-size: {32 * unit:.0f}px;\n"
        "        color: rgba(255, 255, 255, 0.82); }\n"
        f"      {selector} .calc-amount {{ grid-column: 4; justify-self: end;\n"
        f"        font-size: {42 * unit:.0f}px; font-weight: 800;\n"
        "        text-align: right; font-variant-numeric: tabular-nums; }\n"
        f"      {selector} .calc-neg {{ color: #ff6b5e; }}\n"
        f"      {selector} .calc-pos {{ color: #5fe08a; }}\n"
    )
    css += _icon_css(selector, f"c{index}", style, motion, "calc", 1.2, unit)
    return markup, css


def render_ledger(
    rows: Sequence[CalcRow],
    *,
    total_label: str,
    total: float,
    index: int,
    width: int,
    duration: float,
    heading: str = "",
    icon_style: str = "line",
    icon_motion: bool | None = None,
) -> tuple[str, str]:
    """The closing ledger: rows in turn, then a ruled total."""
    unit = max(0.5, width / 1920.0)
    style = check_style(icon_style)
    motion = (style == "sticker") if icon_motion is None else bool(icon_motion)
    spread = max(0.4, duration * 0.55)
    step = spread / max(1, len(rows))
    body = "".join(
        _row_markup(row, "ledger", 0.3 + i * step, style=style, motion=motion)
        for i, row in enumerate(rows)
    )
    total_row = CalcRow(total_label, "", total)
    total_delay = 0.3 + spread + 0.2
    heading_markup = f'<div class="ledger-heading">{html.escape(heading)}</div>' if heading else ""
    markup = (
        f'<div class="ledger ledger-{index}">{heading_markup}{body}'
        f'<div class="ledger-total ledger-row" style="animation-delay: {total_delay:.2f}s">'
        f'<span class="ledger-label">{html.escape(total_label)}</span>'
        f'<span class="ledger-amount {_tone(total_row)}">{html.escape(format_amount(total_row))}'
        "</span></div></div>"
    )
    selector = f".ledger-{index}"
    css = (
        f"      {selector} {{ position: absolute; inset: 0; display: flex; flex-direction: column;\n"
        f"        justify-content: flex-start; padding: {80 * unit:.0f}px {360 * unit:.0f}px 0;\n"
        f"        gap: {4 * unit:.0f}px;\n"
        f"        font-family: {font_stack(None)}; color: #1d1b18; }}\n"
        f"      {selector} .ledger-heading {{ font-size: {40 * unit * 1.4:.0f}px; font-weight: 700;\n"
        f"        margin-bottom: {12 * unit:.0f}px; }}\n"
        f"      {selector} .ledger-row {{ display: grid; grid-template-columns: 1fr auto;\n"
        f"        column-gap: {24 * unit:.0f}px; align-items: baseline; opacity: 0;\n"
        f"        animation: ledger_in_{index} {ROW_ENTRY_SECONDS}s ease-out both; }}\n"
        f"      {selector} .ledger-label {{ font-size: {32 * unit * 1.4:.0f}px; font-weight: 600; }}\n"
        f"      {selector} .ledger-icon {{ display: inline-block; width: 1.15em; height: 1.15em;\n"
        "        margin-right: 0.35em; vertical-align: -0.2em; }\n"
        f"      {selector} .ledger-icon .typo-icon-svg {{ display: block; width: 100%; height: 100%; }}\n"
        f"      {selector} .ledger-amount {{ font-size: {34 * unit * 1.4:.0f}px; font-weight: 800;\n"
        "        text-align: right; font-variant-numeric: tabular-nums; }\n"
        f"      {selector} .ledger-total {{ border-top: {4 * unit:.0f}px solid #1d1b18;\n"
        f"        padding-top: {14 * unit:.0f}px; margin-top: {8 * unit:.0f}px; }}\n"
        f"      {selector} .ledger-total .ledger-label,\n"
        f"      {selector} .ledger-total .ledger-amount {{ font-size: {52 * unit * 1.4:.0f}px; }}\n"
        f"      {selector} .calc-neg {{ color: #c0392b; }}\n"
        f"      {selector} .calc-pos {{ color: #1e8449; }}\n"
        f"      @keyframes ledger_in_{index} {{ from {{ opacity: 0; transform: translateY(12px); }}\n"
        "        to { opacity: 1; transform: none; } }\n"
    )
    css += _icon_css(selector, f"l{index}", style, motion, "ledger", 1.15, unit)
    return markup, css
