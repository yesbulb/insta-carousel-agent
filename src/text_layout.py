from __future__ import annotations

from typing import List, Tuple
from PIL import ImageDraw, ImageFont


def wrap_text_to_lines(
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width_px: int,
    draw: ImageDraw.ImageDraw,
) -> List[str]:
    """
    Разбивает текст на строки так, чтобы каждая строка
    влезала в max_width_px.
    Переносы слов — по пробелам.
    """
    words = text.split(" ")
    lines: List[str] = []
    current_line: List[str] = []

    for word in words:
        test_line = " ".join(current_line + [word])
        bbox = draw.textbbox((0, 0), test_line, font=font)
        line_width = bbox[2] - bbox[0]

        if line_width <= max_width_px:
            current_line.append(word)
        else:
            if current_line:
                lines.append(" ".join(current_line))
            current_line = [word]

    if current_line:
        lines.append(" ".join(current_line))

    return lines


def measure_text_block(
    lines: List[str],
    font: ImageFont.FreeTypeFont,
    line_height: float,
    draw: ImageDraw.ImageDraw,
) -> Tuple[int, int]:
    """
    Возвращает (width, height) текстового блока в пикселях.
    """
    max_width = 0
    total_height = 0

    ascent, descent = font.getmetrics()
    base_line_height = ascent + descent
    actual_line_height = int(base_line_height * line_height)

    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        width = bbox[2] - bbox[0]
        max_width = max(max_width, width)
        total_height += actual_line_height

    return max_width, total_height
