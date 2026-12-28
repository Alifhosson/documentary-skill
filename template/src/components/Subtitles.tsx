import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { FONT_BN } from "../theme";
import { useLook } from "../context";

// Bangla subtitles: the scene narration is cut into short pieces (by । ? ! , and length),
// each shown for a time proportional to its length. Good enough for a single narrator.
export const splitBangla = (text: string, maxChars = 42): string[] => {
  const parts = text
    .replace(/\s+/g, " ")
    .split(/(?<=[।?!])\s+/)
    .flatMap((s) => {
      if (s.length <= maxChars) return [s];
      const out: string[] = [];
      let cur = "";
      for (const w of s.split(" ")) {
        if ((cur + " " + w).trim().length > maxChars && cur) {
          out.push(cur.trim());
          cur = w;
        } else cur = (cur + " " + w).trim();
      }
      if (cur) {
        // never leave one short word alone on screen: join it to the piece before
        if (out.length && cur.length < 10) out[out.length - 1] += " " + cur;
        else out.push(cur);
      }
      return out;
    })
    .filter(Boolean);
  return parts;
};

export const Subtitles: React.FC<{
  text?: string;
  durationInFrames: number;
  captions?: { text: string; start: number; end: number }[];
  offset?: number;
}> = ({ text, durationInFrames, captions, offset = 0 }) => {
  const frame = useCurrentFrame();
  const { height, fps } = useVideoConfig();
  const look = useLook();
  if (!text && !captions?.length) return null;
  let current = "";
  if (captions?.length) {
    // exact timing from the user's SRT; long lines are split in two halves of the cue time
    const t = (frame - offset) / fps;
    const c = captions.find((x) => t >= x.start && t < x.end + 0.15);
    if (c) {
      const parts = splitBangla(c.text, look.vertical ? 26 : 46);
      const k = Math.min(parts.length - 1, Math.floor(((t - c.start) / Math.max(0.1, c.end - c.start)) * parts.length));
      current = parts[Math.max(0, k)];
    }
    return current ? <SubtitleBox text={current} vertical={look.vertical} height={height} accent={look.accent} /> : null;
  }
  const chunks = splitBangla(text ?? "", look.vertical ? 26 : 46);
  const total = chunks.reduce((a, c) => a + c.length, 0);
  const usable = durationInFrames - 6;
  let acc = 0;
  for (const c of chunks) {
    const start = (acc / total) * usable;
    acc += c.length;
    const end = (acc / total) * usable;
    if (frame >= start && frame < end) current = c;
  }
  if (!current) return null;
  return <SubtitleBox text={current} vertical={look.vertical} height={height} accent={look.accent} />;
};

const SubtitleBox: React.FC<{ text: string; vertical: boolean; height: number; accent: string }> = ({ text, vertical, height, accent }) => {
  const look = { vertical, accent };
  const current = text;
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: look.vertical ? height * 0.2 : 64 }}>
      <div
        style={{
          fontFamily: FONT_BN,
          fontWeight: 700,
          fontSize: look.vertical ? 54 : 44,
          color: "#fff",
          background: "rgba(0,0,0,0.55)",
          padding: "8px 22px",
          borderRadius: 8,
          maxWidth: "86%",
          textAlign: "center",
          lineHeight: 1.35,
          borderBottom: `4px solid ${look.accent}`,
        }}
      >
        {current}
      </div>
    </AbsoluteFill>
  );
};
