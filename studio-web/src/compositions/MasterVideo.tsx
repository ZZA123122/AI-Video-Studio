import React from "react";
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  staticFile,
  useVideoConfig,
} from "remotion";
import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import type { OverlayItem, TimelineProject } from "../types";
import { KineticCaptions } from "../components/common/KineticCaptions";
import { ParamHud } from "../components/common/ParamHud";
import { BeforeAfterWipe } from "../components/common/BeforeAfterWipe";
import { McAchievementToast } from "../components/minecraft/McAchievementToast";
import { McCraftingTable } from "../components/minecraft/McCraftingTable";
import { McHotbarProgress } from "../components/minecraft/McHotbarProgress";
import { McPixelWipe } from "../components/minecraft/McPixelWipe";

const renderOverlay = (ov: OverlayItem, publicBase: string) => {
  const p = ov.props as Record<string, any>;
  switch (ov.component) {
    case "McAchievementToast":
      return <McAchievementToast {...p} />;
    case "McCraftingTable":
      return <McCraftingTable {...p} />;
    case "McHotbarProgress":
      return <McHotbarProgress {...p} />;
    case "McPixelWipe":
      return <McPixelWipe {...p} />;
    case "ParamHud":
      return <ParamHud {...p} />;
    case "BeforeAfterWipe":
      return <BeforeAfterWipe {...p} publicBase={publicBase} />;
    default:
      return null;
  }
};

export const MasterVideo: React.FC<{ project: TimelineProject }> = ({ project }) => {
  const { fps, width, height } = useVideoConfig();
  const isPortrait = height > width;
  const resolveAsset = (rel: string) =>
    staticFile(project.publicBase ? `${project.publicBase}/${rel}` : rel);

  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0e14" }}>
      <TransitionSeries>
        {project.clips.map((clip, idx) => {
          const durationFrames = Math.max(1, Math.round(clip.durationSec * fps));
          const startFrom = Math.round((clip.inSec ?? 0) * fps);
          const transitionType = clip.transitionOut?.type ?? "fade";
          const transitionFrames = clip.transitionOut?.durationFrames ?? 12;
          const isLast = idx === project.clips.length - 1;

          return (
            <React.Fragment key={clip.id}>
              <TransitionSeries.Sequence durationInFrames={durationFrames}>
                <AbsoluteFill>
                  {clip.mediaType === "image" ? (
                    <Img
                      src={resolveAsset(clip.src)}
                      style={{ width: "100%", height: "100%", objectFit: "cover" }}
                    />
                  ) : (
                    <OffthreadVideo
                      src={resolveAsset(clip.src)}
                      startFrom={startFrom}
                      playbackRate={clip.speed ?? 1}
                      muted={!clip.keepOriginalAudio}
                      volume={clip.volume ?? 1}
                      style={{ width: "100%", height: "100%", objectFit: "cover" }}
                    />
                  )}
                </AbsoluteFill>
              </TransitionSeries.Sequence>

              {!isLast && transitionType !== "none" ? (
                <TransitionSeries.Transition
                  presentation={
                    (transitionType === "slide"
                      ? slide()
                      : transitionType === "wipe"
                        ? wipe()
                        : fade()) as any
                  }
                  timing={linearTiming({ durationInFrames: transitionFrames })}
                />
              ) : null}
            </React.Fragment>
          );
        })}
      </TransitionSeries>

      {project.overlays.map((ov) => {
        const from = Math.max(0, Math.round(ov.startSec * fps));
        const dur = Math.max(1, Math.round(ov.durationSec * fps));
        return (
          <Sequence key={ov.id} from={from} durationInFrames={dur}>
            {renderOverlay(ov, project.publicBase)}
          </Sequence>
        );
      })}

      {project.captions && project.captions.length > 0 ? (
        <KineticCaptions captions={project.captions} isPortrait={isPortrait} />
      ) : null}

      {project.audio?.bgm?.src ? (
        <Audio
          src={resolveAsset(project.audio.bgm.src)}
          volume={project.audio.bgm.volume ?? 0.35}
        />
      ) : null}

      {project.audio?.voiceover?.src ? (
        <Audio
          src={resolveAsset(project.audio.voiceover.src)}
          volume={project.audio.voiceover.volume ?? 1.0}
        />
      ) : null}
    </AbsoluteFill>
  );
};
