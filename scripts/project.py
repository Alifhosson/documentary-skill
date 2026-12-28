"""Project helper: new project, render, check, contact sheet.

  python -I project.py doctor                           is everything installed?
  python -I project.py new <folder> --title-en "..." --title-bn "..."
  python -I project.py check  --project <folder>        every media file exists, every scene has narration/media, sources logged
  python -I project.py boards --project <folder>        one still per scene -> boards/ (LOOK at them before the full render)
  python -I project.py preview --project <folder>       REVIEW COPY for the user: low-res draft with scene numbers,
                                                        one short clip per scene (out/preview/s03.mp4) + out/preview/review.md
  python -I project.py render --project <folder> [--short]   full video -> out/, loudness -14 LUFS, captions next to it
  python -I project.py render --project <folder> --short --scenes s00,s05,s09 --name short1   a 9:16 Short of chosen scenes
  python -I project.py inspect <video or folder>        metadata + contact sheet + scene cuts of any video (reference or download)
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATE = SKILL / "template"
NPX = "npx.cmd" if sys.platform == "win32" else "npx"
NPM = "npm.cmd" if sys.platform == "win32" else "npm"


def run(cmd, cwd=None, check=True):
    print("  >", " ".join(map(str, cmd)))
    return subprocess.run(cmd, cwd=cwd, check=check)


def doctor(_):
    ok = True
    for name, cmd in [("ffmpeg", ["ffmpeg", "-version"]), ("ffprobe", ["ffprobe", "-version"]), ("node", ["node", "--version"]),
                      ("npx", [NPX, "--version"]), ("yt-dlp", ["yt-dlp", "--version"])]:
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
            print(f"  OK      {name:10} {r.stdout.splitlines()[0][:60] if r.stdout else ''}")
        except FileNotFoundError:
            ok = False
            print(f"  MISSING {name}")
    for mod in ["cv2", "scenedetect", "PIL", "edge_tts", "numpy", "requests"]:
        try:
            __import__(mod)
            print(f"  OK      python:{mod}")
        except ImportError:
            ok = False
            print(f"  MISSING python:{mod}")
    for mod in ["rembg", "faster_whisper"]:
        try:
            __import__(mod)
            print(f"  OK      optional python:{mod}")
        except ImportError:
            print(f"  -       optional python:{mod} (only for thumbnail cutouts / transcribing)")
    nm = TEMPLATE / "node_modules" / "remotion"
    print(f"  {'OK     ' if nm.exists() else 'MISSING'} template node_modules")
    ok = ok and nm.exists()
    print("\nALL GOOD" if ok else "\nRun setup.ps1 in the skill folder to install what is missing.")


def new(a):
    dst = Path(a.folder).resolve()
    if dst.exists() and any(dst.iterdir()):
        sys.exit(f"{dst} is not empty")
    shutil.copytree(TEMPLATE, dst, ignore=shutil.ignore_patterns("node_modules", "out", "boards", "media", "vo", "music"))
    for d in ["public/media", "public/vo", "public/music", "public/sfx", "research", "out", "boards"]:
        (dst / d).mkdir(parents=True, exist_ok=True)
    sb = json.loads((dst / "public" / "storyboard.json").read_text(encoding="utf-8"))
    sb["meta"]["titleEn"], sb["meta"]["titleBn"] = a.title_en, a.title_bn
    sb["scenes"] = []
    sb["music"] = {"volume": 0.16, "duck": 0.09}  # src is set by music_bed.py
    (dst / "public" / "storyboard.json").write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")
    # share the template's installed packages (fast, no second download)
    src_nm = TEMPLATE / "node_modules"
    if src_nm.exists():
        if sys.platform == "win32":
            subprocess.run(["cmd", "/c", "mklink", "/J", str(dst / "node_modules"), str(src_nm)], check=True, capture_output=True)
        else:
            (dst / "node_modules").symlink_to(src_nm, target_is_directory=True)
    else:
        run([NPM, "install", "--no-audit", "--no-fund"], cwd=dst)
    print(f"project ready: {dst}\nnext: research/ -> script -> public/storyboard.json -> fetch_media.py -> voice_bn.py")


def load(proj):
    return json.loads((Path(proj) / "public" / "storyboard.json").read_text(encoding="utf-8"))


def check(a):
    proj = Path(a.project)
    sb = load(proj)
    problems = []
    logged = set()
    src = proj / "sources.csv"
    if src.exists():
        import csv
        logged = {r["file"] for r in csv.DictReader(open(src, encoding="utf-8"))}
    for s in sb["scenes"]:
        if s["type"] not in ("title", "end") and not s.get("narration"):
            problems.append(f"{s['id']}: no narration")
        if s["type"] not in ("title", "end", "dossier", "quote") and not s.get("media"):
            problems.append(f"{s['id']}: no real picture/clip")
        for m in s.get("media", []):
            if not (proj / "public" / m["src"]).exists():
                problems.append(f"{s['id']}: missing file {m['src']}")
            elif m["src"] not in logged:
                problems.append(f"{s['id']}: {m['src']} has no row in sources.csv")
        for k in ("title",):
            if s.get(k) and not s.get("titleBn") and s["type"] not in ("newspaper",):
                problems.append(f"{s['id']}: English title without (Bangla) line")
        if s.get("narration") and not s.get("voice"):
            problems.append(f"{s['id']}: narration has no voice yet (run voice_bn.py)")
    msrc = (sb.get("music") or {}).get("src")
    if not msrc:
        problems.append("no music yet (run music_bed.py)")
    elif not (proj / "public" / msrc).exists():
        problems.append(f"music file missing: {msrc} (run music_bed.py)")
    total = sum(s.get("duration", 4) for s in sb["scenes"])
    long_scenes = [s["id"] for s in sb["scenes"] if s.get("duration", 4) > 14 and len(s.get("media", [])) < 2]
    if long_scenes:
        problems.append(f"scenes longer than 14 s with only one picture (split them or add pictures): {', '.join(long_scenes)}")
    print(f"{len(sb['scenes'])} scenes, {total/60:.1f} min")
    print("\n".join("  ! " + p for p in problems) if problems else "  everything looks complete")


def board_font(size):
    from PIL import ImageFont
    for f in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def board_pages(proj, shots, short):
    """Storyboard pages like the story-video-maker skill: white page, 10 (9:16) or 9 (16:9) pictures,
    each with  'v03  12.4s'  above it, nothing drawn on the picture itself. -> boards/board_1.jpg, board_2.jpg ..."""
    from PIL import Image, ImageDraw
    cols, rows, tw = (5, 2, 360) if short else (3, 3, 600)
    th = int(tw * 16 / 9) if short else int(tw * 9 / 16)
    lab, gap = 34, 6
    per = cols * rows
    font = board_font(24)
    for old in (proj / "boards").glob("board_*.jpg"):
        old.unlink()
    pages = []
    for p in range(0, len(shots), per):
        chunk = shots[p:p + per]
        r = (len(chunk) + cols - 1) // cols
        page = Image.new("RGB", (cols * (tw + gap) + gap, r * (th + lab + gap) + gap), "white")
        d = ImageDraw.Draw(page)
        for i, (sid, t, f) in enumerate(chunk):
            x = gap + (i % cols) * (tw + gap)
            y = gap + (i // cols) * (th + lab + gap)
            d.text((x + 4, y + 4), f"{sid}  {t:.1f}s", fill="black", font=font)
            with Image.open(f) as im:
                page.paste(im.convert("RGB").resize((tw, th), Image.LANCZOS), (x, y + lab))
        out = proj / "boards" / f"board_{len(pages) + 1}.jpg"
        page.save(out, quality=90)
        pages.append(out)
    return pages


def boards(a):
    """One still per picture of every scene (no badge, nothing extra), then storyboard pages board_1.jpg ..."""
    proj = Path(a.project)
    sb = load(proj)
    fps = sb["meta"].get("fps", 30)
    comp = "DocumentaryShort" if a.short else "Documentary"
    (proj / "boards").mkdir(exist_ok=True)
    t = 0
    shots = []
    for s in sb["scenes"]:
        d = s.get("duration", 4)
        media = s.get("media") or []
        # fullscreen shows its pictures one after another: one still for each picture
        times = [t + (k + 0.5) * d / len(media) for k in range(len(media))] if s.get("type") == "fullscreen" and len(media) > 1 else [t + d * 0.6]
        for k, tt in enumerate(times):
            name = f"boards/{s['id']}.jpg" if k == 0 else f"boards/{s['id']}-{k + 1}.jpg"
            cmd = [NPX, "remotion", "still", comp, name, f"--frame={int(tt * fps)}", "--scale=0.5", "--log=error"]
            if run(cmd, cwd=proj, check=False).returncode != 0:  # first run can time out while fonts download: try once more
                run(cmd, cwd=proj)
            shots.append((s["id"], tt, proj / name))
        t += d
    pages = board_pages(proj, shots, a.short)
    for f in [proj / "boards" / "_all.jpg"]:
        if f.exists():
            f.unlink()
    print(f"boards: {len(shots)} pictures on {len(pages)} page(s): " + ", ".join(p.name for p in pages))


def preview(a):
    """Low-res draft (half size, scene badge) + one clip per scene + a review list, for the user's approval."""
    proj = Path(a.project)
    sb = load(proj)
    comp = "DocumentaryShort" if a.short else "Documentary"
    pdir = proj / "out" / "preview"
    if pdir.exists():
        shutil.rmtree(pdir)
    pdir.mkdir(parents=True)
    draft = pdir / "_full-preview.mp4"
    (proj / "out" / "draft-props.json").write_text('{"draft": true}', encoding="utf-8")
    run([NPX, "remotion", "render", comp, str(draft.relative_to(proj)), "--codec=h264", "--crf=30", "--scale=0.5",
         "--props=out/draft-props.json", f"--concurrency={a.concurrency}", "--timeout=120000", "--log=error"], cwd=proj)
    import csv
    src = {}
    if (proj / "sources.csv").exists():
        src = {r["file"]: r for r in csv.DictReader(open(proj / "sources.csv", encoding="utf-8"))}
    lines = [f"# Review: {sb['meta'].get('titleEn','')} ({sb['meta'].get('titleBn','')})", "",
             "Watch `_full-preview.mp4` (or one clip per scene). Reply with the scene number and what to change,",
             "e.g. \"s03: wrong photo\", \"s05: say 1971 not 1970\", or \"OK\" to make the final video.", ""]
    t = 0.0
    for s in sb["scenes"]:
        d = s.get("duration", 4)
        clip = pdir / f"{s['id']}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-t", f"{d:.2f}", "-i", str(draft),
                        "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", "-c:a", "aac", "-b:a", "96k", str(clip)], check=False)
        title = " / ".join(str(x) for x in [s.get("title") or s.get("name") or s.get("headline") or s.get("year"), s.get("titleBn")] if x)
        lines.append(f"## {s['id']} · {s['type']} · {int(t//60):02d}:{int(t%60):02d} ({d:.1f}s)")
        if title:
            lines.append(f"- on screen: {title}")
        if s.get("narration"):
            lines.append(f"- voice: {s['narration']}")
        for m in s.get("media", []):
            r = src.get(m["src"], {})
            lines.append(f"- picture: {m['src']} — {r.get('licence','?')} — {r.get('page','')}")
        lines.append("")
        t += d
    (pdir / "review.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"preview ready: {pdir}  ({len(sb['scenes'])} scene clips, review.md, _full-preview.mp4)")


def srt_time(t):
    h, r = divmod(t, 3600)
    m, sec = divmod(r, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(sec):02d},{int(round((sec % 1) * 1000)) % 1000:03d}"


def write_srt(proj):
    """captions-bn.srt from the FINAL timing of the storyboard (title cards and pauses included)."""
    import re
    sb = load(proj)
    fps = sb["meta"].get("fps", 30)
    t, n, out = 0.0, 1, []
    for s in sb["scenes"]:
        d = max(1.5, s.get("duration", 4))
        off = s.get("voiceOffset", 6) / fps
        if s.get("captions"):
            for c in s["captions"]:
                out.append(f"{n}\n{srt_time(t + off + c['start'])} --> {srt_time(t + off + c['end'])}\n{c['text']}\n"); n += 1
        elif s.get("narration") and s.get("voice"):
            vd = d - off - 0.45
            parts = [p for p in re.split(r"(?<=[।?!])\s+", s["narration"]) if p.strip()]
            tot = sum(len(p) for p in parts) or 1
            st = t + off
            for p in parts:
                en = st + vd * len(p) / tot
                out.append(f"{n}\n{srt_time(st)} --> {srt_time(en)}\n{p.strip()}\n"); n += 1
                st = en
        t += d
    (Path(proj) / "captions-bn.srt").write_text("\n".join(out), encoding="utf-8")


def render(a):
    proj = Path(a.project)
    comp, name = ("DocumentaryShort", "video-9x16") if a.short else ("Documentary", "video-16x9")
    raw = f"out/{name}-raw.mp4"
    cmd = [NPX, "remotion", "render", comp, raw, "--codec=h264", "--crf=18", f"--concurrency={a.concurrency}", "--timeout=120000"]
    if a.scenes:  # e.g. a 60 s Short made of chosen scenes of the long video
        sb = load(proj)
        keep = [x.strip() for x in a.scenes.split(",")]
        sb["scenes"] = [s for s in sb["scenes"] if s["id"] in keep]
        total = sum(s.get("duration", 4) for s in sb["scenes"])
        print(f"  {len(sb['scenes'])} scenes, {total:.1f}s")
        (proj / "out" / "part-props.json").write_text(json.dumps({"storyboard": sb, "vertical": bool(a.short)}, ensure_ascii=False), encoding="utf-8")
        cmd.append("--props=out/part-props.json")
        name = name + "-" + (a.name or "part")
        raw = f"out/{name}-raw.mp4"
        cmd[4] = raw
    if run(cmd, cwd=proj, check=False).returncode != 0:
        run(cmd, cwd=proj)
    final = proj / "out" / f"{name}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-i", str(proj / raw), "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "192k", str(final)])
    (proj / raw).unlink(missing_ok=True)
    if not a.scenes:
        write_srt(proj)
        shutil.copy(proj / "captions-bn.srt", proj / "out" / ("captions-bn-9x16.srt" if a.short else "captions-bn.srt"))
    print(f"done: {final}")


def inspect(a):
    p = Path(a.path)
    files = [p] if p.is_file() else sorted([f for f in p.iterdir() if f.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv")])
    outdir = Path(a.out)
    outdir.mkdir(parents=True, exist_ok=True)
    for i, f in enumerate(files, 1):
        info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(f)], capture_output=True, text=True).stdout)
        d = float(info["format"]["duration"])
        v = next(s for s in info["streams"] if s["codec_type"] == "video")
        print(f"{i}. {f.name}\n   {d:.1f}s  {v['width']}x{v['height']}  {v['r_frame_rate']} fps  audio={'yes' if any(s['codec_type']=='audio' for s in info['streams']) else 'no'}")
        sheet = outdir / f"{i:02d}-{f.stem[:40]}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", f"fps={16/d},scale=400:-2,tile=4x4", "-frames:v", "1", str(sheet)])
        try:
            from scenedetect import detect, ContentDetector
            cuts = detect(str(f), ContentDetector(threshold=27))
            sec = lambda t: t.seconds if hasattr(t, "seconds") else t.get_seconds()
            lens = [round(sec(e) - sec(s), 1) for s, e in cuts]
            if lens:
                print(f"   {len(lens)} shots, average {sum(lens)/len(lens):.1f}s: {lens[:20]}")
        except Exception as e:  # noqa
            print("   scene detect skipped:", e)
        print(f"   contact sheet: {sheet}")


