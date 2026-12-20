"""Generate a self-contained demo figurine project to verify the entire D:/ai-video-studio pipeline end-to-end."""

from __future__ import annotations

import json
import math
import struct
import wave
from pathlib import Path

from common import find_binary, get_project_dir, run_cmd, save_timeline


def _make_demo_bgm(out_wav: Path, duration_sec: float = 14.0, sr: int = 22050) -> None:
    """Create a clean 120 BPM rhythmic synth beat WAV so librosa beat detection has crisp peaks."""
    n_samples = int(duration_sec * sr)
    bpm = 120.0
    beat_sec = 60.0 / bpm
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        frames = bytearray()
        for i in range(n_samples):
            t = i / sr
            in_beat = t % beat_sec
            # Kick pulse at every beat
            kick = math.exp(-in_beat * 28.0) * math.sin(2 * math.pi * (110.0 * math.exp(-in_beat * 12.0)) * in_beat)
            # Soft chord pad
            pad = 0.14 * (
                math.sin(2 * math.pi * 220.0 * t)
                + 0.7 * math.sin(2 * math.pi * 277.18 * t)
                + 0.6 * math.sin(2 * math.pi * 329.63 * t)
            )
            sample = max(-0.95, min(0.95, 0.55 * kick + pad))
            frames.extend(struct.pack("<h", int(sample * 32767)))
        wf.writeframes(bytes(frames))


def _make_color_clip(out_mp4: Path, color: str, duration_sec: float, label: str) -> None:
    ffmpeg = find_binary("ffmpeg")
    vf = (
        f"drawbox=x=120:y=120:w=1680:h=840:color=white@0.08:t=fill,"
        f"drawbox=x=120:y=120:w=1680:h=840:color=white@0.35:t=4"
    )
    run_cmd(
        [
            ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c={color}:s=1920x1080:r=30:d={duration_sec}",
            "-vf",
            vf,
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "ultrafast",
            str(out_mp4),
        ]
    )


def create_demo(project_slug: str = "demo-figurine") -> None:
    proj = get_project_dir(project_slug)
    inbox = proj / "inbox"

    _make_color_clip(inbox / "01_hook_showcase.mp4", "#1e293b", 3.5, "HOOK")
    _make_color_clip(inbox / "02_ai_modeling.mp4", "#0f172a", 3.5, "AI_MODELING")
    _make_color_clip(inbox / "03_3d_printing.mp4", "#172554", 3.5, "PRINTING")
    _make_color_clip(inbox / "04_painting_final.mp4", "#3b0764", 4.0, "PAINTING_FINAL")
    _make_demo_bgm(inbox / "demo_bgm.wav", duration_sec=14.0)

    sample_srt = inbox / "demo_2byteasr.srt"
    sample_srt.write_text(
        "\n".join(
            [
                "1",
                "00:00:00,200 --> 00:00:02,800",
                "只用一句提示词，我做出了桌面上的实体手办！",
                "",
                "2",
                "00:00:03,100 --> 00:00:06,000",
                "第一步：AI 建模生成高精度 3D 模型",
                "",
                "3",
                "00:00:06,300 --> 00:00:09,200",
                "第二步：光固化 3D 打印 14 小时，拆支撑超解压",
                "",
                "4",
                "00:00:09,500 --> 00:00:12,800",
                "第三步：打磨喷涂手工上色，最终成品质感拉满！",
                "",
            ]
        ),
        encoding="utf-8",
    )

    timeline = {
        "projectId": project_slug,
        "title": "AI 建模 + 3D 打印 + 手工上色手办诞生记（Demo）",
        "fps": 30,
        "publicBase": f"projects/{project_slug}",
        "activeLook": "studio_clean_warm",
        "clips": [
            {
                "id": "clip_hook",
                "label": "成品反差开场",
                "src": "inbox/01_hook_showcase.mp4",
                "durationSec": 3.5,
                "transitionOut": {"type": "fade", "durationFrames": 10},
            },
            {
                "id": "clip_model",
                "label": "AI 建模",
                "src": "inbox/02_ai_modeling.mp4",
                "durationSec": 3.5,
                "transitionOut": {"type": "slide", "durationFrames": 10},
            },
            {
                "id": "clip_print",
                "label": "3D 打印",
                "src": "inbox/03_3d_printing.mp4",
                "durationSec": 3.5,
                "transitionOut": {"type": "wipe", "durationFrames": 10},
            },
            {
                "id": "clip_final",
                "label": "手工上色与定妆",
                "src": "inbox/04_painting_final.mp4",
                "durationSec": 4.0,
                "transitionOut": {"type": "none", "durationFrames": 0},
            },
        ],
        "overlays": [
            {
                "id": "ov_ach",
                "plugin": "minecraft_ui",
                "component": "McAchievementToast",
                "startSec": 0.3,
                "durationSec": 2.6,
                "props": {"title": "成就达成！", "subtitle": "从提示词到实体手办"},
            },
            {
                "id": "ov_craft",
                "plugin": "minecraft_ui",
                "component": "McCraftingTable",
                "startSec": 3.2,
                "durationSec": 2.8,
                "props": {
                    "inputs": ["AI 建模", "光敏树脂", "手工漆面"],
                    "outputLabel": "定制手办 Lv.99",
                },
            },
            {
                "id": "ov_hud",
                "plugin": "common",
                "component": "ParamHud",
                "startSec": 6.2,
                "durationSec": 3.0,
                "props": {
                    "badge": "STAGE 02 · SLA PRINT",
                    "headline": "光固化 3D 打印",
                    "metrics": ["层高 0.03mm", "耗时 14h20m"],
                },
            },
            {
                "id": "ov_hotbar",
                "plugin": "minecraft_ui",
                "component": "McHotbarProgress",
                "startSec": 9.3,
                "durationSec": 3.8,
                "props": {"activeIndex": 4},
            },
        ],
        "audio": {
            "bgm": {"src": "inbox/demo_bgm.wav", "volume": 0.45}
        },
        "captions": [],
    }
    save_timeline(project_slug, timeline)
    print(f"Created demo project at {proj}")


if __name__ == "__main__":
    create_demo()
