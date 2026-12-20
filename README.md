# AI Video Studio (Chat-to-Timeline)

> **你只负责给素材、提想法和美术把控；AI 负责看片、粗剪、实时预览、调外部软件生成特效、渲染双画幅成片与多平台分发。**
>
> A conversational, open-source-first AI video production studio powered by **Remotion Studio**, **FFmpeg**, **Python**, and pluggable VFX/publishing adapters.

---

## 核心特性 / Highlights

- **对话式改片 + 1 秒实时预览（Remotion Studio）**：所有剪辑决策沉淀在 `timeline.json`，AI 修改时间轴后浏览器热重载，无需反复等待 MP4 导出即可拖拽审片。
- **双画幅同源渲染（Master-Once, Render-Multi）**：一份时间轴自动输出 **16:9 横屏（B站 / YouTube）** 与 **9:16 竖屏（抖音 / 小红书）**，自带安全区字幕与动态排版。
- **内置《我的世界》像素 UI 动效组件**：
  - `McAchievementToast`（成就达成弹窗）
  - `McCraftingTable`（3×3 合成台合成动画）
  - `McHotbarProgress`（底部物品栏阶段进度条）
  - `McPixelWipe`（像素方块擦除转场）
- **零重复造轮子的开源管线**：
  - `wyattblue/auto-editor`：自动切除口播静音气口与废片
  - `Breakthrough/PySceneDetect`：自动镜头切分与关键帧提取
  - `librosa`：BGM 鼓点自动检测，支持精准卡点
  - `@remotion/captions` + `@remotion/transitions`：动态卡点字幕与平滑转场
  - 本地 `2ByteASR` 桥接：直接把 `.srt` / 词级时间戳转成 Remotion 字幕 JSON
- **Lookdev 调色对比 + 视觉自审**：一键生成 4 风格调色 2×2 样张对比图，以及交付前 3×2 抽帧质检拼图。
- **可插拔外部软件总线**：通过 `adapters/registry.json` 按需扩展 BlenderMCP（MC 3D 方块拼装 / 白模转场）、千问 VACE、ComfyUI、`dreammis/social-auto-upload`（四平台自动上传）等。

---

## 系统架构 / Architecture

```mermaid
flowchart TD
    User["Director / Art Director (Footage + Chat Feedback)"] --> Agent["AI Agent Orchestrator (SKILL.md)"]
    User <--> Preview["Remotion Studio Live Preview (localhost:3000)"]

    subgraph Pipeline["Python Media Pipeline (Open-Source Stack)"]
        Ingest["ingest.py (FFmpeg 60fps Timelapse + auto-editor)"]
        Scenes["select_highlights.py (PySceneDetect + Vision AI)"]
        Beats["beat_and_mix.py (librosa Beat Grid + Ducking)"]
        Subs["subtitle_2byteasr.py (2ByteASR SRT -> @remotion/captions)"]
        Look["lookdev_and_audit.py (4-Style Lookdev + 3x2 Audit)"]
    end

    subgraph Engine["Core Timeline & Render Engine"]
        TL["timeline.json (Single Source of Truth)"]
        Remotion["Remotion (Master16x9 & Master9x16 + Minecraft UI)"]
    end

    subgraph Plugins["Pluggable Adapters (adapters/registry.json)"]
        P1["minecraft_ui (Phase 1 Built-in)"]
        P2["blender_mcp (Phase 2: 3D Voxel / Clay Turntable)"]
        P3["social_auto_upload (Phase 3: Bilibili / Douyin / XHS / YouTube)"]
    end

    Agent --> Pipeline
    Pipeline --> TL
    Agent <--> TL
    TL <--> Plugins
    TL --> Remotion
    Remotion <--> Preview
```

---

## 快速开始 / Quick Start (Windows)

### 1. 克隆并一键初始化环境
`setup.ps1` 会自动在仓库目录内安装便携版 Node.js LTS、FFmpeg（若本机未装）、Python `.venv` 及 Remotion 依赖，不污染系统盘：

```powershell
git clone https://github.com/<your-username>/ai-video-studio.git
cd ai-video-studio
.\setup.ps1
```

