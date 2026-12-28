# public/storyboard.json — every field

```json
{
  "meta": {
    "titleEn": "The Unsinkable Ship", "titleBn": "যে জাহাজ কখনো ডুববে না",
    "fps": 30,
    "accent": "#E0262B", "accent2": "#F2B33D",
    "grade": "vivid",                 // vivid | warm | teal-orange | cool
    "fontPack": "classic",            // classic | mystery | empire | war | modern | bangladesh  (references/fonts.md)
    "subtitles": true,
    "filmLook": false,                // true = old-film scratches + grain over everything (only if the user asks)
    "thumbnail": { "bg": "media/..jpg", "hero": "media/..-cut.png", "heroSide": "right",
                   "side": ["media/a.jpg", "media/b.jpg"], "top": "THE", "big": "UNSINKABLE?", "tag": "1912", "bn": "যে জাহাজ ডুববে না" }
  },
  "music": { "src": "music/bed.mp3", "volume": 0.16, "duck": 0.09 },
  "scenes": [ { "id": "s01", "type": "fullscreen", "...": "..." } ]
}
```

Paths are inside `public/` (`media/x.jpg`, `vo/s01.mp3`). `duration` and `voice` are written by `voice_bn.py` (mode A) or
`import_voice.py` (mode B, scene ids `v01…`) — do not type them.

## Fields used by every scene
| field | meaning |
|---|---|
| `id` | `s00`, `s01`, … unique, in order (also the voice file name) |
| `type` | one of the types below |
| `narration` | Bangla words of this scene (voice + subtitles). Empty for silent cards |
| `media` | list of `{ "src", "caption", "focus": [x,y], "startFrom": sec, "kind", "fit" }` — real pictures/clips. `"fit": "contain"` (fullscreen) shows the whole picture on a blurred copy: use it for wide/group photos in a 9:16 Short |
| `title` / `titleBn` | ENGLISH on-screen title / its Bangla meaning, shown as (…) |
| `sfx` | optional sound at scene start, e.g. `sfx/whoosh.mp3` (put files in public/sfx) |
| `accent` | colour override for this scene |
| `voiceSource` | `"user"` = cut from the user's own recording by `import_voice.py` — never re-voiced, never edit its words |
| `voiceOffset` | frames before the voice starts (default 6; `0` for the user's recording so it stays continuous) |
| `captions` | `[{text,start,end}]` exact subtitle timing in seconds inside this scene (from the SRT) |

## Per type
| type | extra fields | media used |
|---|---|---|
| `title` | `title`, `titleBn`, `subtitle` (typewriter line) | [0] blurred behind (optional) |
| `fullscreen` | `title`+`titleBn` (optional tag top-left) | 1–3 items, shown one after another |
| `timeline` | `year` (counts up if a number), `labels` [1–3 caps lines], `titleBn` | [0] main frame, [1] small frame + background |
| `collage` | `title`, `titleBn`, `date` | 2–4 photos (3rd/4th only in 16:9) |
| `dossier` | `name` ("First Last"), `role`, `titleBn`, `date`/`year` | [0] portrait |
| `newspaper` | `paperName` (invented!), `date`, `headline`, `title`+`titleBn` (tag) | [0] photo on the page |
| `stat` | `value` (number), `prefix` ("$"), `suffix` ("+", "M", "%"), `statLabel`, `titleBn` | [0] b-roll behind |
| `quote` | `quote` (Bangla or English), `author` | [0] portrait |
| `map` | `pin` [x,y] 0–1, `route` [[x,y],…], `title`, `titleBn` | [0] a real map picture |
| `desk` | `title`, `titleBn` | [0] hero print (camera pushes into it), [1..] other prints |
| `end` | `title`, `titleBn`, `subtitle` | [0] blurred behind |

## Adding a new scene type
Write a component in `template/src/scenes/Scenes.tsx` (props `{ scene, d }`, `d` = frames), add it to `SCENES` at the
bottom, add the name to `SceneType` in `src/types.ts`. Copy the same files into the project's `src/`.
