// Fonts come in PACKS (see references/fonts.md). Pick one per video with storyboard.json -> meta.fontPack.
// Only the chosen pack is loaded. All fonts are free Google Fonts (OFL), loaded by @remotion/google-fonts.
import storyboardJson from "../public/storyboard.json";

type Loader = () => string;
const L = (mod: any, weights: string[], subsets: string[] = ["latin"]): string =>
  mod.loadFont("normal", { weights, subsets }).fontFamily;

// one entry per font: lazy, so unused fonts are never downloaded
const F: Record<string, Loader> = {
  // English display / titles
  BebasNeue: () => L(require("@remotion/google-fonts/BebasNeue"), ["400"]),
  Anton: () => L(require("@remotion/google-fonts/Anton"), ["400"]),
  Staatliches: () => L(require("@remotion/google-fonts/Staatliches"), ["400"]),
  BigShoulders: () => L(require("@remotion/google-fonts/BigShoulders"), ["800"]),
  Cinzel: () => L(require("@remotion/google-fonts/Cinzel"), ["700"]),
  AbrilFatface: () => L(require("@remotion/google-fonts/AbrilFatface"), ["400"]),
  BlackOpsOne: () => L(require("@remotion/google-fonts/BlackOpsOne"), ["400"]),
  Unbounded: () => L(require("@remotion/google-fonts/Unbounded"), ["700"]),
  ArchivoBlack: () => L(require("@remotion/google-fonts/ArchivoBlack"), ["400"]),
  // typewriter / tags / dates
  SpecialElite: () => L(require("@remotion/google-fonts/SpecialElite"), ["400"]),
  CourierPrime: () => L(require("@remotion/google-fonts/CourierPrime"), ["400", "700"]),
  IMFellEnglish: () => L(require("@remotion/google-fonts/IMFellEnglish"), ["400"]),
  // newspaper / serif
  PlayfairDisplay: () => L(require("@remotion/google-fonts/PlayfairDisplay"), ["700", "900"]),
  OldStandardTT: () => L(require("@remotion/google-fonts/OldStandardTT"), ["700"]),
  LibreBaskerville: () => L(require("@remotion/google-fonts/LibreBaskerville"), ["700"]),
  CormorantGaramond: () => L(require("@remotion/google-fonts/CormorantGaramond"), ["700"]),
  // labels / numbers
  Oswald: () => L(require("@remotion/google-fonts/Oswald"), ["500", "700"]),
  Teko: () => L(require("@remotion/google-fonts/Teko"), ["600"]),
  Rajdhani: () => L(require("@remotion/google-fonts/Rajdhani"), ["700"]),
  Orbitron: () => L(require("@remotion/google-fonts/Orbitron"), ["700"]),
  Montserrat: () => L(require("@remotion/google-fonts/Montserrat"), ["600", "800"]),
  // BANGLA (always with the bengali subset)
  HindSiliguri: () => L(require("@remotion/google-fonts/HindSiliguri"), ["500", "700"], ["bengali", "latin"]),
  NotoSerifBengali: () => L(require("@remotion/google-fonts/NotoSerifBengali"), ["600", "800"], ["bengali", "latin"]),
  TiroBangla: () => L(require("@remotion/google-fonts/TiroBangla"), ["400"], ["bengali", "latin"]),
  BalooDa2: () => L(require("@remotion/google-fonts/BalooDa2"), ["600", "800"], ["bengali", "latin"]),
  AnekBangla: () => L(require("@remotion/google-fonts/AnekBangla"), ["600", "800"], ["bengali", "latin"]),
  Galada: () => L(require("@remotion/google-fonts/Galada"), ["400"], ["bengali", "latin"]),
  Atma: () => L(require("@remotion/google-fonts/Atma"), ["600", "700"], ["bengali", "latin"]),
  Mina: () => L(require("@remotion/google-fonts/Mina"), ["700"], ["bengali", "latin"]),
  NotoSansBengali: () => L(require("@remotion/google-fonts/NotoSansBengali"), ["600", "800"], ["bengali", "latin"]),
};

