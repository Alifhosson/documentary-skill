import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { Scene } from "../types";
import { useLook } from "../context";
import { FONT_BN, FONT_BN_TITLE, FONT_PAPER, FONT_TITLE, FONT_TYPE, FONT_UI, TITLE_SCALE } from "../theme";
import { BlurBackdrop, KenBurnsMedia } from "../components/Media";
import { Enter, pickMove } from "../components/Enter";
import { LightLeak, PaperBg, Vignette } from "../components/Overlays";
import { BilingualTitle, MarkerCircle, PhotoFrame, SourceCredit, Tag, Typewriter, useIn } from "../components/Ui";

type P = { scene: Scene; d: number };

/* ---------- 1. TITLE: dark smoke, light streak, letters spread (reference 02) ---------- */
export const TitleScene: React.FC<P> = ({ scene, d }) => {
  const frame = useCurrentFrame();
  const { width } = useVideoConfig();
  const look = useLook();
  const streak = interpolate(frame, [0, 26], [-0.6, 1.4], { extrapolateRight: "clamp" });
  const bg = scene.media?.[0];
  return (
    <AbsoluteFill style={{ background: "#07070a" }}>
      {bg ? <BlurBackdrop item={bg} durationInFrames={d} darken={0.45} /> : null}
      {[0, 1, 2].map((i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: `${20 + i * 25 + 6 * Math.sin(frame / 40 + i)}%`,
            top: `${30 + 10 * Math.cos(frame / 50 + i)}%`,
            width: 700,
            height: 500,
            borderRadius: "50%",
            background: `radial-gradient(circle, ${i === 1 ? look.accent2 : look.accent}55 0%, transparent 65%)`,
            filter: "blur(40px)",
            transform: "translate(-50%,-50%)",
          }}
        />
      ))}
      <div
        style={{
          position: "absolute",
          top: "50%",
          left: `${streak * 100}%`,
          width: width * 0.7,
          height: 4,
          transform: "translate(-50%, -50%)",
          background: `linear-gradient(90deg, transparent, ${look.accent2}, #fff, ${look.accent2}, transparent)`,
          boxShadow: `0 0 40px 10px ${look.accent2}88`,
        }}
      />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: 80 }}>
        <BilingualTitle en={scene.title ?? ""} bn={scene.titleBn} size={150} delay={8} />
        {scene.subtitle ? (
          <div style={{ marginTop: 28, fontFamily: FONT_TYPE, color: "#ddd", fontSize: 30, letterSpacing: 6 }}>
            <Typewriter text={scene.subtitle} delay={30} />
          </div>
        ) : null}
      </AbsoluteFill>
      <LightLeak opacity={0.18} />
    </AbsoluteFill>
  );
};

/* ---------- 2. COLLAGE: framed photos on grunge paper + red tag + date (reference 01) ---------- */
export const CollageScene: React.FC<P> = ({ scene, d }) => {
  const { width, height } = useVideoConfig();
  const look = useLook();
  const media = scene.media ?? [];
  const v = look.vertical;
  const slots = v
    ? [
        { x: 60, y: 160, w: width - 120, h: 620, r: -2 },
        { x: 100, y: 860, w: width - 200, h: 560, r: 3 },
        { x: 80, y: 1480, w: width * 0.5, h: 340, r: -4 },
      ]
    : [
        { x: 70, y: 90, w: 820, h: 560, r: -3 },
        { x: 960, y: 70, w: 640, h: 430, r: 4 },
        { x: 1080, y: 560, w: 700, h: 440, r: -2 },
        { x: 220, y: 700, w: 480, h: 330, r: 5 },
      ];
  return (
    <AbsoluteFill>
      <PaperBg />
      <BlurBackdrop item={media[0]} durationInFrames={d} darken={0.25} />
      {media.slice(0, slots.length).map((m, i) => (
        <PhotoFrame key={i} item={m} {...slots[i]} rotate={slots[i].r} delay={i * 9} durationInFrames={d} torn={i % 2 === 1} />
      ))}
      <div style={{ position: "absolute", left: v ? 60 : 640, top: v ? height * 0.38 : height * 0.56, maxWidth: v ? width - 120 : 900 }}>
        <div
          style={{
            display: "inline-block",
            background: `${look.accent}E6`,
            padding: "4px 24px",
            transform: "rotate(-1deg)",
            boxShadow: "0 10px 30px rgba(0,0,0,.4)",
          }}
        >
          <BilingualTitle en={scene.title ?? ""} size={v ? 96 : 110} delay={14} align="left" />
        </div>
        {scene.titleBn ? (
          <div style={{ fontFamily: FONT_BN, fontWeight: 700, fontSize: 40, color: "#fff", textShadow: "0 3px 10px #000", marginTop: 10 }}>
            ({scene.titleBn})
          </div>
        ) : null}
        {scene.date ? (
          <div style={{ fontFamily: FONT_TYPE, fontSize: 28, color: "#fff", letterSpacing: 4, marginTop: 6, textShadow: "0 2px 6px #000" }}>
            <Typewriter text={scene.date} delay={24} />
          </div>
        ) : null}
      </div>
      <SourceCredit text={media[0]?.caption} />
    </AbsoluteFill>
  );
};

