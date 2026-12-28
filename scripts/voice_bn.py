"""Bangla narration for every scene of public/storyboard.json, then fit each scene to its voice.

  python -I voice_bn.py --project <folder>                       make all missing voices (free Microsoft neural voice)
  python -I voice_bn.py --project <folder> --voice female        bn-BD-NabanitaNeural instead of the male voice
  python -I voice_bn.py --project <folder> --redo s04            make scene s04 again (after changing its narration)
  python -I voice_bn.py --project <folder> --measure-only        voices came from somewhere else (vidIQ, ElevenLabs,
                                                                 the user's own recording): just measure public/vo/<id>.mp3

Writes public/vo/<scene id>.mp3, sets every scene's "duration", and writes captions-bn.srt for YouTube.
"""
import argparse
import asyncio
import json
import subprocess
from pathlib import Path

VOICES = {"male": "bn-BD-PradeepNeural", "female": "bn-BD-NabanitaNeural", "male-in": "bn-IN-BashkarNeural", "female-in": "bn-IN-TanishaaNeural"}
VOICE_DELAY = 6  # frames, same as src/Documentary.tsx
TAIL = 0.45  # seconds of air after the voice ends


def dur(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout
    return float(out.strip() or 0)


async def speak(text, voice, rate, pitch, out, tries=5):
    """The free service sometimes drops the connection: try again with a pause."""
    import edge_tts
    for i in range(tries):
        try:
            await edge_tts.Communicate(text, voice, rate=rate, pitch=pitch).save(str(out))
            if out.exists() and out.stat().st_size > 2000:
                return
        except Exception as e:  # noqa
            if i == tries - 1:
                raise
            print(f"    voice service hiccup ({type(e).__name__}), retrying in {3 * (i + 1)}s")
            await asyncio.sleep(3 * (i + 1))


def srt_time(t):
    h, r = divmod(t, 3600)
    m, s = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s):02d},{int((s % 1) * 1000):03d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--voice", default="male", help="male | female | male-in | female-in | any edge-tts voice name")
    ap.add_argument("--rate", default="-4%", help="documentary pace: a bit slower than normal")
    ap.add_argument("--pitch", default="-2Hz")
    ap.add_argument("--redo", nargs="*", default=[])
    ap.add_argument("--measure-only", action="store_true")
    a = ap.parse_args()

    proj = Path(a.project)
    sbf = proj / "public" / "storyboard.json"
    sb = json.loads(sbf.read_text(encoding="utf-8"))
    fps = sb["meta"].get("fps", 30)
    vo = proj / "public" / "vo"
    vo.mkdir(parents=True, exist_ok=True)
    voice = VOICES.get(a.voice, a.voice)

    t, srt, n = 0.0, [], 1
    for s in sb["scenes"]:
        text = (s.get("narration") or "").strip()
        f = vo / f"{s['id']}.mp3"
        if s.get("voiceSource") == "user":  # the user's own recording (import_voice.py): never touch it
            t += s.get("duration", 4)
            continue
        if text:
            if not a.measure_only and (not f.exists() or f.stat().st_size < 2000 or s["id"] in a.redo):
                print(f"  voice {s['id']} ...")
                asyncio.run(speak(text, voice, a.rate, a.pitch, f))
            if f.exists():
                d = dur(f)
                s["voice"] = f"vo/{f.name}"
                s["duration"] = round(d + VOICE_DELAY / fps + TAIL, 2)
                # SRT: split like the on-screen subtitles (by sentence)
                import re
                parts = [p for p in re.split(r"(?<=[।?!])\s+", text) if p.strip()]
                total = sum(len(p) for p in parts) or 1
                st = t + VOICE_DELAY / fps
                for p in parts:
                    en = st + d * len(p) / total
                    srt.append(f"{n}\n{srt_time(st)} --> {srt_time(en)}\n{p.strip()}\n")
                    st, n = en, n + 1
            else:
                print(f"  MISSING voice file {f}")
        s.setdefault("duration", 4)
        t += s["duration"]
    sbf.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
    (proj / "captions-bn.srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"done: {len(sb['scenes'])} scenes, total {t/60:.1f} min. captions-bn.srt written.")


if __name__ == "__main__":
    import sys as _s
    _s.stdout.reconfigure(encoding="utf-8")
    main()
