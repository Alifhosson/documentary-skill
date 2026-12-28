# Style guide — what the video looks like

Look at `assets/reference-boards/*.jpg` once (each is a 4×4 frame grid of one reference video the user gave):

| Board | What to take from it | Our scene type |
|---|---|---|
| 01-photo-collage-labels | 2–4 photo prints, torn edges, grunge paper, one big caps word in a red box, date in typewriter | `collage` |
| 02-cinematic-title-streak | dark smoky background, a golden light streak sweeps, wide-spaced title letters | `title` |
| 03-money-broll, 06-stock-data-broll | full-screen moving b-roll (money, stock numbers) behind a number | `stat`, `fullscreen` |
| 04-timeline-year-frames | huge year number, red typewriter tags, white-bordered photo, blurred photo behind | `timeline` |
| 05-newspaper-history, 09-newspaper-spin | newspaper page flies/spins in, camera pushes to headline + photo, warm light leaks | `newspaper` |
| 07-photos-on-desk-to-live | old prints on a desk, camera pushes into one print and it becomes the full shot | `desk` → `fullscreen` |
| 08-dossier-names | dark case file, portrait, FIRST name small / LAST name big, red marker circle | `dossier` |

The references are black-and-white. **Ours are colourful**: real colour photos first, old grey photos coloured with
`colorize.py`, grade `vivid` (contrast + saturation), warm light leaks, red `#E0262B` + gold `#F2B33D` accents.

## Scene types and when to use them
| Type | Use for | Length |
|---|---|---|
| `title` | the name card after the hook (and chapter cards between big parts) | 4–8 s |
| `fullscreen` | most scenes: the place, the event, the crowd; 1–3 pictures/clips cycle | 5–12 s |
| `timeline` | a date matters ("1947", "25 March 1971") | 6–10 s |
| `collage` | many sides of one thing (life of a person, a city then/now) | 7–12 s |
| `dossier` | introducing a person (who is he/she, role) | 6–9 s |
| `newspaper` | how the world reacted, headlines, a scandal breaking | 6–10 s |
| `stat` | one number that shocks (deaths, money, distance) | 5–8 s |
| `quote` | a real, sourced quote of a real person | 6–10 s |
| `map` | where it happened, a route, borders (use a real map image: Commons/OSM screenshot) | 6–10 s |
| `desk` | the start of a story "in the archives…", or a mystery | 6–9 s |
| `end` | thanks + subscribe + next video | 4–6 s |

A good 10-minute rhythm: hook (3–5 fast `fullscreen` scenes) → `title` → then per chapter: `timeline` or `map` to place it,
3–6 `fullscreen`/`collage`, one `dossier`/`quote`/`stat`/`newspaper` as a highlight → chapter `title` card → … → `end`.

## Text on screen
- Titles, tags, labels, names: **ENGLISH, CAPS, short** (1–4 words). Under/next to them the **(Bangla)** meaning: `titleBn`.
- Subtitles (narration) are Bangla, automatic from `narration`; keep them on (`meta.subtitles: true`).
- Source credit bottom-right from `media[].caption`: "Dhaka, 1971 — Wikimedia Commons" / "Photo: Reuters" / "Video: BBC".
- Never put more than ~12 words of English on screen at once.

## Motion
Every still picture moves (Ken Burns is built in). Use `focus: [x, y]` (0–1) to zoom toward a face or detail.
Cuts have a 2-frame white flash and a short fade (built in), and a soft vignette. The video is **modern and clean**:
no film scratches, grain or sepia over the whole video (users find it looks "ancient"); the old look belongs only to the
archive photos/clips themselves. `meta.filmLook: true` turns the old-film overlay on, only when the user asks for it.
Do not add more effects than that: the story and the pictures carry the video.

## Colour choice per topic (`meta.accent`, `meta.grade`)
- war, crime, mystery, disaster: red `#E0262B`, grade `vivid`
- money, business, empires: gold `#F2B33D` as accent, `#E0262B` as accent2, grade `warm`
- science, space, sea: `#1FA2FF`, grade `cool`
- Bangladesh liberation / national: green `#006A4E` + red `#F42A41`, grade `vivid`
