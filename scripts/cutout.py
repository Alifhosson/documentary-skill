"""Cut a person/object out of a photo (transparent PNG) for the thumbnail hero.

  python -I cutout.py <project>/public/media/face.jpg                 -> face-cut.png next to it
  python -I cutout.py <photo> --model bria-rmbg                       best edges (977 MB model, downloaded once)

Default model "isnet-general-use" (~170 MB, downloaded once to ~/.u2net). Needs:  pip install "rembg[cpu]"
"""
import argparse
from pathlib import Path

from PIL import Image
from rembg import new_session, remove

ap = argparse.ArgumentParser()
ap.add_argument("photo")
ap.add_argument("--model", default="isnet-general-use", help="isnet-general-use | u2net_human_seg | bria-rmbg | birefnet-portrait")
a = ap.parse_args()
src = Path(a.photo)
out = src.with_name(src.stem + "-cut.png")
remove(Image.open(src).convert("RGB"), session=new_session(a.model)).save(out)
print(out)
