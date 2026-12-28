import React from "react";
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_BN, FONT_TITLE, FONT_TYPE, FONT_UI, TITLE_SCALE } from "../theme";
import { useLook } from "../context";
import { MediaItem } from "../types";
import { KenBurnsMedia } from "./Media";

export const useIn = (delay = 0, damping = 14) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return spring({ frame: frame - delay, fps, config: { damping, mass: 0.7 } });
};

// Typewriter text: letters appear one by one.
export const Typewriter: React.FC<{ text: string; delay?: number; speed?: number; style?: React.CSSProperties }> = ({
  text,
  delay = 0,
  speed = 1.4,
  style,
}) => {
  const frame = useCurrentFrame();
  const n = Math.max(0, Math.floor((frame - delay) * speed));
  return <span style={style}>{text.slice(0, n)}</span>;
};

// Red label box (reference 01/04): slides in from the left, text typed in.
export const Tag: React.FC<{ text: string; delay?: number; size?: number; color?: string }> = ({
  text,
  delay = 0,
  size = 34,
  color,
}) => {
  const look = useLook();
  const p = useIn(delay);
  return (
    <div style={{ overflow: "hidden", display: "inline-block", marginBottom: 8 }}>
      <div
        style={{
          transform: `translateX(${(1 - p) * -105}%)`,
          background: color ?? look.accent,
          color: "#fff",
          fontFamily: FONT_TYPE,
          fontSize: size,
          padding: "6px 16px",
          letterSpacing: 1,
          textTransform: "uppercase",
          boxShadow: "0 6px 18px rgba(0,0,0,0.35)",
        }}
      >
        <Typewriter text={text} delay={delay + 4} speed={1.8} />
      </div>
    </div>
  );
};

// English title + (Bangla) line under it. Every on-screen title follows this rule.
export const BilingualTitle: React.FC<{
  en: string;
  bn?: string;
  size?: number;
  delay?: number;
  align?: "left" | "center";
  light?: boolean;
}> = ({ en, bn, size: rawSize = 120, delay = 0, align = "center", light = true }) => {
  const size = rawSize * TITLE_SCALE;
  const look = useLook();
  const p = useIn(delay, 16);
  const p2 = useIn(delay + 8, 16);
  return (
    <div style={{ textAlign: align, color: light ? "#fff" : "#111" }}>
      <div
        style={{
          fontFamily: FONT_TITLE,
          fontSize: size,
          lineHeight: 0.95,
          letterSpacing: interpolate(p, [0, 1], [18, 3]),
          opacity: p,
          transform: `translateY(${(1 - p) * 30}px)`,
          textShadow: light ? "0 6px 30px rgba(0,0,0,0.6)" : "none",
        }}
      >
        {en}
      </div>
      {bn ? (
        <div
          style={{
            fontFamily: FONT_BN,
            fontWeight: 700,
            fontSize: rawSize * 0.32, // Bangla line keeps its size even when a wide English font is scaled down
            marginTop: 10,
            color: look.accent2,
            opacity: p2,
            transform: `translateY(${(1 - p2) * 20}px)`,
            textShadow: light ? "0 3px 14px rgba(0,0,0,0.7)" : "none",
          }}
        >
          ({bn})
        </div>
      ) : null}
    </div>
  );
};

// White-bordered photo print (reference 01/04/07). Drops in with a small rotation.
export const PhotoFrame: React.FC<{
  item: MediaItem;
  w: number;
  h: number;
  x: number;
  y: number;
  rotate?: number;
  delay?: number;
  durationInFrames: number;
  torn?: boolean;
}> = ({ item, w, h, x, y, rotate = 0, delay = 0, durationInFrames, torn }) => {
  const p = useIn(delay, 13);
  const frame = useCurrentFrame();
  const drift = interpolate(frame, [0, durationInFrames], [0, 14]);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y + drift * (rotate > 0 ? 1 : -1),
        width: w,
        height: h,
        padding: 14,
        background: "#f7f3ea",
        boxShadow: "0 24px 50px rgba(0,0,0,0.5)",
        transform: `translateY(${(1 - p) * 140}px) rotate(${rotate + (1 - p) * 8}deg) scale(${0.85 + 0.15 * p})`,
        opacity: p,
        clipPath: torn
          ? "polygon(0 2%,6% 0,15% 2%,30% 0,45% 1%,60% 0,75% 2%,90% 0,100% 1%,99% 30%,100% 60%,98% 100%,80% 98%,60% 100%,40% 98%,20% 100%,0 98%,1% 60%,0 30%)"
          : undefined,
      }}
    >
      <div style={{ position: "relative", width: "100%", height: "100%", overflow: "hidden" }}>
        <KenBurnsMedia item={item} durationInFrames={durationInFrames} zoomFrom={1.02} zoomTo={1.12} pan={20} />
      </div>
      {item.caption ? (
        <div style={{ position: "absolute", bottom: -34, left: 6, fontFamily: FONT_TYPE, fontSize: 18, color: "#eee", textShadow: "0 2px 6px #000" }}>
          {item.caption}
        </div>
      ) : null}
    </div>
  );
};

// Hand-drawn red marker circle around something (reference 08).
export const MarkerCircle: React.FC<{ x: number; y: number; w: number; h: number; delay?: number }> = ({ x, y, w, h, delay = 0 }) => {
  const look = useLook();
  const frame = useCurrentFrame();
  const len = 2 * Math.PI * Math.sqrt((w * w + h * h) / 8);
  const draw = interpolate(frame - delay, [0, 18], [len, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <svg style={{ position: "absolute", left: x - 20, top: y - 20, overflow: "visible" }} width={w + 40} height={h + 40}>
      <ellipse
        cx={(w + 40) / 2}
        cy={(h + 40) / 2}
        rx={w / 2}
        ry={h / 2}
        fill="none"
        stroke={look.accent}
        strokeWidth={6}
        strokeLinecap="round"
        strokeDasharray={len}
        strokeDashoffset={draw}
        transform={`rotate(-4 ${(w + 40) / 2} ${(h + 40) / 2})`}
      />
    </svg>
  );
};

// Small source credit, bottom-right. Use it whenever a picture or clip comes from someone else.
export const SourceCredit: React.FC<{ text?: string }> = ({ text }) =>
  text ? (
    <div style={{ position: "absolute", right: 40, bottom: 30, fontFamily: FONT_UI, fontSize: 18, color: "rgba(255,255,255,0.75)", textShadow: "0 1px 4px #000" }}>
      {text}
    </div>
  ) : null;
