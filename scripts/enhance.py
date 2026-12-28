"""Make small / soft web pictures sharp and big enough for the video (AI upscale, Real-ESRGAN general x4v3, CPU).

  python -I enhance.py --project <p>                 every picture in public/media whose SHORT side is under --min
  python -I enhance.py --project <p> --min 1400      (default 1080; a 9:16 Short needs ~1080 wide, 16:9 needs ~1080 high)
  python -I enhance.py --file <picture.jpg>          one picture (always)

Originals are kept as  <name>-orig.<ext>  (never enhanced twice). Run it AFTER fetching and BEFORE colorize.py.
It makes detail sharper; it does not invent a different picture. Pictures under ~300 px stay soft: find a better one instead.
The model (5 MB, BSD-3) is downloaded once into ~/.cache/history-doc-models.
"""
import argparse
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

MODEL_URL = "https://huggingface.co/jonathanst29/tinier-upscale-models/resolve/main/realesr-general-x4v3.onnx"
CACHE = Path.home() / ".cache" / "history-doc-models"


def session():
    import onnxruntime as ort
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / "realesr-general-x4v3.onnx"
    if not f.exists() or f.stat().st_size < 1_000_000:
        print("  downloading the upscale model (5 MB) ...")
        req = urllib.request.Request(MODEL_URL, headers={"User-Agent": "documentary-skill/1.0"})
        f.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return ort.InferenceSession(str(f), providers=["CPUExecutionProvider"])


def upscale4(sess, bgr, tile=256, pad=12):
    """x4 in tiles so big pictures fit in memory."""
    img = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    h, w = img.shape[:2]
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    for y in range(0, h, tile):
        for x in range(0, w, tile):
            y0, x0 = max(0, y - pad), max(0, x - pad)
            y1, x1 = min(h, y + tile + pad), min(w, x + tile + pad)
            t = img[y0:y1, x0:x1].transpose(2, 0, 1)[None]
            r = sess.run(None, {"input": t})[0][0].transpose(1, 2, 0)
            ty, tx = (y - y0) * 4, (x - x0) * 4
            hh, ww = min(tile, h - y) * 4, min(tile, w - x) * 4
            out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[ty:ty + hh, tx:tx + ww]
    return cv2.cvtColor((np.clip(out, 0, 1) * 255).round().astype(np.uint8), cv2.COLOR_RGB2BGR)


def enhance(sess, f, target_short=1600):
    img = cv2.imread(str(f), cv2.IMREAD_COLOR)
    if img is None:
        return None
    h, w = img.shape[:2]
    # big pictures: shrink first so the x4 result is not huge (and faster)
    pre = min(1.0, (target_short / 4 * 1.25) / min(h, w))
    if pre < 1:
        img = cv2.resize(img, (int(w * pre), int(h * pre)), interpolation=cv2.INTER_AREA)
    up = upscale4(sess, img)
    s = target_short / min(up.shape[:2])
    if s < 1:
        up = cv2.resize(up, (int(up.shape[1] * s), int(up.shape[0] * s)), interpolation=cv2.INTER_AREA)
    blur = cv2.GaussianBlur(up, (0, 0), 1.0)
    return cv2.addWeighted(up, 1.25, blur, -0.25, 0)  # light unsharp mask


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project")
    ap.add_argument("--file")
    ap.add_argument("--min", type=int, default=1080, help="enhance pictures whose short side is smaller than this")
    ap.add_argument("--target", type=int, default=1600, help="short side after enhancing")
    a = ap.parse_args()
    if a.file:
        files = [Path(a.file)]
    else:
        m = Path(a.project) / "public" / "media"
        files = sorted(list(m.glob("*.jp*g")) + list(m.glob("*.png")) + list(m.glob("*.webp")))
    sess = None
    n = 0
    for f in files:
        if any(f.stem.endswith(x) for x in ("-orig", "-bw", "-cut")):
            continue
        orig = f.with_name(f.stem + "-orig" + f.suffix)
        if orig.exists():
            continue  # already done
        img = cv2.imread(str(f))
        if img is None:
            continue
        short = min(img.shape[:2])
        if not a.file and short >= a.min:
            continue
        if short < 300:
            print(f"  ! {f.name}: only {img.shape[1]}x{img.shape[0]} px — enhanced, but look for a bigger copy of this picture")
        sess = sess or session()
        print(f"  enhancing {f.name} ({img.shape[1]}x{img.shape[0]}) ...")
        out = enhance(sess, f, a.target)
        f.rename(orig)
        params = [cv2.IMWRITE_JPEG_QUALITY, 94] if f.suffix.lower() in (".jpg", ".jpeg") else []
        cv2.imwrite(str(f), out, params)
        print(f"    -> {out.shape[1]}x{out.shape[0]}")
        n += 1
    print(f"done: {n} picture(s) enhanced")


if __name__ == "__main__":
    main()
