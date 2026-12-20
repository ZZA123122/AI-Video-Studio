import type { Caption } from "@remotion/captions";

export interface ClipItem {
  id: string;
  label?: string;
  src: string;
  mediaType?: "video" | "image";
  inSec?: number;
  outSec?: number;
  durationSec: number;
  speed?: number;
  keepOriginalAudio?: boolean;
  volume?: number;
  transitionOut?: {
    type: "fade" | "slide" | "wipe" | "none";
    durationFrames?: number;
  };
}

export interface OverlayItem {
  id: string;
  plugin: "minecraft_ui" | "common";
  component:
    | "McAchievementToast"
    | "McCraftingTable"
    | "McHotbarProgress"
    | "McPixelWipe"
    | "ParamHud"
    | "BeforeAfterWipe";
  startSec: number;
  durationSec: number;
  props: Record<string, unknown>;
}

export interface TimelineProject {
  projectId: string;
  title?: string;
  fps: number;
  publicBase: string;
  activeLook?: string;
  clips: ClipItem[];
  overlays: OverlayItem[];
  audio?: {
    bgm?: {
      src: string;
      volume?: number;
      bpm?: number;
      beatGridSec?: number[];
    };
    voiceover?: {
      src: string;
      volume?: number;
    };
  };
  captions: Caption[];
}
