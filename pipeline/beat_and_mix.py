"""Detect BGM beat timestamps via librosa and optionally mix BGM + voiceover with FFmpeg sidechain ducking."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import librosa

from common import find_binary, get_project_dir, load_timeline, run_cmd, save_timeline


def detect_beats(audio_path: Path) -> dict:
    y, sr = librosa.load(str(audio_path), sr=22050, mono=True)
    tempo, beat_frames = librosa.beat.beat_track(y=y, sr=sr)
    beat_times = librosa.frames_to_time(beat_frames, sr=sr)
    bpm = float(tempo[0]) if hasattr(tempo, "__len__") else float(tempo)
    return {
        "bpm": round(bpm, 2),
        "durationSec": round(float(librosa.get_duration(y=y, sr=sr)), 3),
        "beatGridSec": [round(float(t), 3) for t in beat_times],
    }


def mix_with_ducking(bgm_path: Path, vo_path: Path, out_wav: Path, bgm_vol: float = 0.35) -> None:
    ffmpeg = find_binary("ffmpeg")
    filter_complex = (
        f"[0:a]volume={bgm_vol}[bgm];"
        f"[bgm][1:a]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=250[ducked];"
        f"[ducked][1:a]amix=inputs=2:duration=longest:normalize=0[out]"
    )
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-i",
            str(bgm_path),
            "-i",
            str(vo_path),
            "-filter_complex",
            filter_complex,
            "-map",
            "[out]",
            str(out_wav),
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze BGM beats via librosa & update timeline.")
    parser.add_argument("--project", required=True)
    parser.add_argument("--bgm", required=True, help="Relative or absolute path to BGM file")
    parser.add_argument("--vo", default="", help="Optional voiceover file to create ducked mix")
    args = parser.parse_args()

    proj = get_project_dir(args.project)
    bgm_path = Path(args.bgm) if Path(args.bgm).is_absolute() else proj / args.bgm
    info = detect_beats(bgm_path)

    out_json = proj / "media_processed" / "beats.json"
    out_json.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")

    tl = load_timeline(args.project)
    if tl:
        tl.setdefault("audio", {}).setdefault("bgm", {})["beatGridSec"] = info["beatGridSec"]
        tl["audio"]["bgm"]["bpm"] = info["bpm"]
        save_timeline(args.project, tl)

    if args.vo:
        vo_path = Path(args.vo) if Path(args.vo).is_absolute() else proj / args.vo
        mixed = proj / "media_processed" / "bgm_vo_mixed.wav"
        mix_with_ducking(bgm_path, vo_path, mixed)
        print(f"Mixed audio with sidechain ducking -> {mixed}")

    print(f"Detected {len(info['beatGridSec'])} beats @ {info['bpm']} BPM -> {out_json}")


if __name__ == "__main__":
    main()
