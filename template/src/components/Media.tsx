import React from "react";
import { Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { MediaItem } from "../types";
import { useGrade } from "../context";

const isVideo = (m: MediaItem) => m.kind === "video" || /\.(mp4|webm|mov|mkv)$/i.test(m.src);

// One real photo or clip that always moves (Ken Burns). A still picture on screen must never stand still.
export const KenBurnsMedia: React.FC<{
  item: MediaItem;
  durationInFrames: number;
  zoomFrom?: number;
  zoomTo?: number;
  pan?: number; // px of horizontal drift
  style?: React.CSSProperties;
  fit?: "cover" | "contain";
}> = ({ item, durationInFrames, zoomFrom = 1.05, zoomTo = 1.18, pan = 40, style, fit = "cover" }) => {
  const frame = useCurrentFrame();
  const grade = useGrade();
  const { fps } = useVideoConfig();
  const t = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], { extrapolateRight: "clamp" });
  const scale = zoomFrom + (zoomTo - zoomFrom) * t;
  const [fx, fy] = item.focus ?? [0.5, 0.5];
  const tx = (0.5 - fx) * 120 * t + pan * (t - 0.5);
  const ty = (0.5 - fy) * 120 * t;
  const common: React.CSSProperties = {
    width: "100%",
    height: "100%",
    objectFit: fit,
    transform: `translate(${tx}px, ${ty}px) scale(${scale})`,
    transformOrigin: `${fx * 100}% ${fy * 100}%`,
    filter: grade,
  };
  return (
    <div style={{ position: "absolute", inset: 0, overflow: "hidden", background: "#000", ...style }}>
      {isVideo(item) ? (
        <OffthreadVideo
          src={staticFile(item.src)}
          muted
          startFrom={Math.round((item.startFrom ?? 0) * fps)}
          style={common}
        />
      ) : (
        <Img src={staticFile(item.src)} style={common} />
      )}
    </div>
  );
};

// Blurred, darkened copy of the photo behind everything: no empty background ever.
export const BlurBackdrop: React.FC<{ item?: MediaItem; durationInFrames: number; darken?: number }> = ({
  item,
  durationInFrames,
  darken = 0.55,
}) => {
  if (!item) return null;
  return (
    <div style={{ position: "absolute", inset: -60, filter: "blur(22px)" }}>
      <KenBurnsMedia item={item} durationInFrames={durationInFrames} zoomFrom={1.2} zoomTo={1.3} pan={-30} />
      <div style={{ position: "absolute", inset: 0, background: `rgba(0,0,0,${darken})` }} />
    </div>
  );
};