// title = big English titles · type = typewriter tags/dates · paper = newspaper · ui = labels/numbers
// bn = Bangla subtitles + (Bangla) lines · bnTitle = big Bangla words (thumbnail, quotes) · thumb = thumbnail big word
export const FONT_PACKS: Record<string, Record<string, string>> = {
  classic: { title: "BebasNeue", type: "SpecialElite", paper: "PlayfairDisplay", ui: "Oswald", bn: "HindSiliguri", bnTitle: "AnekBangla", thumb: "Anton" },
  mystery: { title: "Staatliches", type: "CourierPrime", paper: "OldStandardTT", ui: "Teko", bn: "HindSiliguri", bnTitle: "NotoSerifBengali", thumb: "BigShoulders" },
  empire: { title: "Cinzel", type: "IMFellEnglish", paper: "CormorantGaramond", ui: "Oswald", bn: "TiroBangla", bnTitle: "NotoSerifBengali", thumb: "Cinzel" },
  war: { title: "BlackOpsOne", type: "SpecialElite", paper: "OldStandardTT", ui: "Teko", bn: "HindSiliguri", bnTitle: "Mina", thumb: "Anton" },
  modern: { title: "Unbounded", type: "CourierPrime", paper: "LibreBaskerville", ui: "Rajdhani", bn: "AnekBangla", bnTitle: "BalooDa2", thumb: "ArchivoBlack" },
  bangladesh: { title: "BigShoulders", type: "SpecialElite", paper: "PlayfairDisplay", ui: "Oswald", bn: "NotoSansBengali", bnTitle: "Galada", thumb: "Anton" },
};

const meta: any = (storyboardJson as any).meta ?? {};
const pack = { ...FONT_PACKS[meta.fontPack ?? "classic"] ?? FONT_PACKS.classic, ...(meta.fonts ?? {}) };
const load = (name: string, fallback: string) => (F[name] ?? F[fallback])();

export const FONT_TITLE = load(pack.title, "BebasNeue"); // big English titles
// wide fonts (Cinzel, Unbounded, Black Ops One) need smaller sizes so titles stay on one line
const WIDE: Record<string, number> = { Cinzel: 0.7, Unbounded: 0.68, BlackOpsOne: 0.78, AbrilFatface: 0.85, Staatliches: 0.95 };
export const TITLE_SCALE: number = Number(meta.titleScale ?? WIDE[pack.title] ?? 1);
export const FONT_TYPE = load(pack.type, "SpecialElite"); // typewriter tags / dates
export const FONT_PAPER = load(pack.paper, "PlayfairDisplay"); // newspaper
export const FONT_UI = load(pack.ui, "Oswald"); // labels, numbers
export const FONT_BN = load(pack.bn, "HindSiliguri"); // Bangla subtitles and (Bangla) lines
export const FONT_BN_TITLE = load(pack.bnTitle, "AnekBangla"); // big Bangla words
export const FONT_THUMB = load(pack.thumb, "Anton"); // thumbnail big word

export const DEFAULT_ACCENT = "#E0262B"; // documentary red
export const DEFAULT_ACCENT2 = "#F2B33D"; // gold
export const INK = "#141414";
export const PAPER = "#EFE6D2";

// Colour grades: the channel look is COLOURFUL, never black-and-white.
export const GRADES: Record<string, string> = {
  vivid: "contrast(1.12) saturate(1.25) brightness(1.02)",
  warm: "contrast(1.1) saturate(1.15) sepia(0.12) brightness(1.03)",
  "teal-orange": "contrast(1.15) saturate(1.2) hue-rotate(-6deg)",
  cool: "contrast(1.1) saturate(1.1) hue-rotate(8deg)",
};
