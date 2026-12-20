"""Shared helpers for D:/ai-video-studio Python pipeline."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

STUDIO_ROOT = Path(os.environ.get("AI_VIDEO_STUDIO_ROOT", Path(__file__).resolve().parent.parent))
PROJECTS_DIR = STUDIO_ROOT / "projects"
STUDIO_WEB_DIR = STUDIO_ROOT / "studio-web"


def find_binary(name: str) -> str:
    """Locate ffmpeg/ffprobe/node even if PATH has not refreshed after winget install."""
    found = shutil.which(name)
    if found:
        return found

    exe = f"{name}.exe" if os.name == "nt" and not name.endswith(".exe") else name
    search_roots = [
        STUDIO_ROOT / "tools" / "ffmpeg",
        STUDIO_ROOT / "tools" / "node",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages",
        Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links",
        Path(r"C:\Program Files\nodejs"),
        Path(r"C:\ffmpeg\bin"),
    ]
    for root in search_roots:
        if not root.exists():
            continue
        direct = root / exe
        if direct.exists():
            return str(direct)
        for hit in root.rglob(exe):
            if hit.is_file():
                return str(hit)

    raise FileNotFoundError(
        f"Binary '{name}' not found on PATH or WinGet locations. Ensure it is installed."
    )


def run_cmd(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(
        cmd,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def ffprobe_json(media_path: Path) -> dict[str, Any]:
    ffprobe = find_binary("ffprobe")
    proc = run_cmd(
        [
            ffprobe,
            "-v",
            "quiet",
            "-print_format",
            "json",
            "-show_format",
            "-show_streams",
            str(media_path),
        ]
    )
    return json.loads(proc.stdout)


def get_project_dir(project_slug: str) -> Path:
    proj = PROJECTS_DIR / project_slug
    for sub in ("inbox", "media_processed", "exports"):
        (proj / sub).mkdir(parents=True, exist_ok=True)
    return proj


def load_timeline(project_slug: str) -> dict[str, Any]:
    path = get_project_dir(project_slug) / "timeline.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_timeline(project_slug: str, data: dict[str, Any]) -> Path:
    path = get_project_dir(project_slug) / "timeline.json"
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