def review(a):
    """Check the EXPORTED file before showing it: it plays to the end, right size and length, no black or frozen
    stretch, no silent hole inside the voice, loudness, subtitles inside the video, and review frames to LOOK at:
    first frame, last frame, a phone-size muted opening sheet, and every scene start."""
    f = Path(a.path)
    proj = Path(a.project) if a.project else None
    probs = []
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(f)],
                                     capture_output=True, text=True).stdout or "{}")
    if "format" not in info:
        sys.exit(f"FAIL  {f} cannot be opened")
    d = float(info["format"]["duration"])
    v = next((x for x in info["streams"] if x["codec_type"] == "video"), None)
    au = next((x for x in info["streams"] if x["codec_type"] == "audio"), None)
    print(f"file   {f.name}: {d:.2f}s  {v['width']}x{v['height']}  {v['r_frame_rate']} fps  audio={'yes' if au else 'NO'}")
    if not au:
        probs.append("no sound track")
    dec = subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-f", "null", "-"], capture_output=True, text=True).stderr.strip()
    if dec:
        probs.append("decode errors: " + dec.splitlines()[0][:120])
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(f), "-vf", "blackdetect=d=0.4:pix_th=0.06,freezedetect=n=0.002:d=4",
                        "-af", "ebur128=peak=true,silencedetect=noise=-45dB:d=1.6", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    blacks = [float(x) for x in re.findall(r"black_start:([\d.]+)", r)]
    freezes = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r)]
    sil = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", r)]
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", r)
    peak = re.findall(r"Peak:\s+(-?[\d.]+)", r)
    if lufs:
        L = float(lufs[-1]); print(f"sound  loudness {L:.1f} LUFS (aim -14), peak {peak[-1] if peak else '?'} dBFS")
        if abs(L + 14) > 2:
            probs.append(f"loudness {L:.1f} LUFS, not about -14")
    if [b for b in blacks if 0.5 < b < d - 1.5]:
        probs.append("black picture at " + ", ".join(f"{b:.1f}s" for b in blacks if 0.5 < b < d - 1.5))
    if freezes:
        probs.append("picture does not move for 4 s+ at " + ", ".join(f"{x:.1f}s" for x in freezes) + " (a still is not animation)")
    inner = [x for x in sil if 1.0 < x < d - 3]
    if inner:
        probs.append("silence over 1.6 s at " + ", ".join(f"{x:.1f}s" for x in inner) + " (dead air: trim, or is a voice part missing?)")
    if proj and (proj / "public" / "storyboard.json").exists():
        sb = load(proj)
        want = sum(x.get("duration", 4) for x in sb["scenes"] if not a.scenes or x["id"] in a.scenes.split(","))
        if abs(want - d) > 0.5 and not a.scenes:
            probs.append(f"length {d:.1f}s but the storyboard is {want:.1f}s")
        srt = proj / "out" / "captions-bn.srt"
        if srt.exists():
            ends = [srt_sec(x) for x in re.findall(r"--> (\d\d:\d\d:\d\d,\d\d\d)", srt.read_text(encoding="utf-8"))]
            if ends and max(ends) > d + 0.1:
                probs.append(f"a subtitle ends at {max(ends):.1f}s, after the video ends ({d:.1f}s)")
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    for name, t in (("first", 0.05), ("last", max(0, d - 0.15))):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", str(f), "-frames:v", "1", str(out / f"{name}.jpg")])
    # the opening as a viewer scrolling on a phone sees it: small and muted, every 0.5 s of the first 6 s
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-t", "6", "-i", str(f), "-vf", "fps=2,scale=200:-2,tile=6x2", "-frames:v", "1", str(out / "opening-phone.jpg")])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-vf", f"fps={24/d:.5f},scale=300:-2,tile=6x4", "-frames:v", "1", str(out / "whole.jpg")])
    print(f"look   {out}/first.jpg, last.jpg, opening-phone.jpg (is the question clear muted, on a phone?), whole.jpg")
    if probs:
        print("FIX:")
        for p_ in probs:
            print("  ! " + p_)
    else:
        print("OK: automatic checks passed. Still LOOK at the frames, LISTEN to the voice alone, and check every number,"
              " name and date on screen against facts.md.")


