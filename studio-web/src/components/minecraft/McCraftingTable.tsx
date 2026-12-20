import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface McCraftingTableProps {
  inputs?: string[];
  outputLabel?: string;
}

export const McCraftingTable: React.FC<McCraftingTableProps> = ({
  inputs = ["AI 建模", "光敏树脂", "手工漆面"],
  outputLabel = "定制手办 Lv.99",
}) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const pop = spring({ frame, fps, config: { damping: 13, stiffness: 150 } });
  const outFade = interpolate(
    frame,
    [Math.max(0, durationInFrames - 10), durationInFrames],
    [1, 0],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp" }
  );
  const arrowFill = interpolate(frame, [16, 40], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const resultPop = spring({
    frame: Math.max(0, frame - 36),
    fps,
    config: { damping: 10, stiffness: 180 },
  });

  const slots = Array.from({ length: 9 }, (_, i) => {
    if (i === 1) return inputs[0] ?? "";
    if (i === 4) return inputs[1] ?? "";
    if (i === 7) return inputs[2] ?? "";
    return "";
  });

  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        opacity: outFade,
      }}
    >
      <div
        style={{
          transform: `scale(${pop})`,
          backgroundColor: "#c6c6c6",
          border: "6px solid #373737",
          boxShadow: "inset 4px 4px 0 #ffffff, inset -4px -4px 0 #555555, 0 20px 60px rgba(0,0,0,0.7)",
          padding: "26px 32px",
          fontFamily: "'Courier New', 'Microsoft YaHei', monospace",
        }}
      >
        <div style={{ fontSize: 22, fontWeight: 800, color: "#3f3f3f", marginBottom: 16 }}>
          合成台 · CRAFTING
        </div>
        <div style={{ display: "flex", alignItems: "center", gap: 28 }}>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(3, 84px)",
              gridTemplateRows: "repeat(3, 84px)",
              gap: 6,
            }}
          >
            {slots.map((label, idx) => {
              const slotAppear = spring({
                frame: Math.max(0, frame - idx * 2),
                fps,
                config: { damping: 14 },
              });
              return (
                <div
                  key={idx}
                  style={{
                    backgroundColor: "#8b8b8b",
                    borderTop: "4px solid #373737",
                    borderLeft: "4px solid #373737",
                    borderRight: "4px solid #ffffff",
                    borderBottom: "4px solid #ffffff",
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "center",
                    textAlign: "center",
                    padding: 4,
                  }}
                >
                  {label ? (
                    <div
                      style={{
                        transform: `scale(${slotAppear})`,
                        backgroundColor: "#3b82f6",
                        color: "#ffffff",
                        fontSize: 15,
                        fontWeight: 800,
                        padding: "6px 6px",
                        border: "2px solid #1e3a8a",
                        lineHeight: 1.15,
                      }}
                    >
                      {label}
                    </div>
                  ) : null}
                </div>
              );
            })}
          </div>

          <div
            style={{
              width: 72,
              height: 22,
              backgroundColor: "#8b8b8b",
              border: "3px solid #373737",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                width: `${arrowFill * 100}%`,
                height: "100%",
                backgroundColor: "#22c55e",
              }}
            />
          </div>

          <div
            style={{
              width: 112,
              height: 112,
              backgroundColor: "#8b8b8b",
              borderTop: "4px solid #373737",
              borderLeft: "4px solid #373737",
              borderRight: "4px solid #ffffff",
              borderBottom: "4px solid #ffffff",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              padding: 8,
            }}
          >
            <div
              style={{
                transform: `scale(${resultPop})`,
                backgroundColor: "#f59e0b",
                border: "3px solid #78350f",
                color: "#fffbeb",
                fontSize: 17,
                fontWeight: 900,
                textAlign: "center",
                padding: "10px 6px",
                boxShadow: "0 0 24px rgba(250, 204, 21, 0.85)",
              }}
            >
              {outputLabel}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
