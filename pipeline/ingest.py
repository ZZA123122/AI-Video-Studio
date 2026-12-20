"""Ingest raw media from projects/<slug>/inbox into media_processed/inventory.json.

Reuses:
- ffprobe / ffmpeg for inspection and smooth 60fps timelapse generation
- auto-editor CLI (wyattblue/auto-editor) for optional silence/dead-air removal on speech clips
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from common import find_binary, ffprobe_json, get_project_dir, run_cmd

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
AUDIO_EXTS = {".mp3", ".wav", ".m4a", ".flac", ".aac", ".ogg"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def make_timelapse(src: Path, dst: Path, target_sec: float = 8.0, fps: int = 30) -> None:
    info = ffprobe_json(src)
    duration = float(info.get("format", {}).get("duration", 0.0) or 0.0)
    if duration <= 0.1:
        raise ValueError(f"Cannot compute timelapse for zero-duration video: {src}")
    speed = max(1.0, duration / target_sec)
    ffmpeg = find_binary("ffmpeg")
    vf = f"setpts=PTS/{speed:.4f},fps={fps},format=yuv420p"
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-i",
            str(src),
            "-an",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "20",
            str(dst),
        ]
    )


def run_auto_editor(src: Path, dst: Path, margin: str = "0.2s") -> None:
    auto_editor = Path(sys.executable).parent / "auto-editor.exe"
    cmd = [
        str(auto_editor) if auto_editor.exists() else "auto-editor",
        str(src),
        "--margin",
        margin,
        "-o",
        str(dst),
    ]
    run_cmd(cmd)


def ingest_project(project_slug: str, auto_timelapse_over_sec: float = 90.0) -> Path:
    proj = get_project_dir(project_slug)
    inbox = proj / "inbox"
    processed = proj / "media_processed"

    inventory = {"project": project_slug, "videos": [], "audios": [], "images": [], "other": []}

    for f in sorted(inbox.iterdir()):
        if not f.is_file():
            continue
        ext = f.suffix.lower()
        rel = f"inbox/{f.name}"

        if ext in VIDEO_EXTS:
            info = ffprobe_json(f)
            fmt = info.get("format", {})
            v_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
            a_stream = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), None)
            duration = float(fmt.get("duration", 0.0) or 0.0)
            entry = {
                "name": f.name,
                "src": rel,
                "width": int(v_stream.get("width", 0) or 0),
                "height": int(v_stream.get("height", 0) or 0),
                "durationSec": round(duration, 3),
                "hasAudio": a_stream is not None,
            }
            if duration > auto_timelapse_over_sec or "timelapse" in f.stem.lower() or "print" in f.stem.lower():
                if duration > 15.0:
                    tl_path = processed / f"{f.stem}_timelapse.mp4"
                    make_timelapse(f, tl_path, target_sec=6.0)
                    entry["timelapseSrc"] = f"media_processed/{tl_path.name}"
            inventory["videos"].append(entry)

        elif ext in AUDIO_EXTS:
            info = ffprobe_json(f)
            duration = float(info.get("format", {}).get("duration", 0.0) or 0.0)
            inventory["audios"].append(
                {"name": f.name, "src": rel, "durationSec": round(duration, 3)}
            )
        elif ext in IMAGE_EXTS:
            inventory["images"].append({"name": f.name, "src": rel})
        else:
            inventory["other"].append({"name": f.name, "src": rel})

    out_path = processed / "inventory.json"
    out_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote inventory: {out_path} ({len(inventory['videos'])} videos, {len(inventory['audios'])} audios, {len(inventory['images'])} images)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Ingest project inbox media.")
    parser.add_argument("--project", required=True, help="Project slug under projects/")
    parser.add_argument("--timelapse-over", type=float, default=90.0, help="Auto-timelapse videos longer than N seconds")
    parser.add_argument("--auto-cut", type=str, default="", help="Optional single speech clip path to strip silence via auto-editor")
    args = parser.parse_args()

    if args.auto_cut:
        src = Path(args.auto_cut)
        proj = get_project_dir(args.project)
        dst = proj / "media_processed" / f"{src.stem}_autocut{src.suffix}"
        run_auto_editor(src, dst)
        print(f"Auto-edited speech clip: {dst}")
        return

    ingest_project(args.project, auto_timelapse_over_sec=args.timelapse_over)


if __name__ == "__main__":
    main()
