import React from "react";
import { spring, useCurrentFrame, useVideoConfig } from "remotion";

export interface ParamHudProps {
  badge?: string;
  headline?: string;
  metrics?: string[];
}

export const ParamHud: React.FC<ParamHudProps> = ({
  badge = "STAGE 02",
  headline = "3D 打印 · 光固化",
  metrics = ["层高 0.03mm", "耗时 14h20m"],
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 16, stiffness: 150 } });

  return (
    <div
      style={{
        position: "absolute",
        top: 44,
        left: 44,
        transform: `translateY(${(1 - enter) * -24}px)`,
        opacity: enter,
        backgroundColor: "rgba(17, 24, 39, 0.78)",
        borderLeft: "5px solid #38bdf8",
        borderRadius: "0 12px 12px 0",
        padding: "14px 22px",
        fontFamily: "'Microsoft YaHei', sans-serif",
        color: "#f8fafc",
        boxShadow: "0 10px 28px rgba(0,0,0,0.45)",
      }}
    >
      <div style={{ fontSize: 15, letterSpacing: 2, color: "#38bdf8", fontWeight: 800 }}>
        {badge}
      </div>
      <div style={{ fontSize: 28, fontWeight: 900, marginTop: 4 }}>{headline}</div>
      {metrics.length > 0 ? (
        <div style={{ display: "flex", gap: 12, marginTop: 8, fontSize: 17, color: "#cbd5e1" }}>
          {metrics.map((m) => (
            <span
              key={m}
              style={{
                backgroundColor: "rgba(255,255,255,0.1)",
                padding: "3px 10px",
                borderRadius: 6,
              }}
            >
              {m}
            </span>
          ))}
        </div>
      ) : null}
    </div>
  );
};
