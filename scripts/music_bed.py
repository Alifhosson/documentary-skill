"""Make one seamless music bed exactly as long as the video (loops joined with 3 s crossfades, fade in/out).

  python -I music_bed.py --project <folder> [--music <mp3>]

Default music is the skill's assets/music/Mystery_Documentary_Background_Music.mp3.
Writes public/music/bed.mp3 and sets storyboard.json "music". Volume/ducking is done in the video itself
(see "music" in storyboard.json: volume = level with no voice, duck = level under the voice).
"""
import argparse
import json
import subprocess
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout.strip())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--music", default=str(SKILL / "assets" / "music" / "Mystery_Documentary_Background_Music.mp3"))
    ap.add_argument("--xfade", type=float, default=3.0)
    a = ap.parse_args()
    proj = Path(a.project)
    sbf = proj / "public" / "storyboard.json"
    sb = json.loads(sbf.read_text(encoding="utf-8"))
    total = sum(s.get("duration", 4) for s in sb["scenes"]) + 1
    md = dur(a.music)
    loops = max(1, int(total // (md - a.xfade)) + 1)
    out = proj / "public" / "music" / "bed.mp3"
    out.parent.mkdir(parents=True, exist_ok=True)
    inputs = sum([["-i", a.music] for _ in range(loops)], [])
    if loops == 1:
        flt = "[0:a]anull[m]"
    else:
        chain, prev = [], "[0:a]"
        for i in range(1, loops):
            lab = f"[x{i}]" if i < loops - 1 else "[m]"
            chain.append(f"{prev}[{i}:a]acrossfade=d={a.xfade}:c1=tri:c2=tri{lab}")
            prev = lab
        flt = ";".join(chain)
    flt += f";[m]atrim=0:{total:.2f},afade=t=in:d=2.5,afade=t=out:st={max(0,total-5):.2f}:d=5[o]"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", flt, "-map", "[o]", "-b:a", "192k", str(out)], check=True)
    m = sb.get("music", {})
    m.update({"src": "music/bed.mp3", "fadeIn": 0.1, "fadeOut": 0.1})
    m.setdefault("volume", 0.16)  # ~16 % where nobody speaks (direction: 15-22 %)
    m.setdefault("duck", 0.09)  # ~9 % under the voice (direction: 6-12 %)
    sb["music"] = m
    sbf.write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"music bed {total:.1f}s from {loops} loop(s): {out}")


if __name__ == "__main__":
    import sys as _s
    _s.stdout.reconfigure(encoding="utf-8")
    main()
