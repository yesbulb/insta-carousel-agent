from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

font_path = Path("assets/fonts/Jura-Bold.ttf")



@dataclass(frozen=True)
class Paths:
    # project folders
    project_root: Path
    posts_dir: Path
    output_dir: Path
    state_dir: Path

    # external photo library
    photos_dir: Path


@dataclass(frozen=True)
class Style:
    # canvas
    width: int = 1080
    height: int = 1350

    # font (windows system font)
    font_path: Path = Path(r"C:\_Valentina\Insta_agent\assets\fonts\Montserrat-SemiBold.ttf")
    font_size_px: int = 45
    line_height: float = 1.25

    # text layout
    text_padding_px: int = 64
    text_color: tuple[int, int, int] = (255, 255, 255)  # white
    text_align: str = "left"  # "left" or "center"
    # where to place the text block: bottom padding from bottom edge
    text_bottom_padding_px: int = 64

    # backdrop fade (bottom gradient)
    fade_height_ratio: float = 0.60  # 60% of canvas height
    backdrop_opacity: float = 1.0    # 0..1 (1 = max dark at bottom)

    # text shadow
    shadow_opacity: float = 0.60     # 0..1
    shadow_blur_px: int = 6
    shadow_offset_px: tuple[int, int] = (2, 3)  # x,y


def load_paths() -> Paths:
    """
    Adjust only `photos_dir` to your real photo library path.
    Everything else is relative to the project folder.
    """
    root = Path(__file__).resolve().parents[1]

    # !!! change this if your photo folder is different
    photos_dir = Path(r"C:\_Valentina\content\photos_library\vertical")

    return Paths(
        project_root=root,
        posts_dir=root / "posts",
        output_dir=root / "output",
        state_dir=root / "state",
        photos_dir=photos_dir,
    )


def load_style() -> Style:
    return Style()
