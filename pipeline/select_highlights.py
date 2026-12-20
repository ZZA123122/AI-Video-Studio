"""Detect scene boundaries and export midpoint keyframes via PySceneDetect.

Output media_processed/scenes.json can then be scored by qianwen-vision or direct visual inspection.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from scenedetect import ContentDetector, detect

from common import find_binary, get_project_dir, run_cmd


def extract_frame(video_path: Path, at_sec: float, out_png: Path) -> None:
    ffmpeg = find_binary("ffmpeg")
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-ss",
            f"{at_sec:.3f}",
            "-i",
            str(video_path),
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(out_png),
        ]
    )


def analyze_video_scenes(project_slug: str, video_rel_or_abs: str, threshold: float = 27.0) -> Path:
    proj = get_project_dir(project_slug)
    video_path = Path(video_rel_or_abs)
    if not video_path.is_absolute():
        video_path = proj / video_rel_or_abs

    keyframes_dir = proj / "media_processed" / "keyframes" / video_path.stem
    keyframes_dir.mkdir(parents=True, exist_ok=True)

    scene_list = detect(str(video_path), ContentDetector(threshold=threshold))
    scenes_out = []

    if not scene_list:
        # Single continuous shot
        kf = keyframes_dir / "scene_001.png"
        extract_frame(video_path, 0.5, kf)
        scenes_out.append(
            {
                "sceneIndex": 1,
                "startSec": 0.0,
                "endSec": None,
                "keyframe": str(kf.relative_to(proj)).replace("\\", "/"),
            }
        )
    else:
        for idx, (start_tc, end_tc) in enumerate(scene_list, start=1):
            start_s = start_tc.get_seconds()
            end_s = end_tc.get_seconds()
            mid_s = (start_s + end_s) / 2.0
            kf = keyframes_dir / f"scene_{idx:03d}.png"
            extract_frame(video_path, mid_s, kf)
            scenes_out.append(
                {
                    "sceneIndex": idx,
                    "startSec": round(start_s, 3),
                    "endSec": round(end_s, 3),
                    "durationSec": round(end_s - start_s, 3),
                    "keyframe": str(kf.relative_to(proj)).replace("\\", "/"),
                }
            )

    out_path = proj / "media_processed" / f"scenes_{video_path.stem}.json"
    out_path.write_text(
        json.dumps({"video": video_path.name, "scenes": scenes_out}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Detected {len(scenes_out)} scenes -> {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Split scenes and extract keyframes via PySceneDetect.")
    parser.add_argument("--project", required=True)
    parser.add_argument("--video", required=True, help="Relative path inside project or absolute path")
    parser.add_argument("--threshold", type=float, default=27.0)
    args = parser.parse_args()
    analyze_video_scenes(args.project, args.video, threshold=args.threshold)


if __name__ == "__main__":
    main()
