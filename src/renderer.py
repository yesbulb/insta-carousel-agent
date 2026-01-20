from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from src.config import Style
from src.text_layout import wrap_text_to_lines


@dataclass(frozen=True)
class RenderResult:
    image: Image.Image
    lines: list[str]


def _hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore


def _cover_resize(img: Image.Image, target_w: int, target_h: int) -> Image.Image:
    """
    Масштабируем фото в режиме cover: заполняет 1080x1350, лишнее обрезаем по центру.
    """
    img = img.convert("RGB")
    w, h = img.size
    scale = max(target_w / w, target_h / h)
    new_w = int(w * scale)
    new_h = int(h * scale)
    resized = img.resize((new_w, new_h), Image.Resampling.LANCZOS)

    left = (new_w - target_w) // 2
    top = (new_h - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))


def _apply_bottom_fade(img: Image.Image, fade_height_ratio: float, opacity: float) -> Image.Image:
    """
    Затемнение снизу вверх через градиент (чёрный).
    opacity = 0..1, где 1 = максимально тёмно снизу.
    """
    w, h = img.size
    fade_h = int(h * max(0.0, min(1.0, fade_height_ratio)))
    if fade_h <= 0 or opacity <= 0:
        return img

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)

    # градиент: внизу = opacity*255, выше fade_h = 0
    max_alpha = int(max(0.0, min(1.0, opacity)) * 255)

    draw_mask = ImageDraw.Draw(mask)
    y_start = h - fade_h
    for y in range(y_start, h):
        t = (y - y_start) / max(1, (fade_h - 1))  # 0..1
        a = int(t * max_alpha)
        draw_mask.line([(0, y), (w, y)], fill=a)

    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.rectangle([0, 0, w, h], fill=(0, 0, 0, 255))

    base = img.convert("RGBA")
    base = Image.composite(overlay, base, mask)
    return base.convert("RGBA")


def _draw_text_with_shadow(
    base: Image.Image,
    lines: list[str],
    font: ImageFont.FreeTypeFont,
    x: int,
    y: int,
    style: Style,
) -> None:
    """
    Рисует текст (несколько строк) с мягкой тенью.
    """
    draw = ImageDraw.Draw(base)

    ascent, descent = font.getmetrics()
    base_line_h = ascent + descent
    line_h = int(base_line_h * style.line_height)

    # shadow layer
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)

    shadow_alpha = int(max(0.0, min(1.0, style.shadow_opacity)) * 255)
    shadow_color = (0, 0, 0, shadow_alpha)
    off_x, off_y = style.shadow_offset_px

    cy = y
    for line in lines:
        sd.text((x + off_x, cy + off_y), line, font=font, fill=shadow_color)
        cy += line_h

    if style.shadow_blur_px > 0:
        shadow = shadow.filter(ImageFilter.GaussianBlur(radius=style.shadow_blur_px))

    base.alpha_composite(shadow)

    # main text
    cy = y
    for line in lines:
        draw.text((x, cy), line, font=font, fill=style.text_color)
        cy += line_h


def render_slide(
    photo_path: Path,
    text: str,
    style: Style,
) -> RenderResult:
    """
    Возвращает готовый PIL Image (RGBA) для одного слайда 1080x1350.
    Текст = один абзац (как в твоём txt).
    """
    # 1) background
    img = Image.open(photo_path)
    canvas = _cover_resize(img, style.width, style.height).convert("RGBA")

    # 2) fade overlay
    canvas = _apply_bottom_fade(canvas, style.fade_height_ratio, style.backdrop_opacity)

    # 3) font
    if not style.font_path.exists():
        raise FileNotFoundError(f"font not found: {style.font_path}")
    font = ImageFont.truetype(str(style.font_path), style.font_size_px)

        # 4) layout: внутри абзаца \n считаем пробелом (мягкий перенос), чтобы не было "висячих" слов
    draw = ImageDraw.Draw(canvas)
    max_text_width = style.width - style.text_padding_px * 2

    normalized = " ".join(
        [ln.strip() for ln in text.replace("\r\n", "\n").split("\n") if ln.strip() != ""]
    )
    lines = wrap_text_to_lines(
        normalized,
        font=font,
        max_width_px=max_text_width,
        draw=draw,
    )



    
    # 5) compute y (bottom aligned block)
    ascent, descent = font.getmetrics()
    base_line_h = ascent + descent
    line_h = int(base_line_h * style.line_height)

    block_lines = [l for l in lines]  # keep empty lines
    block_height = len(block_lines) * line_h

    x = style.text_padding_px
    y = style.height - style.text_bottom_padding_px - block_height

    # align center option (на будущее, сейчас у тебя left)
    if style.text_align == "center":
        # we center each line independently
        # implemented by drawing per-line with adjusted x
        # but rn we keep it simple and treat as left unless you ask
        pass

    # 6) draw
    _draw_text_with_shadow(canvas, block_lines, font, x, y, style)

    return RenderResult(image=canvas, lines=block_lines)
