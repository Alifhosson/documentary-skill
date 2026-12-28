"""Turn black-and-white archive photos into COLOUR photos (the channel look is colourful, never grey).

  python -I colorize.py --project <folder>            every grey picture in public/media (originals kept as *-bw.jpg)
  python -I colorize.py --file <picture.jpg>          one picture
  python -I colorize.py --video <clip.mp4>            a black-and-white clip, frame by frame (~1-2 min per 10 s clip)

Runs on the CPU with OpenCV's DNN (Zhang et al. colorization model, ~125 MB, downloaded once to ~/.cache).
Colours are a guess by the model: good for skies, skin, sea, wood, uniforms; never use it to "prove" a colour.
For a face that matters most (thumbnail hero), an online AI colouriser may look better - optional.
"""
import argparse
import urllib.request
from pathlib import Path

import cv2
import numpy as np

CACHE = Path.home() / ".cache" / "history-doc-models"
FILES = {
    "colorization_deploy_v2.prototxt": "https://raw.githubusercontent.com/richzhang/colorization/caffe/colorization/models/colorization_deploy_v2.prototxt",
    "pts_in_hull.npy": "https://raw.githubusercontent.com/richzhang/colorization/caffe/colorization/resources/pts_in_hull.npy",
    "colorization_release_v2.caffemodel": "https://huggingface.co/spaces/BilalSardar/Black-N-White-To-Color/resolve/main/colorization_release_v2.caffemodel",
}


def models():
    CACHE.mkdir(parents=True, exist_ok=True)
    for name, url in FILES.items():
        f = CACHE / name
        if not f.exists() or f.stat().st_size < 1000:
            print(f"  downloading {name} ...")
            req = urllib.request.Request(url, headers={"User-Agent": "HistoryDocumentaryMaker/1.0"})
            with urllib.request.urlopen(req, timeout=600) as r, open(f, "wb") as out:
                while chunk := r.read(1 << 20):
                    out.write(chunk)
    net = cv2.dnn.readNetFromCaffe(str(CACHE / "colorization_deploy_v2.prototxt"), str(CACHE / "colorization_release_v2.caffemodel"))
    pts = np.load(CACHE / "pts_in_hull.npy").transpose().reshape(2, 313, 1, 1)
    net.getLayer(net.getLayerId("class8_ab")).blobs = [pts.astype("float32")]
    net.getLayer(net.getLayerId("conv8_313_rh")).blobs = [np.full([1, 313], 2.606, dtype="float32")]
    return net


def is_grey(img, limit=18):
    hsv = cv2.cvtColor(cv2.resize(img, (200, 200)), cv2.COLOR_BGR2HSV)
    return float(hsv[..., 1].mean()) < limit


def colorize(net, img):
    scaled = img.astype("float32") / 255.0
    lab = cv2.cvtColor(scaled, cv2.COLOR_BGR2LAB)
    L = cv2.split(cv2.resize(lab, (224, 224)))[0] - 50
    net.setInput(cv2.dnn.blobFromImage(L))
    ab = net.forward()[0].transpose((1, 2, 0))
    ab = cv2.resize(ab, (img.shape[1], img.shape[0])) * 1.15  # a little richer
    out = np.concatenate((lab[:, :, :1], ab), axis=2)
    out = np.clip(cv2.cvtColor(out, cv2.COLOR_LAB2BGR), 0, 1)
    return (out * 255).astype("uint8")


def colorize_video(src):
    """Colour every frame of a short grey clip; keeps the original as *-bw.mp4."""
    net = models()
    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    tmp = src.with_name(src.stem + "-colour-tmp.mp4")
    writer = None
    n = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        out = colorize(net, frame)
        if writer is None:
            writer = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), fps, (out.shape[1], out.shape[0]))
        writer.write(out)
        n += 1
        if n % 50 == 0:
            print(f"  {n} frames")
    cap.release()
    writer.release()
    bw = src.with_name(src.stem + "-bw" + src.suffix)
    src.rename(bw)
    import subprocess
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-i", str(bw), "-map", "0:v", "-map", "1:a?", "-c:v", "libx264",
                    "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", str(src)], check=True)
    tmp.unlink()
    print(f"done: {src} ({n} frames)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project")
    ap.add_argument("--file")
    ap.add_argument("--video")
    ap.add_argument("--force", action="store_true", help="also colour pictures that already have some colour (sepia)")
    a = ap.parse_args()
    if a.video:
        return colorize_video(Path(a.video))
    files = [Path(a.file)] if a.file else sorted((Path(a.project) / "public" / "media").glob("*.jp*g")) + sorted((Path(a.project) / "public" / "media").glob("*.png"))
    net = None
    for f in files:
        if f.stem.endswith("-bw") or f.stem.endswith("-cut"):
            continue
        bw = f.with_name(f.stem + "-bw" + f.suffix)
        if bw.exists() and not a.force:
            if a.file:
                print(f"  {f.name}: already coloured ({bw.name} exists); --force colours it again from {bw.name}")
            continue
        img = cv2.imread(str(bw if bw.exists() else f))  # sepia/yellowed works too: only the lightness is used
        if img is None:
            continue
        if not a.force and not is_grey(img, 30 if a.file else 18):
            if a.file:
                print(f"  {f.name}: has colour already; use --force for sepia / yellowed photos")
            continue
        net = net or models()
        print(f"  colouring {f.name}")
        if not bw.exists():
            cv2.imwrite(str(bw), img)
        cv2.imwrite(str(f), colorize(net, img), [cv2.IMWRITE_JPEG_QUALITY, 93])
    print("done")


if __name__ == "__main__":
    main()
