# documentary-skill

A skill for AI agents that makes colourful **history / documentary / explainer videos in Bangla**, mostly about
Bangladesh (world topics too): real photos and clips with their sources, motion graphics, Bangla voice (or your own
voice + SRT), English titles with (Bangla) under them, subtitles, music, a scene preview for your OK, then the 16:9
video, 9:16 Shorts, thumbnail, title, description and hashtags.

বাংলায় ইতিহাস / ডকুমেন্টারি / এক্সপ্লেইনার ভিডিও বানানোর স্কিল। আসল ছবি আর ক্লিপ, রঙিন মোশন গ্রাফিক্স, বাংলা ভয়েস
(অথবা আপনার নিজের ভয়েস + SRT), ইংরেজি টাইটেলের নিচে (বাংলা), সাবটাইটেল, মিউজিক। ফাইনালের আগে সিনগুলো দেখিয়ে আপনার
"ঠিক আছে"-র জন্য থামে।

---

## Install in one step (give this link to any AI agent)

Paste this to your AI agent (Claude Code, Google Antigravity, Codex, Cursor, Muse or any agent that can run commands):

> Install the skill from https://github.com/Alifhosson/documentary-skill — follow the "For AI agents" section of its README,
> then run its setup and doctor, and tell me when everything is OK.

এই লাইনটা যেকোনো AI-কে দিন:

> https://github.com/Alifhosson/documentary-skill থেকে স্কিলটা ইনস্টল করো — README-র "For AI agents" অংশ মেনে।
> তারপর setup আর doctor চালাও, সব OK হলে আমাকে জানাও।

---

## For AI agents — how to install

1. **Get the files** (pick one):
   - `git clone https://github.com/Alifhosson/documentary-skill.git`
   - or download `documentary-skill.zip` from this repo and unzip it. The files are at the root of the zip
     (no extra folder inside): make a folder named `documentary-skill` and unzip into it.
2. **Put the folder where your agent loads skills**, so the path ends in `.../documentary-skill/SKILL.md`:

   | Agent | Folder |
   |---|---|
   | Claude Code | `~/.claude/skills/documentary-skill/` (Windows: `C:\Users\<name>\.claude\skills\documentary-skill\`) |
   | Google Antigravity | `~/.gemini/config/skills/documentary-skill/` (older versions: `~/.gemini/antigravity/skills/`) |
   | Any other agent | its skills folder; if it has none, keep the folder anywhere and **read `SKILL.md` before every video** |

   If a folder with this name already exists, replace it with the new one (keep nothing from the old copy).
3. **Install what it needs** (Windows, needs internet, installs only what is missing):

       powershell -ExecutionPolicy Bypass -File <folder>/setup.ps1

   It installs FFmpeg, Node.js and Python (with winget) if missing, the Python packages in `requirements.txt`,
   and the video engine (Remotion) in `template/` with `npm install`.
   Ask the user before installing programs if your rules say so.
4. **Check**:

       python -I <folder>/scripts/project.py doctor

   Every line must say OK. Fix each `MISSING` line (the line says how) and run doctor again.
5. **Start a new chat / reload skills** so the agent sees the skill, then tell the user it is ready.
   From now on, for every video: read `SKILL.md` first and follow its steps in order.

### macOS / Linux
`setup.ps1` is for Windows. On macOS / Linux install by hand, then run doctor:

    # macOS: brew install ffmpeg node python      Linux: sudo apt install ffmpeg nodejs npm python3-pip
    python3 -m pip install -r requirements.txt
    cd template && npm install && cd ..
    python3 -I scripts/project.py doctor

### Optional extras
- Thumbnail cut-outs: `python -m pip install "rembg[cpu]"` (downloads a 170 MB model the first time).
- The AI picture upscaler (`scripts/enhance.py`) and the colouriser download their small models by themselves the first time.

---

## Requirements
- Windows 10/11 (or macOS / Linux, see above), internet
- FFmpeg, Node.js 18+, Python 3.10+ (setup installs them)
- About 3 GB free disk space. No paid account or API key is needed (the Bangla voice uses free Edge TTS;
  ElevenLabs or your own recording also work).

## How to use (after install)
Talk to your AI in Bangla or English, for example:
- "১৯৫২ সালের ভাষা আন্দোলন নিয়ে ১ মিনিটের Short বানাও"
- "রাতারগুল নিয়ে ১০ মিনিটের ডকুমেন্টারি বানাও"
- "আমার ভয়েস আর SRT দিয়ে ভিডিও বানাও" (attach the mp3 + srt)

The AI will: research and check the facts → write the script (or use your voice) → collect real pictures and clips →
make storyboard pages (`board_1.jpg`, `board_2.jpg` …, every picture labelled with scene number and time) and a small
preview video → **wait for your "ঠিক আছে"** → render the final video, Shorts, thumbnail, title, description, hashtags.
To change something, write the scene number: "s03 ছবিটা বদলাও", "s05 সাল হবে ১৯৭১".

## What is inside
| Path | What |
|---|---|
| `SKILL.md` | the instructions the AI follows (start here) |
| `scripts/` | Python tools: project, media download (Wikimedia Commons, Internet Archive newsreels, Openverse, Library of Congress, news pages), voice, import your voice + SRT, colourise, AI upscale, music, boards, preview, render, final review |
| `template/` | the video engine (Remotion / React): scene types, animations, subtitles, thumbnail |
| `references/` | guides: Bangladesh sources, research, script writing, style, storyboard fields, fonts, YouTube metadata |
| `assets/` | background music, reference style boards |
| `example/` | a finished small demo project |
| `setup.ps1`, `requirements.txt` | one-time setup |
| `documentary-skill.zip` | the same skill as one file, for agents that take a zip |

## Rules the skill keeps
- the first frame already shows the story; every scene has real motion; the exported file is checked (`project.py review`) before you see it
- every number on screen is a checked fact; no AI pictures shown as real; maps and documents only about this story
- real pictures and clips only, always in colour, with sources credited; no invented facts
- your recorded words and timing are never changed
- nothing final (video, upload) before your OK on the preview
- no channel name or logo in the video unless you ask for it

## Thanks
Some working ideas (evidence table, review of the exported file, motion in every scene, more archives) were inspired by open-source skills:
EH-bitcoin/true-story-video, sketchwares/evidence-board-documentary, developer-shanawar/documentary-video-skill, Qureshitech7/doodle- (MIT).
No code was copied.
