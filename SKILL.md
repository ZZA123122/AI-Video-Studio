---
name: ai-video-studio
description: Conversational AI Video Production Studio at D:\ai-video-studio. Use whenever the user drops raw video/audio/3D assets to produce, rough-cut, live-preview (Remotion Studio), apply Minecraft/custom VFX, subtitle via D:\2ByteASR, color-grade, or render 16:9 (Bilibili/YouTube) and 9:16 (Douyin/Xiaohongshu) videos.
---

# AI Video Studio (`D:\ai-video-studio`)

## Core Role Split
- **User = Director & Art Director**: drops raw footage into `D:\ai-video-studio\projects\<slug>\inbox\`, describes ideas, previews live in browser (`http://localhost:3000`), and gives art direction.
- **Agent = Full Post-Production Pipeline**: runs Python scripts, edits `timeline.json`, triggers external plugins/skills, self-audits frames, and renders final MP4s.

## Tooling & Open-Source Stack (Reuse, Never Reinvent)
- **Python venv**: `D:\ai-video-studio\.venv\Scripts\python.exe` (`auto-editor`, `scenedetect`, `librosa`, `soundfile`, `pillow`, `numpy`)
- **Subtitles**: Reuse local `D:\2ByteASR` -> bridge via `pipeline/subtitle_2byteasr.py` into `@remotion/captions` JSON
- **Live Preview & Render**: `D:\ai-video-studio\studio-web` (Remotion Studio with `Master16x9` & `Master9x16`, `@remotion/captions`, `@remotion/transitions`, built-in Minecraft 2D UI components)
- **Multimodal AI**: Installed `qianwen-vision`, `qianwen-audio-tts`, `qianwen-image-generation`, `qianwen-video-generation`, `tripo-3d`
- **Plugin Registry**: `D:\ai-video-studio\adapters\registry.json`

## Standard Workflow
1. **Ingest**: `python pipeline/ingest.py --project <slug>` (scans `inbox/`, auto-timelapses long 3D print videos; optional `--auto-cut <speech.mp4>` runs `auto-editor`).
2. **Scene Split & Highlights**: `python pipeline/select_highlights.py --project <slug> --video <file>` -> inspect keyframes via `qianwen-vision` or `read_file`.
3. **Beats & Mix**: `python pipeline/beat_and_mix.py --project <slug> --bgm <bgm>` (`librosa` beat grid).
4. **Subtitles**: Import `D:\2ByteASR` `.srt`/`.json` via `python pipeline/subtitle_2byteasr.py --project <slug> --input <file>`.
5. **Lookdev**: Generate 4-style color comparison via `python pipeline/lookdev_and_audit.py --project <slug> --lookdev-grid <video>` and show user before final grade.
6. **Sync & Live Preview**:
   - `python pipeline/sync_to_studio.py --project <slug>`
   - Start `npm run studio` in `D:\ai-video-studio\studio-web` so user previews live at `http://localhost:3000`.
   - Any chat edit updates `projects/<slug>/timeline.json` -> re-run `sync_to_studio.py` -> browser hot-reloads in <1s.
7. **Render & Self-Audit**:
   - `npm run render:16x9 -- ..\projects\<slug>\exports\final_16x9.mp4`
   - `npm run render:9x16 -- ..\projects\<slug>\exports\final_9x16.mp4`
   - Run `python pipeline/lookdev_and_audit.py --project <slug> --audit exports/final_16x9.mp4` and inspect the 3x2 sheet with `read_file`.
