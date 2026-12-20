import React from "react";

export interface McHotbarProgressProps {
  stages?: string[];
  activeIndex?: number;
}

export const McHotbarProgress: React.FC<McHotbarProgressProps> = ({
  stages = ["1.建模", "2.打印", "3.打磨", "4.上色", "5.成品"],
  activeIndex = 0,
}) => {
  return (
    <div
      style={{
        position: "absolute",
        bottom: 34,
        left: "50%",
        transform: "translateX(-50%)",
        display: "flex",
        gap: 6,
        padding: 6,
        backgroundColor: "rgba(24, 24, 24, 0.85)",
        border: "4px solid #555555",
        fontFamily: "'Courier New', 'Microsoft YaHei', monospace",
      }}
    >
      {stages.map((label, idx) => {
        const isActive = idx === activeIndex;
        return (
          <div
            key={label}
            style={{
              minWidth: 96,
              padding: "10px 12px",
              backgroundColor: isActive ? "#4c4c4c" : "#2b2b2b",
              border: isActive ? "4px solid #ffffff" : "3px solid #6b6b6b",
              color: isActive ? "#ffff55" : "#d4d4d4",
              fontSize: 17,
              fontWeight: isActive ? 900 : 600,
              textAlign: "center",
              textShadow: "2px 2px 0 #111111",
            }}
          >
            {label}
          </div>
        );
      })}
    </div>
  );
};