### 2. 跑通内置 Demo（手办制作 4 幕示例）

```powershell
# 生成示例素材、提取鼓点、导入字幕、生成 Lookdev 对比图并同步到 Remotion Studio
.\.venv\Scripts\python.exe pipeline\create_demo_project.py
.\.venv\Scripts\python.exe pipeline\ingest.py --project demo-figurine
.\.venv\Scripts\python.exe pipeline\beat_and_mix.py --project demo-figurine --bgm inbox/demo_bgm.wav
.\.venv\Scripts\python.exe pipeline\subtitle_2byteasr.py --project demo-figurine --input projects\demo-figurine\inbox\demo_2byteasr.srt
.\.venv\Scripts\python.exe pipeline\lookdev_and_audit.py --project demo-figurine --lookdev-grid inbox/04_painting_final.mp4 --at 1.0
.\.venv\Scripts\python.exe pipeline\sync_to_studio.py --project demo-figurine
```

### 3. 启动浏览器实时预览

```powershell
.\start-preview.ps1
# 浏览器打开 http://localhost:3000 即可切换 Master16x9 / Master9x16 实时预览
```

### 4. 导出双画幅成片 + 自动视觉质检

```powershell
cd studio-web
npm run render:16x9 -- ..\projects\demo-figurine\exports\demo_16x9.mp4
npm run render:9x16 -- ..\projects\demo-figurine\exports\demo_9x16.mp4
cd ..
.\.venv\Scripts\python.exe pipeline\lookdev_and_audit.py --project demo-figurine --audit exports/demo_16x9.mp4
```

---

## 目录结构 / Repository Structure

```text
ai-video-studio/
├── studio-web/              # Remotion 实时预览与双画幅合成前端
│   └── src/
│       ├── compositions/    # MasterVideo.tsx (16:9 & 9:16)
│       └── components/
│           ├── common/      # KineticCaptions, ParamHud, BeforeAfterWipe
│           └── minecraft/   # McAchievementToast, McCraftingTable, McHotbarProgress, McPixelWipe
├── pipeline/                # Python 媒体预处理、卡点、字幕桥接、调色与自审脚本
├── adapters/                # 可插拔外部软件注册表 (registry.json)
├── projects/                # 每期视频独立隔离 (inbox / media_processed / exports)
├── SKILL.md                 # AI Agent Skill 定义（支持 Antigravity / Claude Code / Cursor）
├── setup.ps1                # Windows 一键初始化脚本
├── start-preview.ps1        # 一键启动 Remotion Studio 实时预览
└── requirements.txt         # Python 开源依赖清单
```

---

## 路线图 / Roadmap

- [x] **Phase 1**：Remotion 实时预览 + 双画幅渲染 + 4 套 MC 像素 UI 动效 + Python 开源预处理管线 + `2ByteASR` 字幕桥接 + 4 风格 Lookdev 与视觉自审。
- [ ] **Phase 2**：接入 [BlenderMCP](https://github.com/ahujasid/mcp-for-blender) 与无头 Blender 脚本，支持手办 `.glb/.stl` 一键 **MC 3D 方块拼装动画** 与 **白模转场**。
- [ ] **Phase 3**：接入 [social-auto-upload](https://github.com/dreammis/social-auto-upload)，实现 B站 / 抖音 / 小红书 / YouTube 四平台自动打包与上传存草稿。

---

## 致谢 / Credits

Built on top of awesome open-source projects:
- [Remotion](https://github.com/remotion-dev/remotion) (`@remotion/captions`, `@remotion/transitions`)
- [auto-editor](https://github.com/wyattblue/auto-editor)
- [PySceneDetect](https://github.com/Breakthrough/PySceneDetect)
- [librosa](https://github.com/librosa/librosa)
- [FFmpeg](https://ffmpeg.org/)
- Planned integrations: [BlenderMCP](https://github.com/ahujasid/mcp-for-blender), [social-auto-upload](https://github.com/dreammis/social-auto-upload)

## License

MIT License — see [LICENSE](LICENSE).