def srt_sec(t):
    h, m, rest = t.split(":"); sec, ms = rest.split(",")
    return int(h) * 3600 + int(m) * 60 + int(sec) + int(ms) / 1000


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor").set_defaults(fn=doctor)
    s = sub.add_parser("new"); s.add_argument("folder"); s.add_argument("--title-en", default="Untitled"); s.add_argument("--title-bn", default=""); s.set_defaults(fn=new)
    for name, fn in (("check", check), ("boards", boards), ("preview", preview), ("render", render)):
        s = sub.add_parser(name); s.add_argument("--project", default="."); s.add_argument("--short", action="store_true")
        s.add_argument("--concurrency", type=int, default=2)
        s.add_argument("--scenes", help="render only these scene ids, e.g. s00,s04,s07 (a Short)")
        s.add_argument("--name", help="file name part for --scenes, e.g. short1"); s.set_defaults(fn=fn)
    s = sub.add_parser("inspect"); s.add_argument("path"); s.add_argument("--out", default="inspect"); s.set_defaults(fn=inspect)
    s = sub.add_parser("review"); s.add_argument("path"); s.add_argument("--project"); s.add_argument("--scenes")
    s.add_argument("--out", default="review"); s.set_defaults(fn=review)
    sys.stdout.reconfigure(encoding="utf-8")
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
