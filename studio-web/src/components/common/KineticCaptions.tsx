import React from "react";
import type { Caption } from "@remotion/captions";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

export const KineticCaptions: React.FC<{
  captions: Caption[];
  isPortrait?: boolean;
}> = ({ captions, isPortrait = false }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const currentMs = (frame / fps) * 1000;

  const active = captions.find(
    (c) => currentMs >= c.startMs && currentMs <= c.endMs
  );
  if (!active) return null;

  const localFrame = Math.max(0, Math.round(((currentMs - active.startMs) / 1000) * fps));
  const pop = spring({ frame: localFrame, fps, config: { damping: 16, stiffness: 220 } });

  return (
    <div
      style={{
        position: "absolute",
        left: isPortrait ? 56 : 120,
        right: isPortrait ? 56 : 120,
        bottom: isPortrait ? 260 : 128,
        display: "flex",
        justifyContent: "center",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          transform: `scale(${0.92 + pop * 0.08})`,
          backgroundColor: "rgba(15, 18, 24, 0.78)",
          backdropFilter: "blur(8px)",
          border: "1.5px solid rgba(255, 255, 255, 0.22)",
          borderRadius: 16,
          padding: isPortrait ? "14px 24px" : "12px 28px",
          color: "#ffffff",
          fontSize: isPortrait ? 44 : 40,
          fontWeight: 800,
          lineHeight: 1.32,
          textAlign: "center",
          fontFamily: "'Microsoft YaHei', 'PingFang SC', sans-serif",
          textShadow: "0 2px 10px rgba(0, 0, 0, 0.65)",
          boxShadow: "0 12px 32px rgba(0, 0, 0, 0.45)",
        }}
      >
        {active.text}
      </div>
    </div>
  );
};
