from __future__ import annotations
from pathlib import Path


def split_txt_paragraphs(raw: str) -> list[str]:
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


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    posts_dir = root / "posts"

    converted = 0
    for post_dir in sorted([p for p in posts_dir.iterdir() if p.is_dir()]):
        txt_path = post_dir / "text.txt"
        md_path = post_dir / "text.md"

        if not txt_path.exists():
            continue
        if md_path.exists():
            continue

        raw = txt_path.read_text(encoding="utf-8")
        slides = split_txt_paragraphs(raw)
        if not slides:
            continue

        md = "\n\n---\n\n".join(slides).strip() + "\n"
        md_path.write_text(md, encoding="utf-8")
        converted += 1

    print(f"done. created text.md files: {converted}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