/* ---------- 3. TIMELINE: huge year, red tags, white frame (reference 04) ---------- */
export const TimelineScene: React.FC<P> = ({ scene, d }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const look = useLook();
  const v = look.vertical;
  const media = scene.media ?? [];
  const yearNum = parseInt(scene.year ?? "", 10);
  const shownYear = Number.isFinite(yearNum)
    ? Math.round(interpolate(frame, [0, 22], [yearNum - 25, yearNum], { extrapolateRight: "clamp" }))
    : scene.year;
  const fw = v ? width - 140 : 1100;
  const fh = v ? 760 : 640;
  return (
    <AbsoluteFill>
      <BlurBackdrop item={media[1] ?? media[0]} durationInFrames={d} darken={0.35} />
      {media[0] ? <PhotoFrame item={media[0]} x={v ? 70 : 560} y={v ? 520 : 200} w={fw} h={fh} rotate={0} durationInFrames={d} /> : null}
      {media[1] && !v ? <PhotoFrame item={media[1]} x={1380} y={560} w={460} h={340} rotate={3} delay={10} durationInFrames={d} /> : null}
      <div style={{ position: "absolute", left: v ? 70 : 90, top: v ? 180 : 330 }}>
        <div style={{ fontFamily: FONT_UI, fontWeight: 700, fontSize: v ? 170 : 190, color: "#fff", lineHeight: 1, textShadow: "0 8px 30px rgba(0,0,0,.6)" }}>
          {shownYear}
        </div>
        {(scene.labels ?? []).map((l, i) => (
          <div key={i}>
            <Tag text={l} delay={14 + i * 8} size={v ? 40 : 38} />
          </div>
        ))}
        {scene.titleBn ? (
          <div style={{ fontFamily: FONT_BN, fontWeight: 700, fontSize: 38, color: look.accent2, textShadow: "0 3px 10px #000" }}>({scene.titleBn})</div>
        ) : null}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: v ? 300 : 40, height: 4, background: "rgba(255,255,255,.35)" }}>
        <div style={{ width: `${interpolate(frame, [0, d], [10, 90])}%`, height: 4, background: look.accent }} />
      </div>
      <SourceCredit text={media[0]?.caption} />
      <div style={{ display: "none" }}>{height}</div>
    </AbsoluteFill>
  );
};

