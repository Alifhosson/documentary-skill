import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { FONT_BN_TITLE, FONT_THUMB } from "./theme";
import { Storyboard } from "./types";


export type ThumbSpec = {
  bg?: string; // real photo behind everything (colourful, darkened, red-tinted)
  hero?: string; // the main face/object, ideally a cut-out PNG (scripts/cutout.py)
  heroSide?: "left" | "right" | "center";
  side?: string[]; // 1-3 small pinned polaroid photos (evidence board look)
  top?: string; // small line over the big word, e.g. "THE"
  big: string; // 1-3 BIG English words: DOWNFALL / EXPOSED? / $83B LOST
  tag?: string; // red box word, e.g. "BIOGRAPHY" or "WORLD WAR II"
  bn?: string; // optional short Bangla line in brackets
  accent?: string;
};

// 1280x720 YouTube thumbnail in the style of assets/reference-thumbnails: dark + red, one big face, 1-3 huge words.
export const Thumbnail: React.FC<{ storyboard: Storyboard }> = ({ storyboard }) => {
  const t: ThumbSpec = (storyboard.meta as any).thumbnail ?? { big: storyboard.meta.titleEn };
  const accent = t.accent ?? storyboard.meta.accent ?? "#E0262B";
  const side = t.heroSide ?? "right";
  const heroLeft = side === "left" ? -40 : side === "center" ? 340 : 640;
  const textLeft = side === "left" ? 600 : 50;
  return (
    <AbsoluteFill style={{ background: "#0a0a0a", overflow: "hidden" }}>
      {t.bg ? (
        <Img src={staticFile(t.bg)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.2) saturate(1.3) brightness(0.55)" }} />
      ) : null}
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${side === "left" ? 25 : 72}% 45%, ${accent}cc 0%, ${accent}55 30%, rgba(0,0,0,.85) 75%)`, mixBlendMode: "hard-light" }} />
      {/* grid lines like a chart / evidence board */}
      <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(255,255,255,.06) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.06) 1px, transparent 1px)", backgroundSize: "64px 64px" }} />
      {(t.side ?? []).slice(0, 3).map((s, i) => (
        <div key={i} style={{ position: "absolute", left: side === "left" ? 20 : 1050, top: [30, 500, 265][i], width: 210, height: 165, background: "#f4f0e6", padding: 9, transform: `rotate(${i % 2 ? 6 : -7}deg)`, boxShadow: "0 12px 30px rgba(0,0,0,.6)", zIndex: 2 }}>
          <Img src={staticFile(s)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.15) saturate(1.2)" }} />
          <div style={{ position: "absolute", top: -12, left: "45%", width: 22, height: 22, borderRadius: "50%", background: accent, boxShadow: "0 3px 6px #000" }} />
        </div>
      ))}
      {t.hero ? (
        <Img
          src={staticFile(t.hero)}
          style={{
            position: "absolute",
            left: heroLeft,
            bottom: 0,
            height: 700,
            width: 680,
            objectFit: "contain",
            objectPosition: "bottom",
            filter: `drop-shadow(0 0 18px ${accent}) drop-shadow(0 0 40px ${accent}aa) contrast(1.15) saturate(1.15)`,
          }}
        />
      ) : null}
      <div style={{ position: "absolute", left: textLeft, top: 150, width: 640, zIndex: 3 }}>
        {t.top ? <div style={{ fontFamily: FONT_THUMB, fontSize: 70, color: "#fff", lineHeight: 1, textShadow: "0 6px 0 #000" }}>{t.top}</div> : null}
        <div style={{ fontFamily: FONT_THUMB, fontSize: t.big.length > 9 ? 120 : 160, lineHeight: 0.95, color: "#fff", WebkitTextStroke: "3px #000", textShadow: `0 8px 0 #000, 0 0 30px ${accent}` }}>
          {t.big}
        </div>
        {t.tag ? (
          <div style={{ display: "inline-block", marginTop: 18, background: accent, color: "#fff", fontFamily: FONT_THUMB, fontSize: 58, padding: "4px 22px", transform: "rotate(-2deg)", boxShadow: "0 8px 0 #000" }}>
            {t.tag}
          </div>
        ) : null}
        {t.bn ? <div style={{ marginTop: 16, fontFamily: FONT_BN_TITLE, fontWeight: 800, fontSize: 46, color: "#FFD23F", textShadow: "0 4px 0 #000" }}>({t.bn})</div> : null}
      </div>
      <AbsoluteFill style={{ boxShadow: "inset 0 0 160px rgba(0,0,0,.9)" }} />
    </AbsoluteFill>
  );
};
