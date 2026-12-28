# Bangladesh first — where to find facts, pictures and clips

Most videos of this channel are about **Bangladesh** (history, politics, people, places, events, economy, culture).
Some are about the world. For a Bangladesh topic, follow this file **before** research-and-sources.md; for a world topic,
still look for the **Bangladesh / South Asia angle** (how it touched Bangladesh, Bangladeshi people, prices, migrants…)
and give it one scene if it is real and sourced.

## Facts
| Where | Good for |
|---|---|
| Banglapedia (en.banglapedia.org, bn.banglapedia.org) | the national encyclopaedia: people, places, history, dates |
| Wikipedia বাংলা + English (follow the footnotes) | overview, timelines |
| Prothom Alo, The Daily Star, The Business Standard, bdnews24, Dhaka Tribune, Kaler Kantho, Jugantor, Samakal, New Age | events, numbers, quotes, interviews, old reports ("archive" pages) |
| BBC News বাংলা, DW বাংলা, VOA Bangla, Anandabazar | outside view, older reports, explainers |
| BSS (national news agency), government sites (*.gov.bd), Bangladesh Bureau of Statistics (bbs.gov.bd), Bangladesh Bank | official numbers |
| Liberation War Museum (Muktijuddho Jadughar), Bangladesh National Museum, Bangladesh National Archives | 1971, Language Movement, national history |
| International: Reuters, AP, Al Jazeera, The Guardian, NYT archive, UN / World Bank / UNHCR reports | 1971 abroad, Rohingya, economy, disasters |

Political topics (parties, leaders, 1975, 1990, 2024 …) are sensitive: only verified facts, each side by its own source,
no opinion words, no insults, no unproven claims. Religious topics: respectful, facts only.

## Pictures
1. **Wikimedia Commons categories** (free, the safest):
   `fetch_media.py commons-cat "Category:Bengali Language Movement"` — other useful categories:
   `Category:Bangladesh Liberation War`, `Category:History of Bangladesh`, `Category:Old photographs of Dhaka`,
   `Category:Dhaka`, `Category:Sundarbans`, `Category:Rivers of Bangladesh`, `Category:Padma Bridge`,
   `Category:Rohingya refugees in Bangladesh`, `Category:Sheikh Mujibur Rahman`, `Category:Ziaur Rahman`,
   `Category:Shaheed Minar, Dhaka`, `Category:Ahsan Manzil`, `Category:Chittagong`, `Category:Sylhet`.
   (Check the exact name on commons.wikimedia.org: search "Category:<words>". Sub-categories are separate.)
2. **Commons search with the OLD names**: before 1982 Dhaka was spelled **"Dacca"**; Bangladesh before 1971 was
   **"East Pakistan"** (1955–71) / **"East Bengal"** (1947–55); Chattogram = "Chittagong", Barishal = "Barisal",
   Kolkata = "Calcutta". Search both: `commons "Dacca 1971"`, `commons "East Pakistan 1970 cyclone"`.
3. **News portal pages**: `fetch_media.py page <Prothom Alo / Daily Star / TBS / BBC Bangla article url>` — editorial photos:
   credit on screen ("Photo: Prothom Alo"), short use, note it for the user.
4. **Google Images** with Bangla AND English words: `"<বিষয়> ছবি"`, `"<বিষয়> পুরনো ছবি"`, `"<topic> Bangladesh photo"`,
   then open the source page and use `page` / `url --page`.
5. Famous 1971 photos (Rashid Talukder, Raghu Rai, Kishor Parekh, Abbas…) are copyrighted works: use only with credit, few,
   short, and tell the user. Getty/Alamy/Shutterstock: never download.
6. Maps: Commons `Category:Maps of Bangladesh`, `Category:Maps of the Bangladesh Liberation War`; or an OpenStreetMap
   screenshot (credit "© OpenStreetMap contributors").

## Clips (video)
`fetch_media.py clip <url> --start .. --end ..` (≤ 10 s each, narration over it, credit on screen + description):
- Bangladeshi TV/news on YouTube: BTV, Somoy TV, Jamuna TV, Channel 24, ATN News, Independent TV, DBC News, NTV,
  Ekattor TV, RTV, Channel i, Prothom Alo / Daily Star / TBS video, BBC News বাংলা, DW বাংলা
- 1971 & old footage: British Pathé, AP Archive, Reuters (YouTube channels), Internet Archive newsreels; search
  "East Pakistan 1971 newsreel", "Dacca 1971 footage", "Bangladesh 1972 archive"
- Modern b-roll of Bangladesh (Dhaka traffic, rivers, villages, garments, Padma Bridge): search YouTube
  "Dhaka drone 4K", then prefer clips whose description allows reuse (CC BY) — `yt-dlp` shows `license`.
Look at each clip with `project.py inspect <clip>` before using it: no other channel's logo/watermark in the middle,
no burned-in subtitles, no presenter talking to camera.

## Look for Bangladesh topics
`meta.fontPack: "bangladesh"` (or `war` for 1971), accent green `#006A4E` + red `#F42A41` for national topics.
On-screen English titles still use the English spelling of names (Sheikh Mujibur Rahman, Dhaka), Bangla line under it.
