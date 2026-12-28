# Title, description, hashtags, thumbnail

## Title (English + Bangla in brackets)
`<English hook title> (<বাংলা শিরোনাম>)` — total ≤ 100 characters, the English part ≤ 60.
Patterns that work for history/explainer channels:
- The X Nobody Talks About · The Dark Side of X · How X Really Happened · Why X Failed · The Rise and Fall of X
- What Happened to X? · The Man Who … · X: The Untold Story · Inside X
Examples: `The Unsinkable Ship That Sank in 3 Hours (যে জাহাজ ৩ ঘণ্টায় ডুবে গেল)`,
`The Rise and Fall of the Mughal Empire (মুঘল সাম্রাজ্যের উত্থান ও পতন)`.
No lies, no clickbait the video does not answer. Offer the user 3 options, best first.
If vidIQ is connected, `vidiq_score_title` can score the options.

## Description (write in out/youtube.md)
```
<2 lines in Bangla: the hook question + what the viewer will learn>

<English one-line summary>

⏱️ Chapters
00:00 <হুক>
00:35 <শিরোনাম>
...                      ← python -I <skill>/scripts/chapters.py --project <p>

📚 Sources / তথ্যসূত্র
- <article title> — <url>          ← from research/facts.md
🖼️ Images & footage
- <file caption> — <author>, <licence>, <url>   ← from sources.csv
🎵 Music: <name> — <licence url>

#History #Documentary #<Topic> #ইতিহাস #বাংলা_ডকুমেন্টারি #<বিষয়> #Explained
```
Hashtags: 3–5 in the description's last line (YouTube shows the first 3 above the title), mix English + Bangla.
Tags (for the upload form, 15–25): topic names in English and Bangla, people, places, years, "bangla documentary",
"history in bangla", "explained in bangla". If vidIQ is connected, `vidiq_keyword_research` helps.
Upload `captions-bn.srt` as Bangla subtitles.

## Thumbnail (1280×720) — see assets/reference-thumbnails/
Common pattern in all 10 references: **dark background with red light, ONE big real face (cut out, glowing edge), 1–3 huge
words in a heavy font, maybe one red box word, small pinned evidence photos, an arrow / question mark / red string.**
- big word ≤ 3 words, readable on a phone (`DOWNFALL`, `EXPOSED?`, `$83B LOST`, `HITLER`)
- the face looks at the camera or at the words; strong emotion
- colours: red/black + one bright (yellow or white). Never the same text as the title — they work together.
Make it: `cutout.py` on the best portrait → set `meta.thumbnail` → `npx remotion still Thumbnail out/thumbnail.png` → Read it.
Make 2 versions (different word/face) and let the user choose. vidIQ `vidiq_score_thumbnail` can compare them.