/* ---------- 4. NEWSPAPER: page flies in, camera pushes to headline + photo (reference 05/09) ---------- */
export const NewspaperScene: React.FC<P> = ({ scene, d }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const look = useLook();
  const spin = interpolate(frame, [0, 22], [-200, 0], { extrapolateRight: "clamp" });
  const s = interpolate(frame, [0, 22, d], [0.25, 1, 1.18], { extrapolateRight: "clamp" });
  const media = scene.media ?? [];
  const pw = look.vertical ? width * 1.15 : width * 0.82;
  const ph = look.vertical ? height * 0.78 : height * 1.05;
  const lorem = "The events unfolded quickly as officials and witnesses described what had happened. Reports from the scene confirmed the scale of the change. ";
  return (
    <AbsoluteFill style={{ background: "#1a1410", justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          width: pw,
          height: ph,
          background: "linear-gradient(135deg,#efe5cc,#d9c9a3)",
          transform: `rotate(${spin}deg) scale(${s}) rotateX(8deg)`,
          boxShadow: "0 40px 80px rgba(0,0,0,.6)",
          padding: 40,
          color: "#1b1712",
          position: "relative",
          overflow: "hidden",
        }}
      >
        <div style={{ fontFamily: FONT_PAPER, fontWeight: 900, fontSize: 96, textAlign: "center", borderBottom: "4px double #222", lineHeight: 1 }}>
          {scene.paperName ?? "The Daily Chronicle"}
        </div>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: FONT_TYPE, fontSize: 20, borderBottom: "2px solid #222", padding: "6px 0" }}>
          <span>{scene.date ?? ""}</span>
          <span>ARCHIVE EDITION</span>
        </div>
        <div style={{ fontFamily: FONT_PAPER, fontWeight: 900, fontSize: 84, lineHeight: 1, margin: "20px 0", textTransform: "uppercase" }}>
          {scene.headline ?? scene.title}
        </div>
        <div style={{ display: "flex", gap: 30 }}>
          <div style={{ flex: 1.4, height: ph * 0.48, position: "relative", overflow: "hidden", border: "2px solid #222" }}>
            {media[0] ? <KenBurnsMedia item={media[0]} durationInFrames={d} /> : null}
          </div>
          <div style={{ flex: 1, fontFamily: FONT_PAPER, fontSize: 19, lineHeight: 1.45, columnCount: 2, textAlign: "justify", opacity: 0.85 }}>
            {lorem.repeat(8)}
          </div>
        </div>
        <AbsoluteFill style={{ background: "radial-gradient(circle at 70% 20%, transparent 40%, rgba(80,50,10,.35) 100%)", mixBlendMode: "multiply" }} />
      </div>
      {scene.titleBn ? (
        <div style={{ position: "absolute", top: 60, left: 60 }}>
          <Tag text={scene.title ?? "BREAKING"} delay={24} size={36} />
          <div style={{ fontFamily: FONT_BN, fontWeight: 700, fontSize: 38, color: "#fff", textShadow: "0 3px 10px #000" }}>({scene.titleBn})</div>
        </div>
      ) : null}
      <LightLeak opacity={0.35} color="255,150,60" />
      <div style={{ display: "none" }}>{look.accent}</div>
    </AbsoluteFill>
  );
};

/* ---------- 5. DOSSIER: dark case file, photo, NAME, red circle (reference 08) ---------- */
export const DossierScene: React.FC<P> = ({ scene, d }) => {
  const { width, height } = useVideoConfig();
  const look = useLook();
  const v = look.vertical;
  const media = scene.media ?? [];
  const parts = (scene.name ?? "").split(" ");
  const first = parts.slice(0, -1).join(" ");
  const last = parts.slice(-1)[0] ?? "";
  const px = v ? 90 : 260;
  const py = v ? 260 : 220;
  const pw = v ? width - 180 : 560;
  const ph = v ? 800 : 640;
  return (
    <AbsoluteFill>
      <PaperBg dark />
      <div style={{ position: "absolute", left: 40, top: 40, fontFamily: FONT_TYPE, fontSize: 20, color: "#888" }}>CASE FILE · {scene.date ?? scene.year ?? ""}</div>
      {media[0] ? <PhotoFrame item={media[0]} x={px} y={py} w={pw} h={ph} rotate={-2} durationInFrames={d} /> : null}
      <div style={{ position: "absolute", left: v ? 90 : 920, top: v ? 1140 : 380, color: "#fff" }}>
        <div style={{ fontFamily: FONT_UI, fontSize: 40, color: "#bbb", letterSpacing: 3 }}>{first.toUpperCase()}</div>
        <div style={{ fontFamily: FONT_TITLE, fontSize: (v ? 140 : 160) * TITLE_SCALE, lineHeight: 0.9 }}>{last.toUpperCase()}</div>
        {scene.role ? <Tag text={scene.role} delay={16} size={34} /> : null}
        {scene.titleBn ? (
          <div style={{ fontFamily: FONT_BN, fontWeight: 700, fontSize: 40, color: look.accent2, marginTop: 8 }}>({scene.titleBn})</div>
        ) : null}
      </div>
      <MarkerCircle x={v ? 70 : 900} y={v ? 1140 : 400} w={v ? 760 : 640} h={v ? 200 : 220} delay={20} />
      <Vignette strength={0.7} />
      <div style={{ display: "none" }}>{height}</div>
    </AbsoluteFill>
  );
};

