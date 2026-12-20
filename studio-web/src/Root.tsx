import React from "react";
import { Composition } from "remotion";
import activeTimelineRaw from "./active-timeline.json";
import { MasterVideo } from "./compositions/MasterVideo";
import type { TimelineProject } from "./types";

const project = activeTimelineRaw as unknown as TimelineProject;

const calcTotalFrames = (tl: TimelineProject): number => {
  const fps = tl.fps || 30;
  let total = 0;
  tl.clips.forEach((clip, idx) => {
    total += Math.max(1, Math.round(clip.durationSec * fps));
    const isLast = idx === tl.clips.length - 1;
    const tType = clip.transitionOut?.type ?? "fade";
    if (!isLast && tType !== "none") {
      total -= clip.transitionOut?.durationFrames ?? 12;
    }
  });
  return Math.max(fps * 3, total);
};

export const RemotionRoot: React.FC = () => {
  const fps = project.fps || 30;
  const durationInFrames = calcTotalFrames(project);

  return (
    <>
      <Composition
        id="Master16x9"
        component={MasterVideo}
        durationInFrames={durationInFrames}
        fps={fps}
        width={1920}
        height={1080}
        defaultProps={{ project }}
      />
      <Composition
        id="Master9x16"
        component={MasterVideo}
        durationInFrames={durationInFrames}
        fps={fps}
        width={1080}
        height={1920}
        defaultProps={{ project }}
      />
    </>
  );
};
