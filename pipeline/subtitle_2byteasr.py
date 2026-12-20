"""Bridge local D:/2ByteASR subtitle outputs (.srt or word-level JSON) into @remotion/captions format.

Avoids reinstalling Whisper or reinventing ASR/alignment: reuses D:/2ByteASR directly.
"""

from __future__ import annotations

import argparse
import json
import os
import re
from pathlib import Path
from typing import Any

from common import get_project_dir, load_timeline, save_timeline

TWO_BYTE_ASR_DIR = Path(os.environ.get("TWO_BYTE_ASR_DIR", r"D:\2ByteASR"))

SRT_TIME_RE = re.compile(
    r"(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})"
)


def _to_ms(h: str, m: str, s: str, ms: str) -> int:
    return ((int(h) * 3600 + int(m) * 60 + int(s)) * 1000) + int(ms)


def parse_srt_to_remotion_captions(srt_path: Path) -> list[dict[str, Any]]:
    """Parse an SRT file (e.g., produced by D:/2ByteASR) into @remotion/captions Caption[] JSON."""
    raw = srt_path.read_text(encoding="utf-8-sig", errors="replace").strip()
    blocks = re.split(r"\r?\n\s*\r?\n", raw)
    captions: list[dict[str, Any]] = []

    for block in blocks:
        lines = [ln.strip() for ln in block.splitlines() if ln.strip()]
        if len(lines) < 2:
            continue
        time_line_idx = 1 if SRT_TIME_RE.search(lines[1]) else 0
        m = SRT_TIME_RE.search(lines[time_line_idx])
        if not m:
            continue
        start_ms = _to_ms(*m.groups()[:4])
        end_ms = _to_ms(*m.groups()[4:])
        text = " ".join(lines[time_line_idx + 1 :]).strip()
        if not text:
            continue
        captions.append(
            {
                "text": text,
                "startMs": start_ms,
                "endMs": end_ms,
                "timestampMs": start_ms,
                "confidence": 1.0,
            }
        )
    return captions


def parse_2byteasr_json(json_path: Path) -> list[dict[str, Any]]:
    """Convert D:/2ByteASR word-level or cue-level JSON into @remotion/captions Caption[] JSON."""
    data = json.loads(json_path.read_text(encoding="utf-8-sig"))
    items = data.get("words") or data.get("cues") or data.get("segments") or (data if isinstance(data, list) else [])
    captions: list[dict[str, Any]] = []
    for item in items:
        text = str(item.get("text", "")).strip()
        if not text:
            continue
        start_ms = int(item.get("startMs") or round(float(item.get("start", 0.0)) * 1000))
        end_ms = int(item.get("endMs") or round(float(item.get("end", 0.0)) * 1000))
        captions.append(
            {
                "text": text,
                "startMs": start_ms,
                "endMs": max(end_ms, start_ms + 100),
                "timestampMs": start_ms,
                "confidence": item.get("confidence", 1.0),
            }
        )
    return captions


def import_subtitles(project_slug: str, subtitle_file: Path, update_timeline: bool = True) -> Path:
    proj = get_project_dir(project_slug)
    if subtitle_file.suffix.lower() == ".srt":
        captions = parse_srt_to_remotion_captions(subtitle_file)
    elif subtitle_file.suffix.lower() == ".json":
        captions = parse_2byteasr_json(subtitle_file)
    else:
        raise ValueError(f"Unsupported subtitle format: {subtitle_file.suffix}")

    out_path = proj / "media_processed" / "captions.json"
    out_path.write_text(json.dumps(captions, ensure_ascii=False, indent=2), encoding="utf-8")

    if update_timeline:
        tl = load_timeline(project_slug)
        if tl:
            tl["captions"] = captions
            save_timeline(project_slug, tl)

    print(f"Imported {len(captions)} captions from {subtitle_file.name} -> {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Bridge D:/2ByteASR subtitles into Remotion captions.")
    parser.add_argument("--project", required=True)
    parser.add_argument("--input", required=True, help="Path to .srt or .json exported by D:/2ByteASR")
    parser.add_argument("--no-timeline", action="store_true", help="Do not update timeline.json directly")
    args = parser.parse_args()
    import_subtitles(args.project, Path(args.input), update_timeline=not args.no_timeline)


if __name__ == "__main__":
    main()