/* ---------- 6. FULLSCREEN: one real photo or clip, Ken Burns, lower caption ---------- */
export const FullscreenScene: React.FC<P> = ({ scene, d }) => {
  const look = useLook();
  const media = scene.media ?? [];
  const frame = useCurrentFrame();
  // several items: cut between them inside the scene
  const idx = Math.min(media.length - 1, Math.floor((frame / d) * media.length));
  const item = media[Math.max(0, idx)];
  const local = d / Math.max(1, media.length);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* the picture before stays under the new one while it slides / pops in */}
      {idx > 0 ? <KenBurnsMedia key={`p${idx}`} item={media[idx - 1]} durationInFrames={local} zoomFrom={1.16 - ((idx - 1) % 2) * 0.1} zoomTo={1.16 - ((idx - 1) % 2) * 0.1} /> : null}
      <Enter key={`e${idx}`} kind={idx === 0 ? "zoomOut" : pickMove(idx * 2 + scene.id.length)} at={Math.round(idx * local)} len={idx === 0 ? 1 : 12}>
        {item && item.fit === "contain" ? (
          <>
            <BlurBackdrop item={item} durationInFrames={local} darken={0.45} />
            <KenBurnsMedia key={idx} item={item} durationInFrames={local} fit="contain" zoomFrom={1} zoomTo={1.06} pan={0} />
          </>
        ) : item ? (
          <KenBurnsMedia key={idx} item={item} durationInFrames={local} zoomFrom={1.04 + (idx % 2) * 0.1} zoomTo={1.16 - (idx % 2) * 0.1} />
        ) : null}
      </Enter>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(0,0,0,.65) 0%, transparent 40%)" }} />
      {scene.title ? (
        <div style={{ position: "absolute", left: 70, top: look.vertical ? 200 : 70 }}>
          <Tag text={scene.title} size={40} />
          {scene.titleBn ? (
            <div style={{ fontFamily: FONT_BN, fontWeight: 700, fontSize: 38, color: "#fff", textShadow: "0 3px 10px #000" }}>({scene.titleBn})</div>
          ) : null}
        </div>
      ) : null}
      <SourceCredit text={item?.caption} />
    </AbsoluteFill>
  );
};

