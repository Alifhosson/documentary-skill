# Fonts — packs, and when to use which

All fonts are free Google Fonts (SIL Open Font License: free for YouTube, monetised too). They load automatically
through `@remotion/google-fonts` while rendering (internet needed). **Nothing to install.**

Choose ONE pack per video in `public/storyboard.json`:
```json
"meta": { "fontPack": "mystery" }
```
Override single roles if needed: `"fonts": { "title": "Cinzel", "bn": "TiroBangla" }`, and `"titleScale": 0.8` if titles are too wide.
Keep the same pack for a whole series, so the channel has a recognisable look.

## Roles
| role | used for |
|---|---|
| `title` | big ENGLISH titles, title cards, dossier last name, end card |
| `type` | red tags, dates, "CASE FILE" lines (typewriter feel) |
| `paper` | newspaper masthead + headline, English quotes |
| `ui` | big numbers (years, stats), small labels, source credits |
| `bn` | Bangla subtitles and every (Bangla) line under a title |
| `bnTitle` | big Bangla words: Bangla quotes, the thumbnail's Bangla line |
| `thumb` | the thumbnail's big English word |

## The 6 packs
| pack | title | type | paper | ui | bn | bnTitle | thumb | use for |
|---|---|---|---|---|---|---|---|---|
| `classic` (default) | Bebas Neue | Special Elite | Playfair Display | Oswald | Hind Siliguri | Anek Bangla | Anton | any history / explainer |
| `mystery` | Staatliches | Courier Prime | Old Standard TT | Teko | Hind Siliguri | Noto Serif Bengali | Big Shoulders | crimes, unsolved cases, conspiracies, spies |
| `empire` | Cinzel | IM Fell English | Cormorant Garamond | Oswald | Tiro Bangla | Noto Serif Bengali | Cinzel | ancient history, kings, Mughals, Rome, Egypt, religion history |
| `war` | Black Ops One | Special Elite | Old Standard TT | Teko | Hind Siliguri | Mina | Anton | wars, battles, armies, 1971, WW1/WW2 |
| `modern` | Unbounded | Courier Prime | Libre Baskerville | Rajdhani | Anek Bangla | Baloo Da 2 | Archivo Black | business, money, tech, companies, today's politics |
| `bangladesh` | Big Shoulders | Special Elite | Playfair Display | Oswald | Noto Sans Bengali | Galada | Anton | Bangladesh history and culture, Bengal, Dhaka stories |

## Every font in the template (`template/src/theme.ts`)
- English display: Bebas Neue, Anton, Staatliches, Big Shoulders, Cinzel, Abril Fatface, Black Ops One, Unbounded, Archivo Black
- Typewriter / old print: Special Elite, Courier Prime, IM Fell English
- Serif / newspaper: Playfair Display, Old Standard TT, Libre Baskerville, Cormorant Garamond
- Numbers / labels: Oswald, Teko, Rajdhani, Orbitron, Montserrat
- **Bangla**: Hind Siliguri (clean, best for subtitles), Noto Sans Bengali (neutral), Anek Bangla (modern, strong),
  Noto Serif Bengali (serious, bookish), Tiro Bangla (classic print), Baloo Da 2 (round, bold), Mina (sharp, poster),
  Galada (handwritten/calligraphic - only short words), Atma (playful - rarely for documentaries)

A new Google Font: add one line to `F` in `theme.ts` (`Name: () => L(require("@remotion/google-fonts/Name"), ["700"])`,
with `["bengali","latin"]` for Bangla). The file name must exist in `node_modules/@remotion/google-fonts/dist/esm/`.

## Rules
- Bangla text ONLY in Bangla fonts (`bn`, `bnTitle`). English display fonts have no Bangla letters: they show boxes.
- Subtitles stay in a plain Bangla font (Hind Siliguri / Noto Sans Bengali / Anek Bangla), never Galada or Atma.
- Max 3 different-looking fonts on one screen. Titles in CAPS. Typewriter only for short tags and dates.
- After changing the pack, run `project.py boards` and look: wide fonts (Cinzel, Unbounded) wrap long titles, so shorten
  the title or set `titleScale`.
