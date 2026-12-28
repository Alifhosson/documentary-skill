import React from "react";
import { Enter, pickEnter } from "./components/Enter";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useVideoConfig } from "remotion";
import { Storyboard } from "./types";
import { LookContext } from "./context";
import { DEFAULT_ACCENT, DEFAULT_ACCENT2, GRADES } from "./theme";
import { SCENES } from "./scenes/Scenes";
import { Grain, LightLeak, SceneFade, Scratches, Vignette } from "./components/Overlays";
import { Subtitles } from "./components/Subtitles";

export const VOICE_DELAY = 6; // frames of air before the narrator speaks in each scene

export const sceneFrames = (sb: Storyboard, fps: number) =>
  sb.scenes.map((s) => Math.max(Math.round(fps * 1.5), Math.round((s.duration ?? 4) * fps)));

export const totalFrames = (sb: Storyboard, fps: number) => sceneFrames(sb, fps).reduce((a, b) => a + b, 0);

const OVERLAP = 12; // frames a new scene slides in over the old one

export const Documentary: React.FC<{ storyboard: Storyboard; vertical?: boolean; draft?: boolean }> = ({ storyboard, vertical = false, draft = false }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const sb = storyboard;
  const frames = sceneFrames(sb, fps);
  const starts = frames.map((_, i) => frames.slice(0, i).reduce((a, b) => a + b, 0));
  const look = {
    accent: sb.meta.accent ?? DEFAULT_ACCENT,
    accent2: sb.meta.accent2 ?? DEFAULT_ACCENT2,
    grade: GRADES[sb.meta.grade ?? "vivid"],
    vertical,
  };

  // music: louder where nobody speaks, ducked under the voice, faded at both ends
  const m = sb.music;
  const base = m?.volume ?? 0.16;
  const duck = m?.duck ?? 0.09;
  const musicVolume = (f: number) => {
    const i = starts.findIndex((s, k) => f >= s && f < s + frames[k]);
    const speaking = i >= 0 && !!sb.scenes[i].voice;
    const local = i >= 0 ? f - starts[i] : 0;
    let v = speaking ? duck : base;
    if (i > 0 && local < 10) {
      const prev = sb.scenes[i - 1].voice ? duck : base;
      v = interpolate(local, [0, 10], [prev, v]);
    }
    const fi = interpolate(f, [0, (m?.fadeIn ?? 2.5) * fps], [0, 1], { extrapolateRight: "clamp" });
    const fo = interpolate(f, [durationInFrames - (m?.fadeOut ?? 5) * fps, durationInFrames], [1, 0], { extrapolateLeft: "clamp" });
    return v * fi * fo;
  };

  return (
    <LookContext.Provider value={look}>
      <AbsoluteFill style={{ background: "#000" }}>
        {sb.scenes.map((s, i) => {
          const C = SCENES[s.type] ?? SCENES.fullscreen;
          return (
            <React.Fragment key={s.id}>
            {/* picture: starts a little early and comes IN over the scene before (slide / pop / wipe ...) */}
            <Sequence from={starts[i] - (i > 0 ? OVERLAP : 0)} durationInFrames={frames[i] + (i > 0 ? OVERLAP : 0)} name={`${s.id} · ${s.type}`}>
              <Enter kind={i > 0 ? pickEnter(i - 1) : "pop"} len={i > 0 ? OVERLAP : 14}>
                <SceneFade durationInFrames={frames[i] + (i > 0 ? OVERLAP : 0)} flash={false} fadeIn={i === 0} fadeOut={i === sb.scenes.length - 1}>
                  <C scene={s} d={frames[i] + (i > 0 ? OVERLAP : 0)} />
                </SceneFade>
              </Enter>
            </Sequence>
            <Sequence from={starts[i]} durationInFrames={frames[i]} name={`${s.id} sound`}>
              {s.voice ? (
                <Sequence from={s.voiceOffset ?? VOICE_DELAY}>
                  <Audio src={staticFile(s.voice)} />
                </Sequence>
              ) : null}
              {s.sfx ? <Audio src={staticFile(s.sfx)} volume={0.5} /> : null}
              {sb.meta.subtitles !== false ? <Subtitles text={s.narration} captions={s.captions} offset={s.voiceOffset ?? VOICE_DELAY} durationInFrames={frames[i] - (s.voiceOffset ?? VOICE_DELAY)} /> : null}
              {draft ? (
                // review copy only: scene number badge so the user can say "s04 change this"
                <div style={{ position: "absolute", left: 18, top: 18, zIndex: 50, background: "rgba(0,0,0,0.55)", color: "#FFD23F", fontFamily: "monospace", fontSize: 26, fontWeight: 700, padding: "2px 10px", borderRadius: 6 }}>
                  {s.id}
                </div>
              ) : null}
            </Sequence>
            </React.Fragment>
          );
        })}
        {m?.src ? <Audio src={staticFile(m.src)} loop volume={musicVolume} /> : null}
        {/* the VIDEO looks modern and clean; only the archive pictures inside it are old.
            meta.filmLook: true brings back the old-film scratches + grain (only if the user asks for it) */}
        {sb.meta.filmLook ? (
          <>
            <LightLeak opacity={0.12} color="255,170,80" />
            <Scratches />
            <Grain opacity={0.12} />
            <Vignette strength={0.45} />
          </>
        ) : (
          <Vignette strength={0.22} />
        )}
      </AbsoluteFill>
    </LookContext.Provider>
  );
};
