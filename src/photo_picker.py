from __future__ import annotations

import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import List, Set


@dataclass(frozen=True)
class PickResult:
    chosen: List[Path]
    remaining_new: int


def _used_file(state_dir: Path) -> Path:
    return state_dir / "used.json"


def load_used(state_dir: Path) -> Set[str]:
    state_dir.mkdir(parents=True, exist_ok=True)
    p = _used_file(state_dir)
    if not p.exists():
        return set()

    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        # если файл битый — лучше не молча, но сейчас простая политика:
        # стартуем с нуля, чтобы не блокировать работу
        return set()

    if not isinstance(data, dict):
        return set()
    used = data.get("used", [])
    if not isinstance(used, list):
        return set()
    return set(str(x) for x in used)


def save_used(state_dir: Path, used: Set[str]) -> None:
    state_dir.mkdir(parents=True, exist_ok=True)
    p = _used_file(state_dir)
    payload = {"used": sorted(used)}
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def list_images_recursive(photos_dir: Path) -> List[Path]:
    if not photos_dir.exists():
        raise FileNotFoundError(f"photos dir not found: {photos_dir}")

    exts = {".jpg", ".jpeg", ".png", ".webp"}
    files = [p for p in photos_dir.rglob("*") if p.is_file() and p.suffix.lower() in exts]
    files.sort()
    if not files:
        raise FileNotFoundError(f"no images found in: {photos_dir}")
    return files


def pick_photos_no_repeat(
    photos_dir: Path,
    state_dir: Path,
    n: int,
    seed: int | None = None,
) -> PickResult:
    """
    Выбирает n новых фоток (которые ещё не были использованы).
    НЕ пишет used.json сразу — это сделаем только после успешного рендера.
    """
    if n <= 0:
        raise ValueError("n must be > 0")

    used = load_used(state_dir)
    all_photos = list_images_recursive(photos_dir)

    new_photos = [p for p in all_photos if str(p.resolve()) not in used]
    if len(new_photos) < n:
        raise RuntimeError(
            f"not enough NEW photos: need {n}, have {len(new_photos)}. "
            f"(total={len(all_photos)}, used={len(used)})"
        )

    rng = random.Random(seed)
    chosen = rng.sample(new_photos, n)
    return PickResult(chosen=chosen, remaining_new=len(new_photos) - n)


def commit_used_after_success(state_dir: Path, chosen: List[Path]) -> None:
    """
    Вызывать ТОЛЬКО когда output сгенерен успешно.
    """
    used = load_used(state_dir)
    for p in chosen:
        used.add(str(p.resolve()))
    save_used(state_dir, used)
