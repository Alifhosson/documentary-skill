# Research and sources

## Facts: where to look (in this order)
1. **Encyclopaedias** for the backbone: Wikipedia (English + বাংলা), Banglapedia (en.banglapedia.org), Britannica.
   Wikipedia is a map, not the proof: follow its footnotes to the real sources.
2. **News portals** for events, numbers, quotes:
   - International: BBC (bbc.com, bbc.com/bengali), Reuters, AP News, Al Jazeera, The Guardian, The New York Times, DW, France24.
   - Bangladesh: Prothom Alo, The Daily Star, The Business Standard (tbsnews.net), bdnews24, Dhaka Tribune, Kaler Kantho, Jugantor.
   - India / region: The Hindu, Indian Express, Anandabazar, Dawn (Pakistan).
3. **History sites / archives**: History.com, National Archives (archives.gov, nationalarchives.gov.uk), Library of Congress,
   Imperial War Museums (iwm.org.uk), Smithsonian, Liberation War Museum (Bangladesh), UN/UNESCO pages, university pages (.edu/.ac).
4. **Primary**: official reports, court documents, government sites, the person's own speeches/books.

Rules: a number/date/name goes in the script only when **2 good sources agree** (VERIFIED). If they disagree, say so
("কোনো সূত্রমতে ৩০ লাখ, কোনো সূত্রমতে…"). Political or religious topics: give each side's view by its own source, no opinion.
Recent events: check the newest article date. Save every URL in `research/facts.md`.

Useful searches: `"<topic>" site:bbc.com`, `"<topic>" site:thedailystar.net`, `<topic> timeline`, `<topic> archive photos`,
`<topic> newsreel`, `<person> portrait`, Bangla: `<বিষয়> ইতিহাস`, `<বিষয়> প্রথম আলো`.

## Pictures and clips: where to look (in this order)
| Source | Command | Licence |
|---|---|---|
| Wikimedia Commons (commons.wikimedia.org) | `fetch_media.py commons "<English words>"` | free (PD / CC) – the script refuses non-free |
| Library of Congress (loc.gov/photos) | `fetch_media.py loc "<words>"`; if refused, browser + `url` | mostly PD; copy the item's rights text |
| Flickr Commons, Europeana, DPLA, Internet Archive (archive.org), NASA, US National Archives | find in browser → `url` | mostly PD / CC – write the licence |
| News / history article pages (BBC, Daily Star, Prothom Alo, History.com…) | `fetch_media.py page <article url>` | editorial: credit on screen; risky for monetised videos |
| Google Images / Google News (find, then go to the source page) | browser → `page` or `url` with `--page` | whatever the source page says |
| YouTube / news video (British Pathé, AP Archive, Reuters, BBC, newsreels on archive.org) | `fetch_media.py clip <url> --start .. --end ..` | short excerpt only, credit on screen |
| Pexels / Pixabay (modern b-roll: money, city, sea, crowd) | `fetch_media.py pexels "<words>" --video` (needs `PEXELS_API_KEY`) | free licence |

Search Commons/LoC with **English** words and real names ("Dhaka 1971", "Sheikh Mujibur Rahman portrait", "Partition of
India refugees 1947"). Try 2–3 phrasings. For a person: portrait + them at the event + the place.

Picture check (Read the file and look): right subject and era, sharp, ≥ ~1000 px wide, no watermark (Getty/Shutterstock/Alamy
= never), no other channel's logo, no gore close-ups. When nothing real exists for a moment, use a real picture of the place,
the document, a map, or a related object — not an invented one.

## Copyright, honestly
- PD / CC0: free. CC BY / BY-SA: free with credit (author + licence in the description). Pexels/Pixabay: free.
- News photos and TV clips are copyrighted. Short excerpts used for commentary/education with credit are a common practice
  ("fair use"/"fair dealing"), but YouTube Content ID can still claim or block them. Keep each excerpt short (≤ 10 s), put
  narration over it, credit it, and list it in the description. Tell the user which files are "news/editorial" so they decide.
- The music `assets/music/Mystery_Documentary_Background_Music.mp3` was given by the user; ask them for its licence page once
  and write it in the description.


## More free archives (fetch_media.py)
- `archive "<words>" --video --start 00:00:20 --end 00:00:28` — Internet Archive: old newsreels and films (public domain /
  CC BY / CC BY-SA only; -NC and -ND are skipped). Search in English, add "newsreel", the year, old place names (Dacca,
  East Pakistan, East Bengal). Only the asked seconds are cut (default 12 s).
- `archive "<words>"` — scanned photos, maps, old books.
- `openverse "<words>"` — CC / public-domain photos from Flickr, museums and many sites (≥ 800 px).
- Every command skips pictures marked as AI-made (Midjourney, Stable Diffusion, DALL-E, "AI generated" …). Never use an
  AI picture as a real one. Write the credit of every CC picture into the description.
