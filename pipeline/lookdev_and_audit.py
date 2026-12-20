"""Figurine-tuned FFmpeg Lookdev (4-style comparison grid), color grading, and 3x2 self-audit sheet."""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageDraw

from common import find_binary, ffprobe_json, get_project_dir, run_cmd

LOOK_PRESETS: dict[str, str] = {
    "studio_clean_warm": "eq=contrast=1.08:brightness=0.02:saturation=1.12,colorbalance=rs=0.04:gs=0.01:bs=-0.03:rm=0.03:bm=-0.02,unsharp=5:5:0.6",
    "jp_magazine_fresh": "eq=contrast=1.05:brightness=0.04:saturation=1.06,colorbalance=rs=-0.01:gs=0.02:bs=0.03,unsharp=5:5:0.45",
    "cinematic_dark": "eq=contrast=1.18:brightness=-0.03:saturation=1.08,colorbalance=rs=-0.02:gs=0.0:bs=0.05:rh=0.04:bh=-0.03,vignette=PI/5,unsharp=5:5:0.7",
    "natural_boost": "eq=contrast=1.06:brightness=0.01:saturation=1.08,unsharp=5:5:0.5",
}


def render_lookdev_grid(project_slug: str, video_path: Path, at_sec: float = 1.0) -> Path:
    proj = get_project_dir(project_slug)
    ffmpeg = find_binary("ffmpeg")
    tmp_dir = proj / "media_processed" / "lookdev_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    tiles: list[tuple[str, Image.Image]] = []
    for name, vf in LOOK_PRESETS.items():
        png = tmp_dir / f"{name}.png"
        run_cmd(
            [
                ffmpeg,
                "-y",
                "-ss",
                f"{at_sec:.2f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-vf",
                f"scale=640:-2,{vf}",
                str(png),
            ]
        )
        tiles.append((name, Image.open(png).convert("RGB")))

    tw, th = tiles[0][1].size
    grid = Image.new("RGB", (tw * 2, th * 2), (16, 16, 16))
    draw = ImageDraw.Draw(grid)
    positions = [(0, 0), (tw, 0), (0, th), (tw, th)]

    for (name, im), (x, y) in zip(tiles, positions):
        grid.paste(im, (x, y))
        draw.rectangle([x + 8, y + 8, x + 230, y + 36], fill=(0, 0, 0))
        draw.text((x + 16, y + 15), name, fill=(255, 255, 255))

    out = proj / "media_processed" / "lookdev_4up.png"
    grid.save(out)
    print(f"Saved 4-style Lookdev comparison grid -> {out}")
    return out


def grade_video(src: Path, dst: Path, style: str) -> None:
    if style not in LOOK_PRESETS:
        raise ValueError(f"Unknown style '{style}'. Choose from: {list(LOOK_PRESETS)}")
    ffmpeg = find_binary("ffmpeg")
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-i",
            str(src),
            "-vf",
            LOOK_PRESETS[style],
            "-c:v",
            "libx264",
            "-preset",
            "fast",
            "-crf",
            "18",
            "-c:a",
            "copy",
            str(dst),
        ]
    )
    print(f"Graded video ({style}) -> {dst}")


def make_audit_sheet(project_slug: str, video_path: Path, out_name: str = "audit_sheet.png") -> Path:
    proj = get_project_dir(project_slug)
    ffmpeg = find_binary("ffmpeg")
    info = ffprobe_json(video_path)
    duration = max(0.5, float(info.get("format", {}).get("duration", 1.0) or 1.0))

    tmp_dir = proj / "media_processed" / "audit_tmp"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    timestamps = [duration * (i + 0.5) / 6.0 for i in range(6)]
    frames = []
    for idx, ts in enumerate(timestamps):
        png = tmp_dir / f"f_{idx}.png"
        run_cmd(
            [
                ffmpeg,
                "-y",
                "-ss",
                f"{ts:.2f}",
                "-i",
                str(video_path),
                "-frames:v",
                "1",
                "-vf",
                "scale=480:-2",
                str(png),
            ]
        )
        frames.append((ts, Image.open(png).convert("RGB")))

    tw, th = frames[0][1].size
    sheet = Image.new("RGB", (tw * 3, th * 2), (12, 12, 12))
    draw = ImageDraw.Draw(sheet)
    for idx, (ts, im) in enumerate(frames):
        x = (idx % 3) * tw
        y = (idx // 3) * th
        sheet.paste(im, (x, y))
        draw.rectangle([x + 6, y + 6, x + 92, y + 30], fill=(0, 0, 0))
        draw.text((x + 12, y + 11), f"{ts:.2f}s", fill=(255, 230, 120))

    out = proj / "media_processed" / out_name
    sheet.save(out)
    print(f"Saved 3x2 self-audit sheet -> {out}")
    return out


def main() -> None:
    parser = argparse.ArgumentParser(description="Lookdev comparison grid, grading, and self-audit sheet.")
    parser.add_argument("--project", required=True)
    parser.add_argument("--lookdev-grid", default="", help="Generate 2x2 style comparison from this video")
    parser.add_argument("--at", type=float, default=1.0, help="Timestamp in seconds for lookdev grid")
    parser.add_argument("--grade", default="", help="Grade this video with --style")
    parser.add_argument("--style", default="studio_clean_warm")
    parser.add_argument("--out", default="")
    parser.add_argument("--audit", default="", help="Generate 3x2 self-audit contact sheet from rendered video")
    args = parser.parse_args()

    proj = get_project_dir(args.project)
    if args.lookdev_grid:
        vp = Path(args.lookdev_grid) if Path(args.lookdev_grid).is_absolute() else proj / args.lookdev_grid
        render_lookdev_grid(args.project, vp, at_sec=args.at)
    if args.grade:
        src = Path(args.grade) if Path(args.grade).is_absolute() else proj / args.grade
        dst = Path(args.out) if args.out else proj / "media_processed" / f"{src.stem}_{args.style}.mp4"
        grade_video(src, dst, args.style)
    if args.audit:
        vp = Path(args.audit) if Path(args.audit).is_absolute() else proj / args.audit
        make_audit_sheet(args.project, vp)


if __name__ == "__main__":
    main()
