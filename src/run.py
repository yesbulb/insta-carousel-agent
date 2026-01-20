from __future__ import annotations

import argparse
from pathlib import Path

from src.config import load_paths, load_style
from src.photo_picker import commit_used_after_success, pick_photos_no_repeat
from src.renderer import render_slide


def split_posts_paragraphs(raw: str) -> list[str]:
    """
    legacy txt mode:
    1 абзац = 1 слайд.
    абзацы разделены пустой строкой.
    """
    text = raw.replace("\r\n", "\n").strip()
    if not text:
        return []
    parts: list[str] = []
    buf: list[str] = []
    for line in text.split("\n"):
        if line.strip() == "":
            if buf:
                parts.append("\n".join(buf).strip())
                buf = []
        else:
            buf.append(line.rstrip())
    if buf:
        parts.append("\n".join(buf).strip())
    return [p for p in parts if p.strip()]


def split_md_slides(raw: str) -> list[str]:
    """
    md mode:
    1 слайд = блок текста
    разделитель слайдов: строка '---' на отдельной линии
    """
    text = raw.replace("\r\n", "\n").strip()
    if not text:
        return []

    chunks: list[str] = []
    cur: list[str] = []

    for line in text.split("\n"):
        if line.strip() == "---":
            chunk = "\n".join(cur).strip()
            if chunk:
                chunks.append(chunk)
            cur = []
        else:
            cur.append(line.rstrip())

    last = "\n".join(cur).strip()
    if last:
        chunks.append(last)

    return [c for c in chunks if c.strip()]


def load_post_text(post_dir: Path) -> tuple[str, str]:
    """
    returns: (raw_text, source_name)
    prefers text.md, falls back to text.txt
    """
    md_path = post_dir / "text.md"
    txt_path = post_dir / "text.txt"

    if md_path.exists():
        return md_path.read_text(encoding="utf-8"), "text.md"
    if txt_path.exists():
        return txt_path.read_text(encoding="utf-8"), "text.txt"

    raise FileNotFoundError(f"no text.md or text.txt found in: {post_dir}")


def find_latest_post_dir(posts_dir: Path) -> Path:
    """
    Берём самый свежий пост по времени изменения text.md (если есть),
    иначе по text.txt.
    """
    candidates: list[tuple[float, Path]] = []
    for p in posts_dir.iterdir():
        if not p.is_dir():
            continue

        md = p / "text.md"
        txt = p / "text.txt"

        if md.exists():
            candidates.append((md.stat().st_mtime, p))
        elif txt.exists():
            candidates.append((txt.stat().st_mtime, p))

    if not candidates:
        raise FileNotFoundError(
            f"no posts found in {posts_dir} (expected posts/post_xxx/text.md or text.txt)"
        )

    candidates.sort(reverse=True)
    return candidates[0][1]


def ensure_dir(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)


def main() -> int:
    paths = load_paths()
    style = load_style()

    parser = argparse.ArgumentParser()
    parser.add_argument("--post", default="latest", help="post folder name like post_001, or 'latest'")
    parser.add_argument("--seed", type=int, default=None, help="random seed (optional)")
    parser.add_argument("--overwrite", action="store_true", help="overwrite existing output images")
    args = parser.parse_args()

    if args.post == "latest":
        post_dir = find_latest_post_dir(paths.posts_dir)
    else:
        post_dir = paths.posts_dir / args.post

    raw_text, source_name = load_post_text(post_dir)

    if source_name == "text.md":
        paragraphs = split_md_slides(raw_text)
    else:
        paragraphs = split_posts_paragraphs(raw_text)

    if not paragraphs:
        raise ValueError(f"{source_name} has no slides/paragraphs")

    n = len(paragraphs)
    post_name = post_dir.name

    print(f"post: {post_name}")
    print(f"text source: {source_name}")
    print(f"slides: {n}")
    print(f"photos dir: {paths.photos_dir}")

    # pick photos
    pick = pick_photos_no_repeat(paths.photos_dir, paths.state_dir, n=n, seed=args.seed)

    out_dir = paths.output_dir / post_name
    ensure_dir(out_dir)

    # render
    out_files: list[Path] = []
    for i, (para, photo) in enumerate(zip(paragraphs, pick.chosen), start=1):
        out_path = out_dir / f"slide_{i:02d}.png"
        if out_path.exists() and not args.overwrite:
            raise FileExistsError(f"{out_path} exists. Use --overwrite to regenerate.")

        result = render_slide(photo_path=photo, text=para, style=style)
        result.image.save(out_path, format="PNG", optimize=True)
        out_files.append(out_path)

        print(f"saved: {out_path.name}  <-  {photo.name}")

    # sanity
    for p in out_files:
        if not p.exists() or p.stat().st_size < 10_000:
            raise RuntimeError(f"bad output file: {p}")

    # commit used after success
    commit_used_after_success(paths.state_dir, pick.chosen)

    print(f"done. output folder: {out_dir}")
    print(f"remaining NEW photos (approx): {pick.remaining_new}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
