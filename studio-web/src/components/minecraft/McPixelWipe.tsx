import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";

export const McPixelWipe: React.FC<{ color?: string }> = ({ color = "#1f2937" }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const cols = 12;
  const rows = 8;

  const progress = interpolate(frame, [0, durationInFrames / 2, durationInFrames], [0, 1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "grid",
        gridTemplateColumns: `repeat(${cols}, 1fr)`,
        gridTemplateRows: `repeat(${rows}, 1fr)`,
        pointerEvents: "none",
      }}
    >
      {Array.from({ length: cols * rows }, (_, idx) => {
        const col = idx % cols;
        const row = Math.floor(idx / cols);
        const delay = ((col + row) / (cols + rows)) * 0.45;
        const local = Math.max(0, Math.min(1, (progress - delay) * 2.2));
        return (
          <div
            key={idx}
            style={{
              backgroundColor: color,
              opacity: local,
              transform: `scale(${0.6 + local * 0.45})`,
            }}
          />
        );
      })}
    </div>
  );
};
