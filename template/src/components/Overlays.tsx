import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame } from "remotion";

// Film grain: an SVG noise whose seed changes every 2 frames.
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.16 }) => {
  const frame = useCurrentFrame();
  const seed = Math.floor(frame / 2);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "overlay", opacity }}>
      <svg width="100%" height="100%">
        <filter id={`g${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={seed} stitchTiles="stitch" />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#g${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({ strength = 0.6 }) => (
  <AbsoluteFill
    style={{
      pointerEvents: "none",
      background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 45%, rgba(0,0,0,${strength}) 100%)`,
    }}
  />
);

// Warm light leak that drifts across the frame (colourful look).
export const LightLeak: React.FC<{ color?: string; opacity?: number }> = ({ color = "255,120,40", opacity = 0.28 }) => {
  const frame = useCurrentFrame();
  const x = 20 + 60 * (0.5 + 0.5 * Math.sin(frame / 70));
  const y = 30 + 30 * Math.cos(frame / 90);
  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        mixBlendMode: "screen",
        opacity,
        background: `radial-gradient(circle at ${x}% ${y}%, rgba(${color},0.9) 0%, rgba(${color},0) 45%)`,
      }}
    />
  );
};

// Thin dust lines / scratches, like old film.
export const Scratches: React.FC = () => {
  const frame = useCurrentFrame();
  const lines = [0, 1, 2].map((i) => {
    const show = random(`s${i}-${Math.floor(frame / 3)}`) > 0.7;
    const left = random(`x${i}-${Math.floor(frame / 3)}`) * 100;
    return show ? (
      <div key={i} style={{ position: "absolute", top: 0, bottom: 0, left: `${left}%`, width: 1, background: "rgba(255,255,255,0.25)" }} />
    ) : null;
  });
  return <AbsoluteFill style={{ pointerEvents: "none" }}>{lines}</AbsoluteFill>;
};

// Paper / grunge background built only from gradients (no texture file needed).
export const PaperBg: React.FC<{ dark?: boolean }> = ({ dark }) => (
  <AbsoluteFill
    style={{
      background: dark
        ? "radial-gradient(circle at 30% 30%, #2b2b2e 0%, #121214 70%)"
        : "radial-gradient(circle at 40% 35%, #f4ecda 0%, #ddd0b4 60%, #b9a985 100%)",
    }}
  >
    <Grain opacity={dark ? 0.25 : 0.35} />
  </AbsoluteFill>
);

// Scene in/out: quick fade + tiny zoom, and a 2-frame white flash at the cut.
export const SceneFade: React.FC<{ durationInFrames: number; children: React.ReactNode; flash?: boolean; fadeIn?: boolean; fadeOut?: boolean }> = ({
  durationInFrames,
  children,
  flash = true,
  fadeIn: fi = true,
  fadeOut: fo = true,
}) => {
  const frame = useCurrentFrame();
  const fadeIn = fi ? interpolate(frame, [0, 10], [0, 1], { extrapolateRight: "clamp" }) : 1;
  const fadeOut = fo ? interpolate(frame, [durationInFrames - 8, durationInFrames], [1, 0], { extrapolateLeft: "clamp" }) : 1;
  const scale = fi ? interpolate(frame, [0, 12], [1.04, 1], { extrapolateRight: "clamp" }) : 1;
  const flashO = flash ? interpolate(frame, [0, 3], [0.55, 0], { extrapolateRight: "clamp" }) : 0;
  return (
    <AbsoluteFill style={{ opacity: Math.min(fadeIn, fadeOut), transform: `scale(${scale})` }}>
      {children}
      <AbsoluteFill style={{ background: "#fff", opacity: flashO, pointerEvents: "none" }} />
    </AbsoluteFill>
  );
};
