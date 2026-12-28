---
name: documentary-skill
description: Makes colourful motion-graphics HISTORY / DOCUMENTARY / EXPLAINER videos for a Bangla YouTube channel, mostly about BANGLADESH (also world topics). From a topic, or from the user's own voiceover + SRT, it researches trusted Bangladeshi and international news and history sites, writes the Bangla script, collects REAL photos and clips (Wikimedia Commons, news portals, archives, Google, YouTube news excerpts) with their sources, colours black-and-white photos, makes the Bangla voice (or uses the user's), music, exact subtitles, shows the user a numbered scene preview and waits for their OK, then renders the 16:9 video, 9:16 Shorts, thumbnail, and the English (Bangla) title, description and hashtags. Use for "ডকুমেন্টারি বানাও", "হিস্ট্রি ভিডিও বানাও", "এই টপিক নিয়ে ভিডিও", "আমার ভয়েস আর SRT দিয়ে ভিডিও বানাও", "make a documentary/explainer/history video about X", for changes to a video made with this skill, or to set the skill up on a new computer.
---

# Documentary Skill

Topic (or the user's voice) in → finished YouTube video out: **real pictures, moving motion graphics, Bangla voice,
English titles with (Bangla) under them, always in colour.** The look comes from `assets/reference-boards/`
(photo collage + red tags, big-year timeline, newspaper, dark dossier, photos on a desk, cinematic title streak).

Talk to the user in **Bangla**, short and plain. Run every command yourself. On Windows write `python`, and run every
script as `python -I <skill>/scripts/<name>.py` (`<skill>` = the folder of this file). Long renders: in the background.

## Files — read when the step says so
| File | When |
|---|---|
| `references/bangladesh-sources.md` | **every video** (most are about Bangladesh): facts, Commons categories, old place names, BD news/TV clips |
| `references/research-and-sources.md` | research: trusted sites worldwide, picture/clip sources, copyright |
| `references/script-writing-bn.md` | writing the Bangla narration (structure, pace, numbers, names) |
| `references/style-guide.md` | before the storyboard: scene types, pacing, colours, text rules |
| `references/storyboard-fields.md` | while writing `public/storyboard.json` |
| `references/fonts.md` | choosing `meta.fontPack` (classic, mystery, empire, war, modern, bangladesh) |
| `references/youtube-metadata.md` | title, description, hashtags, chapters, thumbnail |
| `references/channel-study.md` | planning a new series / format |
| `example/` | a finished demo (Titanic): storyboard, sources, boards, thumbnail |

## 0. First time on a computer
    powershell -ExecutionPolicy Bypass -File <skill>/setup.ps1
    python -I <skill>/scripts/project.py doctor

Installs only what is missing: FFmpeg, Node.js, Python packages (OpenCV 4, PySceneDetect, Pillow, edge-tts, yt-dlp,
faster-whisper, rembg) and the Remotion engine in `template/`. Every `MISSING` must be fixed first. Needs internet.
No paid account is needed. You can **see pictures** with Read, **watch a video** as a contact sheet
(`project.py inspect <video>` → Read the jpg), **search** with web search, and **open pages** with the browser tools.

## 1. What did the user give? → choose the mode
| The user gives | Mode |
|---|---|
| only a topic | **A — our voice**: research → script → generated Bangla voice |
| a voiceover **+ SRT** (their own or from another tool) | **B — their voice**: the SRT is the script; never change their words or timing |
| a voiceover without SRT | **B**: if you know the script (you wrote it, or the user pasted it), make the SRT yourself — script lines + the pauses from `ffmpeg -af silencedetect=noise=-38dB:d=0.22` (one pause = one line end); else faster-whisper (large-v3, slow) — show the text to the user and fix spelling |
| a script (text) without voice | **A** without writing a script: check its facts, then voice it |

**Real scenes always.** Every video is built on REAL photos and clips (steps 2–11).

In ONE short message ask only what is missing, offer defaults, and go on with the defaults if there is no answer:
length **8–12 min** (mode A) · also **1–2 Shorts**? (yes) · voice **male** / female (mode A). Do not ask for a channel name.
Then work without stopping until the preview (step 8).

## 2. Make the project
    python -I <skill>/scripts/project.py new C:\Explainer-video\projects\<topic-slug> --title-en "English Title" --title-bn "বাংলা শিরোনাম"

Never inside the skill. The project has `public/storyboard.json` (the whole video), `public/media/`, `public/vo/`,
`research/`, `sources.csv`. Mode B: put the user's files in `research/` (keep the originals untouched).

## 3. Research ⛔ facts first (mode B too: check the facts the user's voice says)
Read `references/bangladesh-sources.md`, then `references/research-and-sources.md`. At least **6 sources**: Banglapedia /
Wikipedia + 2 Bangladeshi news portals (Prothom Alo, Daily Star, TBS, bdnews24…) + 1 international (BBC Bangla, Reuters,
AP, Al Jazeera…) + an archive/official source. Write `research/facts.md`: each date, number, name with its URL, marked
**VERIFIED** (2+ sources agree) / **DISPUTED** (say both: "কোনো সূত্রমতে…") / **UNKNOWN** (leave out).
Keep fact and opinion apart: an interpretation is said as one ("ধারণা করা হয়…"), never as proof. An uncertain number is
said in words ("হাজারো মানুষ"), never an invented exact figure. Every number on screen must be a VERIFIED row.
**The angle first:** for a topic, propose 3 angles in one sentence each (a question or a surprise, e.g. "যে বন বছরের
অর্ধেক পানির নিচে থাকে, সে বাঁচে কীভাবে?" — not "রাতারগুল সম্পর্কে"), the user picks one (default: the most surprising).
**The question in a picture:** write the FIRST frame, the question it raises, and the LAST frame that answers it. The
first frame must already show the thing (a person, place, object), never a black screen or a plain title.
**Evidence table** in `research/facts.md` for every key claim: time · picture · spoken words · source (URL, page,
timecode) · what the viewer can SEE that proves it. The proof picture gets the biggest part of the frame and enough
time to read (≥ 2 s). A reconstruction (map, diagram, drawing) is labelled when it first appears.
Mode B: if the user's voice says something wrong or disputed, **tell them** at the preview (step 8); never cut or change
their recording yourself.

## 4. Script and voice
**Mode A** — read `references/script-writing-bn.md`. Write `research/script.md` as scenes (one idea, 1–3 sentences,
6–12 s each; 10 min ≈ 60–80 scenes), put them into `public/storyboard.json` (`id`, `type`, `narration`), then:

    python -I <skill>/scripts/voice_bn.py --project <p> --voice male          # or female; --redo s07 after a change

(Paid voice from vidIQ / ElevenLabs: save `public/vo/<id>.mp3` per scene, then `voice_bn.py --measure-only`.)
Length: Bangla narration ≈ 120–130 words per minute (1-min Short ≈ 120 words, 10 min ≈ 1,250). When the user will
record the voice, give the script as one clean block to copy (no times, no scene marks, no notes inside it).

**Mode B** — the user's recording becomes the scenes:

    python -I <skill>/scripts/import_voice.py --project <p> --voice research/voice.mp3 --srt research/voice.srt
    python -I <skill>/scripts/import_voice.py --project <p> --voice research/voice.mp3          # no SRT: whisper makes one

It groups the SRT lines into scenes of ~8 s (cut only after a line, at sentence ends/pauses), cuts the voice into
`public/vo/v01.mp3…`, and writes scenes `v01, v02…` with the narration, exact duration and **exact SRT subtitle timing**
(`captions`). The scenes play back to back = their recording, unchanged. Then give every `v..` scene its `type` and
`media`; do not edit `narration`, `duration`, `captions`, `voice*` of those scenes. A `title` card at the start and an `end`
card may be added (no voice); `voice_bn.py` never touches the user's voice.

## 5. Storyboard (read `style-guide.md`, `storyboard-fields.md`, `fonts.md`)
- every on-screen title is **ENGLISH** + its **(Bangla)** line (`title` + `titleBn`)
- every scene shows **real** pictures/clips of the actual people, places, documents (maps/charts for places/numbers)
- **MANY short scenes**: every scene 3–6 s (about 12–18 scenes per minute), and every scene has **2 or more** pictures/clips;
  the picture changes every **2–3 s**. A 1-minute Short has at least 12 scenes and 25+ pictures/clips. Few scenes = wrong.
- **build the first scene first**: make scene 1 (or the hook), render 3 stills (start, middle, end) and look; fix it,
  then build the rest — not 20 scenes and then find that none of them work
- **one motion inside every scene, written down before building it**: a slow zoom alone is not enough. Pick from:
  photos drop in one by one (collage), year counts (timeline), route draws (map), number counts up (stat), a red circle
  or underline draws on the key word / face **at the moment the voice says it**, a name tag types on, a stamp slams
  (at most 1–2 per Short, for the biggest fact), a picture slides over the last one
- **the same person = the same picture style every time**: choose one main portrait per person and reuse it; never a
  different-looking person for the same name, never a picture of someone else
- **every map, document and newspaper is about this story** (never a map of another event or year with its own title)
- **everything comes in animated**: the template slides / pops / wipes each new scene in over the last one, and each
  picture inside a scene slides or pops in (`components/Enter.tsx`). Never a still picture standing for long: mix types
  with built-in motion (collage drops photos one by one, timeline counts the year, map draws, stat counts up)
- open with a hook before the `title` card; never the same scene type 3× in a row; chapter `title` cards between parts
- **the video itself looks modern and clean** (sharp, colourful, no film scratches/grain/sepia over it); only the archive
  pictures and clips inside it are old. Keep `meta.grade` `vivid` (or `teal-orange`/`cool`); `meta.filmLook: true` only if the user asks for an old-film look
- `meta.fontPack` + `meta.accent` for the topic (Bangladesh: `bangladesh` or `war` for 1971, green `#006A4E` + red `#F42A41`)

## 6. Pictures and clips — Bangladesh first, then the world
For every scene find pictures of exactly what is said (`references/bangladesh-sources.md` for BD topics):

    python -I <skill>/scripts/fetch_media.py --project <p> commons-cat "Category:Bengali Language Movement" --n 6 --prefix s03
    python -I <skill>/scripts/fetch_media.py --project <p> commons "Dacca 1971" --n 4 --prefix s03         # old names too!
    python -I <skill>/scripts/fetch_media.py --project <p> archive "East Pakistan newsreel 1952" --video --start 00:00:30 --end 00:00:38 --prefix s03
    python -I <skill>/scripts/fetch_media.py --project <p> openverse "Sylhet swamp forest" --n 4 --prefix s03   # CC photos from many sites
    python -I <skill>/scripts/fetch_media.py --project <p> page <Prothom Alo / Daily Star / BBC article url> --n 3 --prefix s03
    python -I <skill>/scripts/fetch_media.py --project <p> url <image url> --name s03-x --page <source page> --licence "..."
    python -I <skill>/scripts/fetch_media.py --project <p> clip <YouTube / news video url> --start 00:01:10 --end 00:01:16 --name s03-clip

Google Images / News: search in Bangla and English, open the **source page**, then `page` or `url --page` (source logged).
Every file gets a row in `sources.csv`. **Read (look at) every picture**: right person/place/time, sharp, ≥ ~1000 px, no
watermark, no other channel's logo. Delete bad ones. Clips: `project.py inspect <clip>` and look.
`fetch_media.py` already takes the ORIGINAL file (not a small thumbnail). Then make small or soft pictures sharp:

    python -I <skill>/scripts/enhance.py --project <p>            # AI upscale every picture under 1080 px (originals kept as *-orig)

A picture under ~600 px stays soft even after this: find a bigger copy (other site, Commons original) or use it small
(collage, dossier), never fullscreen. Then make them colourful:

    python -I <skill>/scripts/colorize.py --project <p>                          # every grey photo (originals kept as *-bw)
    python -I <skill>/scripts/colorize.py --video <p>/public/media/s03-clip.mp4  # a grey newsreel clip

`clip` removes burned-in black bars. Sites that refuse automatic download (403, login, JavaScript): look in the browser and
save only a free picture with `url`. Never fake a browser or get around a refusal.

## 7. Music, check, look
    python -I <skill>/scripts/music_bed.py --project <p>        # the skill's mystery music, seamless loops, exact length
    python -I <skill>/scripts/project.py check --project <p>    # fix every "!" line
    python -I <skill>/scripts/project.py boards --project <p>   # storyboard pages -> boards/board_1.jpg, board_2.jpg ... (add --short for 9:16)

Music follows `assets/music/MUSIC_DIRECTION.txt` (≈16 % with no voice, ≈9 % under the voice, fade in 2.5 s / out 5 s).
**Read every `boards/board_N.jpg`** (white pages, each picture labelled "s03  12.4s"; a fullscreen scene shows each of its
pictures) and look closely at some single stills: sharp (no blurry or blocky photo), varied scene types (never all
fullscreen: mix timeline, collage, map, stat, quote, dossier), colourful, right picture for the words, text readable, Bangla not broken,
subtitles not covering faces. Fix and repeat. (Run `music_bed.py` again whenever the length changes.)

## 8. ⛔ Preview for the user — WAIT for their OK (never skip)
    python -I <skill>/scripts/project.py preview --project <p>

Makes `out/preview/`: `_full-preview.mp4` (half size, a small scene number "s03" in the top corner, nothing else), one clip
per scene, and `review.md` (time, on-screen text, voice text, each picture + source).
**Send the scenes like a storyboard:** first the `boards/board_1.jpg`, `board_2.jpg` … pages (SendUserFile, display "render")
with one or two sentences, then `_full-preview.mp4` and `review.md`. List any fact problem you found (mode B), and ask:

> "ভিডিওর সব সিন রেডি। প্রিভিউ দেখে বলুন কোনো ভুল আছে কিনা — সিন নম্বর লিখে বলবেন কী বদলাতে হবে
> (যেমন: s03 ছবি ভুল, s05 সাল হবে ১৯৭১)। সব ঠিক থাকলে লিখুন "ঠিক আছে", তখন ফাইনাল ভিডিও বানাব।"

Then **stop**. Corrections → fix exactly those scenes (picture: fetch + look again; words in mode A: `narration` +
`voice_bn.py --redo <id>`; words in mode B: ask the user for a new recording of that part, or leave it), `music_bed.py`
if the length changed, `preview` again, send only the changed clips with a short list of what changed. Repeat until OK.
Nothing final (video, Short, upload) before the user's OK.

## 9. Render (after the OK)
    python -I <skill>/scripts/project.py render --project <p>                                       # out/video-16x9.mp4, -14 LUFS, captions-bn.srt
    python -I <skill>/scripts/project.py render --project <p> --short --scenes s00,s04,s09 --name short1   # 9:16 Short (30–60 s, the strongest moment)
    npx remotion still Thumbnail out/thumbnail.png                                                  # (in the project) 1280×720

`captions-bn.srt` is written from the final timing (exact SRT lines in mode B). Then **review the exported file**
(the real file the user gets, every Short too):

    python -I <skill>/scripts/project.py review out/video-16x9.mp4 --project <p>      # -> review/ frames + FIX list

It checks that the file plays to the end, length = storyboard, no black / frozen (4 s+) picture, no silent hole over
1.6 s, loudness ≈ -14 LUFS, subtitles not past the end, and saves first/last frame, the opening as a muted phone sheet
and a whole-video sheet. Fix every `!`, render again, review the NEW file. Then LOOK: is the opening question clear
muted and small? Is every number, name, date and map on screen right (facts.md)? Is a picture of something else used?

## 10. Thumbnail, title, description, hashtags (`references/youtube-metadata.md`)
Thumbnail like `assets/reference-thumbnails/`: dark + accent light, one big real face (`cutout.py <photo>` → `*-cut.png`),
1–3 huge English words, a tag, small pinned photos → `meta.thumbnail` → still → Read it; make 2 versions.
Write `out/youtube.md`: 3 titles `English Title (বাংলা শিরোনাম)`, Bangla description, chapters (`chapters.py --project <p>`),
sources (facts.md + sources.csv), music credit, 3–5 hashtags (English + Bangla), 15–25 tags (all tags together
≤ 500 characters), and a **pinned comment**: one question that starts a discussion ("আপনার কী মনে হয়…?").
Titles: a question or a surprise, never a plain summary; no claim the video does not prove.

## 11. Hand over
In Bangla: where the video, Shorts, thumbnail(s), `youtube.md` and `captions-bn.srt` are, the length, and which pictures or
clips are "news/unknown" licence (check before monetising). Changes later: edit → boards → preview (OK) → render.

## Never
- a map, newspaper or document that is about something else (e.g. the 1947 Sylhet referendum map for a nature video): every map shows only the place told about, with no other title or legend on it
- a made-up newspaper page used as "news" for a claim; a stat number that is not in the checked facts (`facts.md`)
- known wrong facts in the final video: when your own check finds a mistake in the user's voice, ask the user and do not render, schedule or upload until they answer
- uploading or scheduling an upload by yourself: only after the user's OK on the FINAL video
- the channel name or logo anywhere in the video (title, tag, corner, end card, Short): the user does not want it; only if they ask for it
- a black-and-white final video, or a scene without a real picture
- an "old film" look over the whole video (scratch lines, heavy grain, sepia): the video is modern, only the archive material is old
- invented facts, quotes, dates, or AI pictures shown as real history
- changing the user's recorded words, or rendering the final video before the user's OK on the preview
- a fake masthead of a real newspaper (use an invented one), another channel's logo/watermark, Getty/Shutterstock pictures
- Bangla text in an English display font (Bangla always uses the pack's Bangla fonts — the template does this)
- more than ~10 s from one news/YouTube clip; always credit on screen (`caption`) and in the description
- one-sided or insulting words on political / religious topics
