"""Use the USER'S OWN voiceover (one audio file) + its SRT, instead of the generated voice.

  python -I import_voice.py --project <p> --voice voice.mp3 --srt voice.srt
  python -I import_voice.py --project <p> --voice voice.mp3                  # no SRT: makes one with faster-whisper (check the text!)
  python -I import_voice.py --project <p> --voice voice.mp3 --srt voice.srt --target 4.5 --max 7

What it does
  1. reads the SRT cues (exact timing of every line the user spoke)
  2. groups the cues into scenes of about --target seconds (never more than --max), cutting only after a cue,
     preferably where a sentence ends (। ? !) or where the speaker pauses
  3. cuts the voice into public/vo/<id>.mp3 so the scenes play back to back = the user's recording, unchanged
  4. writes the scenes into public/storyboard.json: id, narration (= the SRT text), duration, voice,
     captions (exact SRT timing, so subtitles follow the voice word-for-word), voiceSource "user"
     Every scene starts as type "fullscreen" with no media: then choose the type and pictures for each scene.
     Existing title/end cards are kept (they get no voice). Run it BEFORE choosing pictures; re-running replaces the voiced scenes.
  5. copies the SRT to captions-bn.srt (project.py render writes it again from the final timing, title cards included)

voice_bn.py never overwrites scenes with voiceSource "user".
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path


def t2s(t):
    h, m, rest = t.replace(".", ",").split(":")
    s, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000


def read_srt(path):
    text = Path(path).read_text(encoding="utf-8-sig")
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [l.strip() for l in block.strip().splitlines() if l.strip()]
        tl = next((i for i, l in enumerate(lines) if "-->" in l), None)
        if tl is None:
            continue
        a, b = [x.strip().split(" ")[0] for x in lines[tl].split("-->")]
        words = " ".join(lines[tl + 1:])
        words = re.sub(r"<[^>]+>", "", words).strip()
        if words:
            cues.append({"start": t2s(a), "end": t2s(b), "text": words})
    return cues


def whisper_srt(voice, out):
    print("  no SRT given: transcribing with faster-whisper (Bangla). This takes a few minutes; check the text after.")
    from faster_whisper import WhisperModel
    model = WhisperModel("large-v3", device="cpu", compute_type="int8")  # small/medium are too weak for Bangla
    # decode with ffmpeg (faster-whisper's own decoder breaks with some PyAV versions)
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(voice), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    segs, _ = model.transcribe(np.frombuffer(raw, dtype=np.float32), language="bn", vad_filter=True)
    def fmt(t):
        h, r = divmod(t, 3600); m, s = divmod(r, 60)
        return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"
    lines = [f"{i}\n{fmt(s.start)} --> {fmt(s.end)}\n{s.text.strip()}\n" for i, s in enumerate(segs, 1)]
    Path(out).write_text("\n".join(lines), encoding="utf-8")
    return out


def duration(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout.strip())


def group(cues, target, mx):
    scenes, cur = [], []
    for i, c in enumerate(cues):
        cur.append(c)
        length = c["end"] - cur[0]["start"]
        nxt = cues[i + 1] if i + 1 < len(cues) else None
        sentence_end = bool(re.search(r"[।?!.]\s*$", c["text"]))
        pause = nxt is not None and nxt["start"] - c["end"] > 0.45
        if nxt is None or length >= mx or (length >= target and (sentence_end or pause)) or \
                (nxt is not None and nxt["end"] - cur[0]["start"] > mx):
            scenes.append(cur)
            cur = []
    if cur:
        scenes.append(cur)
    return scenes


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    ap.add_argument("--voice", required=True)
    ap.add_argument("--srt")
    ap.add_argument("--target", type=float, default=4.5, help="seconds per scene to aim for")
    ap.add_argument("--max", type=float, default=7.0, help="never longer than this (unless one SRT line is longer)")
    a = ap.parse_args()

    proj = Path(a.project)
    sbf = proj / "public" / "storyboard.json"
    sb = json.loads(sbf.read_text(encoding="utf-8"))
    voice = Path(a.voice)
    srt = Path(a.srt) if a.srt else Path(whisper_srt(voice, proj / "research" / "voice-whisper.srt"))
    cues = read_srt(srt)
    if not cues:
        sys.exit("the SRT has no cues")
    total = duration(voice)
    groups = group(cues, a.target, a.max)

    vo = proj / "public" / "vo"
    vo.mkdir(parents=True, exist_ok=True)
    keep_head = [s for s in sb["scenes"] if s.get("type") == "title" and not s.get("voice") and sb["scenes"].index(s) == 0]
    keep_tail = [s for s in sb["scenes"] if s.get("type") == "end"]
    old = {s["id"]: s for s in sb["scenes"]}
    scenes = []
    for k, g in enumerate(groups):
        sid = f"v{k+1:02d}"
        start = 0.0 if k == 0 else g[0]["start"]
        end = groups[k + 1][0]["start"] if k + 1 < len(groups) else total
        out = vo / f"{sid}.mp3"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{start:.3f}", "-to", f"{end:.3f}", "-i", str(voice),
                        "-c:a", "libmp3lame", "-b:a", "192k", str(out)], check=True)
        s = old.get(sid, {"id": sid, "type": "fullscreen"})  # keep pictures already chosen when re-run
        s.update({
            "id": sid,
            "narration": " ".join(c["text"] for c in g),
            "voice": f"vo/{sid}.mp3",
            "voiceSource": "user",
            "voiceOffset": 0,
            "duration": round(end - start, 3),
            "captions": [{"text": c["text"], "start": round(c["start"] - start, 3), "end": round(c["end"] - start, 3)} for c in g],
        })
        scenes.append(s)
    sb["scenes"] = keep_head + scenes + keep_tail
    sbf.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy(srt, proj / "captions-bn.srt")
    lens = [s["duration"] for s in scenes]
    print(f"{len(scenes)} voiced scenes from {len(cues)} SRT lines, {total/60:.1f} min "
          f"(scene length {min(lens):.1f}-{max(lens):.1f}s). Now choose type + media for each v.. scene.")


if __name__ == "__main__":
    main()
