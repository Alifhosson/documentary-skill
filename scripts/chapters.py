"""YouTube chapters from the storyboard: every `title` scene (and the first scene) starts a chapter.

  python -I chapters.py --project <folder>
"""
import argparse
import json
import sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--project", default=".")
a = ap.parse_args()
sys.stdout.reconfigure(encoding="utf-8")
sb = json.loads((Path(a.project) / "public" / "storyboard.json").read_text(encoding="utf-8"))
t, lines = 0.0, []
for i, s in enumerate(sb["scenes"]):
    if i == 0 or s["type"] == "title":
        name = s.get("titleBn") or s.get("title") or sb["meta"].get("titleBn", "শুরু")
        if i == 0 and s["type"] != "title":
            name = "শুরু"
        lines.append(f"{int(t // 60):02d}:{int(t % 60):02d} {name}")
    t += s.get("duration", 4)
print("\n".join(lines))
if len(lines) < 3:
    print("\n(YouTube needs 3+ chapters starting at 00:00, each ≥10 s: add chapter `title` cards between the big parts.)")
