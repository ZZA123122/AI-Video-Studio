import React from "react";
import { Img, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export interface BeforeAfterWipeProps {
  beforeSrc?: string;
  afterSrc?: string;
  beforeLabel?: string;
  afterLabel?: string;
  publicBase?: string;
}

export const BeforeAfterWipe: React.FC<BeforeAfterWipeProps> = ({
  beforeSrc,
  afterSrc,
  beforeLabel = "AI 3D 白模",
  afterLabel = "手涂实体成品",
  publicBase = "",
}) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const splitPct = interpolate(frame, [10, Math.max(20, durationInFrames - 10)], [12, 88], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const resolve = (s?: string) => (s ? staticFile(publicBase ? `${publicBase}/${s}` : s) : "");

  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden" }}>
      {afterSrc ? (
        <Img
          src={resolve(afterSrc)}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
      ) : (
        <div
          style={{
            width: "100%",
            height: "100%",
            background: "linear-gradient(135deg, #f97316, #ec4899)",
          }}
        />
      )}

      <div
        style={{
          position: "absolute",
          inset: 0,
          clipPath: `inset(0 ${100 - splitPct}% 0 0)`,
        }}
      >
        {beforeSrc ? (
          <Img
            src={resolve(beforeSrc)}
            style={{ width: "100%", height: "100%", objectFit: "cover" }}
          />
        ) : (
          <div
            style={{
              width: "100%",
              height: "100%",
              background: "linear-gradient(135deg, #334155, #0f172a)",
            }}
          />
        )}
      </div>

      <div
        style={{
          position: "absolute",
          top: 0,
          bottom: 0,
          left: `${splitPct}%`,
          width: 4,
          backgroundColor: "#ffffff",
          boxShadow: "0 0 18px rgba(255,255,255,0.9)",
        }}
      />

      <div
        style={{
          position: "absolute",
          top: 140,
          left: 44,
          backgroundColor: "rgba(0,0,0,0.7)",
          color: "#fff",
          padding: "8px 16px",
          borderRadius: 8,
          fontSize: 22,
          fontWeight: 800,
        }}
      >
        {beforeLabel}
      </div>
      <div
        style={{
          position: "absolute",
          top: 140,
          right: 44,
          backgroundColor: "rgba(245,158,11,0.9)",
          color: "#111",
          padding: "8px 16px",
          borderRadius: 8,
          fontSize: 22,
          fontWeight: 900,
        }}
      >
        {afterLabel}
      </div>
    </div>
  );
};