/* ---------- 7. DESK: old prints scattered on a wooden desk, camera pushes into the hero (reference 07) ---------- */
export const DeskScene: React.FC<P> = ({ scene, d }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const media = scene.media ?? [];
  const push = interpolate(frame, [d * 0.35, d], [1, 2.6], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const pos = media.map((_, i) => ({
    x: random(`dx${i}${scene.id}`) * (width - 640) + 20,
    y: random(`dy${i}${scene.id}`) * (height - 480) + 20,
    r: (random(`dr${i}${scene.id}`) - 0.5) * 24,
  }));
  const hero = { x: width / 2 - 380, y: height / 2 - 270, r: -2 };
  return (
    <AbsoluteFill style={{ background: "repeating-linear-gradient(90deg,#3b2615 0 120px,#4a301b 120px 240px)" }}>
      <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: "50% 50%" }}>
        {media.slice(1).map((m, i) => (
          <PhotoFrame key={i} item={m} x={pos[i].x} y={pos[i].y} w={560} h={400} rotate={pos[i].r} delay={i * 5} durationInFrames={d} />
        ))}
        {media[0] ? <PhotoFrame item={media[0]} x={hero.x} y={hero.y} w={760} h={540} rotate={hero.r} delay={media.length * 5} durationInFrames={d} /> : null}
      </AbsoluteFill>
      <Vignette strength={0.75} />
      {scene.title ? (
        <div style={{ position: "absolute", left: 70, bottom: 120 }}>
          <BilingualTitle en={scene.title} bn={scene.titleBn} size={90} align="left" delay={10} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

/* ---------- 8. STAT: number counts up over b-roll ---------- */
export const StatScene: React.FC<P> = ({ scene, d }) => {
  const frame = useCurrentFrame();
  const look = useLook();
  const val = scene.value ?? 0;
  const n = interpolate(frame, [6, Math.min(d - 10, 50)], [0, val], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const shown = Number.isInteger(val) ? Math.round(n).toLocaleString("en-US") : n.toFixed(1); // 22 stays 22, never "22.0"
  const p = useIn(0);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {scene.media?.[0] ? <KenBurnsMedia item={scene.media[0]} durationInFrames={d} /> : null}
      <AbsoluteFill style={{ background: "rgba(0,0,0,.55)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ fontFamily: FONT_UI, fontWeight: 700, fontSize: look.vertical ? 170 : 230, color: "#fff", transform: `scale(${0.7 + 0.3 * p})`, textShadow: `0 0 40px ${look.accent}` }}>
          {scene.prefix ?? ""}
          {shown}
          <span style={{ color: look.accent2 }}>{scene.suffix ?? ""}</span>
        </div>
        {scene.statLabel ? <Tag text={scene.statLabel} delay={12} size={42} /> : null}
        {scene.titleBn ? <div style={{ fontFamily: FONT_BN, fontWeight: 700, fontSize: 44, color: "#fff" }}>({scene.titleBn})</div> : null}
      </AbsoluteFill>
      <SourceCredit text={scene.media?.[0]?.caption} />
    </AbsoluteFill>
  );
};

/* ---------- 9. QUOTE: portrait + quote typed ---------- */
export const QuoteScene: React.FC<P> = ({ scene, d }) => {
  const look = useLook();
  const v = look.vertical;
  const { width } = useVideoConfig();
  const media = scene.media ?? [];
  return (
    <AbsoluteFill>
      <PaperBg dark />
      <BlurBackdrop item={media[0]} durationInFrames={d} darken={0.7} />
      {media[0] ? <PhotoFrame item={media[0]} x={v ? 140 : 120} y={v ? 200 : 180} w={v ? width - 280 : 620} h={v ? 760 : 720} rotate={-3} durationInFrames={d} /> : null}
      <div style={{ position: "absolute", left: v ? 80 : 840, right: 80, top: v ? 1050 : 260 }}>
        <div style={{ fontFamily: FONT_PAPER, fontSize: 160, color: look.accent, lineHeight: 0.6 }}>“</div>
        <div style={{ fontFamily: /[\u0980-\u09FF]/.test(scene.quote ?? "") ? FONT_BN_TITLE : FONT_PAPER, fontWeight: 700, fontSize: v ? 54 : 58, color: "#fff", lineHeight: 1.3 }}>
          <Typewriter text={scene.quote ?? ""} delay={10} speed={1.2} />
        </div>
        {scene.author ? <div style={{ marginTop: 26 }}><Tag text={`— ${scene.author}`} delay={30} size={32} /></div> : null}
      </div>
    </AbsoluteFill>
  );
};

/* ---------- 10. MAP: a real map image, pin drops, route draws ---------- */
export const MapScene: React.FC<P> = ({ scene, d }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const look = useLook();
  const media = scene.media ?? [];
  const [px, py] = scene.pin ?? [0.5, 0.5];
  const drop = useIn(10, 10);
  const route = scene.route ?? [];
  const pts = route.map(([x, y]) => `${x * width},${y * height}`).join(" ");
  const routeLen = 4000;
  const draw = interpolate(frame, [10, Math.min(d, 60)], [routeLen, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: "#0b1d2a" }}>
      {media[0] ? <KenBurnsMedia item={media[0]} durationInFrames={d} zoomFrom={1} zoomTo={1.25} pan={0} /> : null}
      {route.length > 1 ? (
        <svg style={{ position: "absolute", inset: 0 }} width={width} height={height}>
          <polyline points={pts} fill="none" stroke={look.accent2} strokeWidth={8} strokeDasharray={routeLen} strokeDashoffset={draw} strokeLinecap="round" />
        </svg>
      ) : null}
      <div style={{ position: "absolute", left: px * width, top: py * height, transform: `translate(-50%, -100%) translateY(${(1 - drop) * -200}px)` }}>
        <div style={{ width: 60, height: 60, borderRadius: "50% 50% 50% 0", background: look.accent, transform: "rotate(-45deg)", boxShadow: "0 8px 20px rgba(0,0,0,.5)" }} />
      </div>
      <div style={{ position: "absolute", left: px * width + 50, top: py * height - 120 }}>
        {scene.title ? <Tag text={scene.title} delay={20} size={40} /> : null}
        {scene.titleBn ? <div style={{ fontFamily: FONT_BN, fontWeight: 700, fontSize: 36, color: "#fff", textShadow: "0 3px 10px #000" }}>({scene.titleBn})</div> : null}
      </div>
      <SourceCredit text={media[0]?.caption} />
    </AbsoluteFill>
  );
};

/* ---------- 11. END ---------- */
export const EndScene: React.FC<P> = ({ scene, d }) => {
  const look = useLook();
  return (
    <AbsoluteFill style={{ background: "#07070a", justifyContent: "center", alignItems: "center" }}>
      {scene.media?.[0] ? <BlurBackdrop item={scene.media[0]} durationInFrames={d} darken={0.6} /> : null}
      <BilingualTitle en={scene.title ?? "THANK YOU FOR WATCHING"} bn={scene.titleBn ?? "দেখার জন্য ধন্যবাদ"} size={120} delay={4} />
      {scene.subtitle ? (
        <div style={{ marginTop: 30 }}>
          <Tag text={scene.subtitle} delay={20} size={36} color={look.accent} />
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

export const SCENES: Record<string, React.FC<P>> = {
  title: TitleScene,
  collage: CollageScene,
  timeline: TimelineScene,
  newspaper: NewspaperScene,
  dossier: DossierScene,
  fullscreen: FullscreenScene,
  desk: DeskScene,
  stat: StatScene,
  quote: QuoteScene,
  map: MapScene,
  end: EndScene,
};
