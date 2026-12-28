// The whole video is described by public/storyboard.json. Never hard-code a story in the .tsx files.

export type MediaItem = {
  src: string; // path inside public/, e.g. "media/s03-ship.jpg" or "media/s05-clip.mp4"
  kind?: "image" | "video"; // guessed from the extension when missing
  caption?: string; // small source/place caption, e.g. "Dhaka, 1971 — Wikimedia Commons"
  startFrom?: number; // seconds into a video clip
  focus?: [number, number]; // Ken Burns zoom target, 0..1 (x, y). Default centre.
  fit?: "cover" | "contain"; // "contain" = show the WHOLE picture on a blurred copy (wide photo in a 9:16 Short, group photos)
};

export type SceneType =
  | "title" // cinematic title: light streak, particles, big English title + (Bangla)
  | "collage" // 2–4 framed photos, red tag label, date line (reference 01)
  | "timeline" // big year number + red tags + framed photo (reference 04)
  | "newspaper" // generated newspaper page with headline and photo (reference 05/09)
  | "dossier" // dark case file: photo, NAME, red marker circle (reference 08)
  | "fullscreen" // one real photo/clip with Ken Burns, lower caption
  | "desk" // photos lying on a desk; camera pushes into the hero photo (reference 07)
  | "stat" // big animated number over b-roll (money, deaths, years…)
  | "quote" // a quote of a real person, with portrait
  | "map" // a map image with an animated pin, label and route line
  | "end"; // outro: subscribe line, next video

export type Scene = {
  id: string;
  type: SceneType;
  duration?: number; // seconds. Filled by scripts/voice_bn.py from the voice length.
  voice?: string; // "vo/s01.mp3"
  narration?: string; // the Bangla words of this scene (also used for subtitles)
  media?: MediaItem[];
  title?: string; // ENGLISH title text
  titleBn?: string; // Bangla line shown in brackets under it
  subtitle?: string;
  year?: string;
  date?: string;
  labels?: string[]; // red tag lines (ENGLISH, short, caps look best)
  headline?: string; // newspaper headline
  paperName?: string; // newspaper masthead (invent a neutral name, never fake a real paper)
  name?: string; // dossier person name
  role?: string;
  value?: number; // stat
  prefix?: string;
  suffix?: string;
  statLabel?: string;
  quote?: string;
  author?: string;
  pin?: [number, number]; // map pin 0..1
  route?: [number, number][]; // map route points 0..1
  accent?: string; // per-scene accent colour override
  sfx?: string; // optional "sfx/whoosh.mp3" at scene start
  voiceSource?: "tts" | "user"; // "user" = cut from the user's own recording by import_voice.py (never re-generated)
  voiceOffset?: number; // frames before the voice starts (default 6; 0 for the user's own continuous recording)
  captions?: { text: string; start: number; end: number }[]; // exact subtitle timing (seconds in this scene), from an SRT
};

export type Storyboard = {
  meta: {
    titleEn: string;
    titleBn: string;
    fps?: number;
    accent?: string; // main accent, default red #E0262B
    accent2?: string; // second colour, default gold #F2B33D
    grade?: "vivid" | "warm" | "teal-orange" | "cool";
    subtitles?: boolean;
    filmLook?: boolean; // old-film scratches + grain over the whole video. Default false (modern, clean). Only when the user asks.
  };
  music?: { src: string; volume?: number; duck?: number; fadeIn?: number; fadeOut?: number };
  scenes: Scene[];
};
