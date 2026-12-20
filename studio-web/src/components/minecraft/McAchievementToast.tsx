import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface McAchievementToastProps {
  title?: string;
  subtitle?: string;
  iconText?: string;
}

export const McAchievementToast: React.FC<McAchievementToastProps> = ({
  title = "成就达成！",
  subtitle = "从提示词到实体手办",
  iconText = "★",
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 160 } });
  const exit = interpolate(
    frame,
    [Math.max(0, durationInFrames - 12), durationInFrames],
    [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const translateX = interpolate(enter - exit, [0, 1], [460, 0]);

  return (
    <div
      style={{
        position: "absolute",
        top: 44,
        right: 36,
        transform: `translateX(${translateX}px)`,
        display: "flex",
        alignItems: "center",
        gap: 16,
        padding: "14px 22px",
        backgroundColor: "#212121",
        border: "4px solid #555555",
        boxShadow: "inset 0 0 0 3px #111111, 0 10px 28px rgba(0,0,0,0.65)",
        fontFamily: "'Courier New', 'Microsoft YaHei', monospace",
        imageRendering: "pixelated",
      }}
    >
      <div
        style={{
          width: 48,
          height: 48,
          backgroundColor: "#3b3b3b",
          border: "3px solid #7f7f7f",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 28,
          color: "#ffdd44",
          textShadow: "2px 2px 0 #5c3b00",
        }}
      >
        {iconText}
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 4 }}>
        <div
          style={{
            color: "#ffff55",
            fontSize: 22,
            fontWeight: 800,
            letterSpacing: 1,
            textShadow: "2px 2px 0 #3f3f00",
          }}
        >
          {title}
        </div>
        <div
          style={{
            color: "#ffffff",
            fontSize: 19,
            fontWeight: 600,
            textShadow: "2px 2px 0 #222222",
          }}
        >
          {subtitle}
        </div>
      </div>
    </div>
  );
};
