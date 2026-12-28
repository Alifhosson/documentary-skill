import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";

/** How a scene or a picture comes in. Each one changes, so the video never just cuts. */
export const ENTER_KINDS = ["slideLeft", "pop", "slideUp", "wipe", "slideRight", "zoomOut"] as const;
export type EnterKind = (typeof ENTER_KINDS)[number];

/** for pictures inside a scene: always a clear move, never a soft fade */
export const pickMove = (i: number): EnterKind => (["slideLeft", "wipe", "pop", "slideUp", "slideRight"] as const)[Math.abs(i) % 5];

export const pickEnter = (i: number): EnterKind => ENTER_KINDS[((i % ENTER_KINDS.length) + ENTER_KINDS.length) % ENTER_KINDS.length];

/** wraps children; animates during the first `len` frames after `at` (frames of the current Sequence) */
export const Enter: React.FC<{ kind: EnterKind; at?: number; len?: number; children: React.ReactNode }> = ({ kind, at = 0, len = 12, children }) => {
  const f = useCurrentFrame() - at;
  const p = interpolate(f, [0, len], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) });
  if (p >= 1) return <AbsoluteFill>{children}</AbsoluteFill>;
  let style: React.CSSProperties = {};
  switch (kind) {
    case "slideLeft":
      style = { transform: `translateX(${(1 - p) * 100}%)` };
      break;
    case "slideRight":
      style = { transform: `translateX(${-(1 - p) * 100}%)` };
      break;
    case "slideUp":
      style = { transform: `translateY(${(1 - p) * 100}%)` };
      break;
    case "pop": {
      const s = interpolate(f, [0, len * 0.7, len], [0.6, 1.05, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      style = { transform: `scale(${s})`, opacity: Math.min(1, p * 2) };
      break;
    }
    case "zoomOut":
      style = { transform: `scale(${1.5 - 0.5 * p})`, opacity: Math.min(1, p * 1.6) };
      break;
    case "wipe":
      style = { clipPath: `inset(0 ${(1 - p) * 100}% 0 0)` };
      break;
  }
  return <AbsoluteFill style={style}>{children}</AbsoluteFill>;
};
