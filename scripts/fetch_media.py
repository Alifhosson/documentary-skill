"""Collect REAL pictures and clips for a documentary, and write down where each one came from.

Every file lands in <project>/public/media/ and gets one row in <project>/sources.csv
(file, kind, source page, author, licence, note). Never put a picture in the video without its row.

Commands
  commons  "<search words>" --n 6 --prefix s03       Wikimedia Commons, free licences only (best first stop)
  commons-cat "Category:Bengali Language Movement" --n 8 --prefix s03   every free picture in a Commons category
  archive  "<search words>" --n 3 --prefix s03 [--video --start 00:00:10 --end 00:00:18]
                                                    Internet Archive: old newsreels, films, scans (public domain / free only)
  openverse "<search words>" --n 5 --prefix s03     Openverse: millions of CC / public-domain photos from many sites
  loc      "<search words>" --n 6 --prefix s03       Library of Congress photos (may refuse automatic search: then use the browser + `url`)
  pexels   "<search words>" --n 4 --video            Pexels stock b-roll (needs PEXELS_API_KEY, free)
  url      <direct image/video url> --name s04-ship --page <article url> --licence "..." --author "..."
  clip     <youtube/news video url> --start 00:01:10 --end 00:01:18 --name s07-crowd
  page     <article url> --prefix s05                every big image on a news/history page (og:image + <img>)

Run with:  python -I fetch_media.py <command> ... --project <project folder>
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

UA = "HistoryDocumentaryMaker/1.0 (educational video research)"
# never AI pictures: anything whose title / tags / description says it was generated is skipped
AI_WORDS = re.compile(r"(\bai[- ]generated\b|\bai art\b|midjourney|stable diffusion|dall[-· ]?e|\bsdxl\b|leonardo\.ai|firefly|generative ai|\bai image\b|text-to-image)", re.I)


def ai_made(*texts):
    return bool(AI_WORDS.search(" ".join(str(t) for t in texts if t)))


FREE = re.compile(r"(public domain|^pd|cc0|cc[- ]by|cc[- ]by[- ]sa|attribution|no restrictions|gfdl)", re.I)


def get(url, binary=False, headers=None, tries=7):
    """Download with polite retries (Wikimedia answers 429 / 'too busy' when asked too fast)."""
    import time
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            if not binary:
                text = data.decode("utf-8", "replace")
                if '"cirrussearch-too-busy-error"' in text or '"ratelimited"' in text:
                    raise RuntimeError("search busy")
                return text
            time.sleep(0.8)  # be gentle with free archives
            return data
        except Exception as e:  # noqa
            code = getattr(e, "code", None)
            if i == tries - 1 or code in (403, 404):
                raise
            wait = 4 * (2 ** i)
            print(f"  ({e}; waiting {wait}s and trying again)")
            time.sleep(wait)


def media_dir(project):
    d = Path(project) / "public" / "media"
    d.mkdir(parents=True, exist_ok=True)
    return d


def log(project, row):
    f = Path(project) / "sources.csv"
    new = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "kind", "page", "author", "licence", "note"])
        if new:
            w.writeheader()
        w.writerow({k: row.get(k, "") for k in w.fieldnames})
    print(f"  saved {row['file']}  [{row.get('licence','?')}]")


def safe(s):
    return re.sub(r"[^A-Za-z0-9._-]+", "-", s)[:60].strip("-")


def ext_of(url, default=".jpg"):
    e = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower()
    return e if e in (".jpg", ".jpeg", ".png", ".webp", ".mp4", ".webm", ".gif", ".tif", ".tiff") else default


def pick_url(ii):
    """The ORIGINAL file (best quality) unless it is very big; then Wikimedia's 1280 px thumbnail."""
    if ii.get("url") and ii.get("size", 0) <= 25_000_000:
        return ii["url"]
    return ii.get("thumburl") or ii.get("url")


def shrink_big(out, longest=3000):
    """keep files light: very large originals are scaled down to 3000 px (still sharp in 4K)."""
    try:
        from PIL import Image
        with Image.open(out) as im:
            if max(im.size) <= longest or out.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                return
            im = im.convert("RGB") if out.suffix.lower() in (".jpg", ".jpeg") else im
            im.thumbnail((longest, longest), Image.LANCZOS)
            im.save(out, quality=93) if out.suffix.lower() in (".jpg", ".jpeg") else im.save(out)
    except Exception as e:  # noqa
        print(f"  (could not shrink {out.name}: {e})")


def save_bytes(project, name, url, data):
    out = media_dir(project) / (safe(name) + ext_of(url))
    out.write_bytes(data)
    shrink_big(out)
    if out.suffix in (".webp", ".gif", ".tif", ".tiff"):
        jpg = out.with_suffix(".jpg")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(out), "-frames:v", "1", "-q:v", "2", str(jpg)], check=False)
        if jpg.exists():
            out.unlink()
            out = jpg
    return out


# ---------------- Wikimedia Commons ----------------
def commons(a):
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": a.query + " filetype:bitmap", "gsrlimit": max(10, a.n * 4),
        "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1280,
    })
    res = json.loads(get(api))
    if "error" in res:
        sys.exit(f"  Commons error: {res['error'].get('info')}")
    pages = res.get("query", {}).get("pages", {})
    got = 0
    for p in sorted(pages.values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", ""))
        if not FREE.search(lic):
            continue
        if ii.get("width", 0) < 800:
            continue
        if ai_made(p.get("title"), md.get("ImageDescription", {}).get("value", ""), md.get("Categories", {}).get("value", "")):
            continue
        url = pick_url(ii)
        author = re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()[:120]
        name = f"{a.prefix}-{got+1:02d}-{safe(os.path.splitext(p['title'].replace('File:', ''))[0])[:40]}"
        out = save_bytes(a.project, name, url, get(url, binary=True))
        log(a.project, {"file": f"media/{out.name}", "kind": "image", "page": ii.get("descriptionurl", ""),
                        "author": author, "licence": lic, "note": p["title"]})
        got += 1
        if got >= a.n:
            break
    if not got:
        print("  nothing free found - try other words (English names work best), or `loc`, or `page`.")


# ---------------- a whole Commons category (best for Bangladesh topics) ----------------
def commons_cat(a):
    cat = a.query if a.query.startswith("Category:") else "Category:" + a.query
    api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query", "format": "json", "generator": "categorymembers", "gcmtitle": cat, "gcmtype": "file",
        "gcmlimit": max(10, a.n * 3), "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 1280,
    })
    res = json.loads(get(api))
    pages = res.get("query", {}).get("pages", {})
    if not pages:
        sys.exit(f"  no files in {cat} (check the exact category name on commons.wikimedia.org; sub-categories are not searched)")
    got = 0
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = re.sub("<[^>]+>", "", md.get("LicenseShortName", {}).get("value", ""))
        if not FREE.search(lic) or ii.get("width", 0) < 800 or not re.search(r"\.(jpe?g|png|tiff?)$", p["title"], re.I):
            continue
        url = pick_url(ii)
        name = f"{a.prefix}-{got+1:02d}-{safe(os.path.splitext(p['title'].replace('File:', ''))[0])[:40]}"
        out = save_bytes(a.project, name, url, get(url, binary=True))
        log(a.project, {"file": f"media/{out.name}", "kind": "image", "page": ii.get("descriptionurl", ""),
                        "author": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()[:120], "licence": lic, "note": p["title"]})
        got += 1
        if got >= a.n:
            break
    print(f"  {got} pictures from {cat}")


# ---------------- Library of Congress ----------------
def loc(a):
    url = "https://www.loc.gov/photos/?" + urllib.parse.urlencode({"q": a.query, "fo": "json", "c": a.n * 3})
    try:
        res = json.loads(get(url)).get("results", [])
    except Exception as e:  # noqa
        sys.exit(f"  loc.gov refused the automatic search ({e}). Open https://www.loc.gov/photos/ in the browser, search there,\n"
                 "  and save a picture with:  fetch_media.py url <image url> --name ... --page <item page> --licence \"<rights text>\"")
    got = 0
    for r in res:
        imgs = [u for u in r.get("image_url", []) if u.endswith(".jpg")]
        if not imgs:
            continue
        big = imgs[-1].split("#")[0]
        rights = "; ".join(r.get("rights_advisory", []) if isinstance(r.get("rights_advisory"), list) else [str(r.get("rights_advisory", ""))])
        name = f"{a.prefix}-loc-{got+1:02d}-{safe(r.get('title',''))[:30]}"
        try:
            out = save_bytes(a.project, name, big, get(big, binary=True))
        except Exception as e:  # noqa
            print("  skip", e)
            continue
        log(a.project, {"file": f"media/{out.name}", "kind": "image", "page": r.get("url", ""), "author": "Library of Congress",
                        "licence": rights or "check page", "note": r.get("title", "")[:100]})
        got += 1
        if got >= a.n:
            break


# ---------------- Internet Archive (newsreels, old films, scanned photos) ----------------
IA_FREE = re.compile(r"(publicdomain|public domain|creativecommons\.org/licenses/by(-sa)?/|no known copyright)", re.I)  # never -nc / -nd


def archive(a):
    mt = "movies" if a.video else "image"
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": f"({a.query}) AND mediatype:{mt}", "fl[]": ["identifier", "title", "licenseurl", "rights", "creator", "year"],
         "rows": a.n * 6, "output": "json"}, doseq=True)
    docs = json.loads(get(url)).get("response", {}).get("docs", [])
    got = 0
    for d in docs:
        lic = " ".join(str(d.get(k, "")) for k in ("licenseurl", "rights"))
        if not IA_FREE.search(lic) or ai_made(d.get("title")):
            continue
        ident = d["identifier"]
        files = json.loads(get(f"https://archive.org/metadata/{ident}")).get("files", [])
        if a.video:
            vids = [f for f in files if f.get("name", "").lower().endswith(".mp4")]
            vids.sort(key=lambda f: int(f.get("size", 0) or 0))
            vids = [f for f in vids if int(f.get("size", 0) or 0) > 200_000]
            if not vids:
                continue
            f = vids[len(vids) // 2] if len(vids) > 2 else vids[-1]  # a middle-size copy: sharp enough, not huge
            src = f"https://archive.org/download/{ident}/{urllib.parse.quote(f['name'])}"
            out = media_dir(a.project) / f"{a.prefix}-ia-{got+1:02d}-{safe(d.get('title', ident))[:30]}.mp4"
            cut = (["-ss", a.start] if a.start else []) + (["-to", a.end] if a.end else ["-t", "12"])
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", *cut, "-i", src, "-an", "-c:v", "libx264", "-crf", "18", "-preset", "fast", str(out)])
            if r.returncode or not out.exists():
                continue
            kind = "video"
        else:
            imgs = [f for f in files if f.get("name", "").lower().endswith((".jpg", ".jpeg", ".png")) and "thumb" not in f.get("name", "").lower()]
            imgs.sort(key=lambda f: -int(f.get("size", 0) or 0))
            if not imgs:
                continue
            src = f"https://archive.org/download/{ident}/{urllib.parse.quote(imgs[0]['name'])}"
            out = save_bytes(a.project, f"{a.prefix}-ia-{got+1:02d}-{safe(d.get('title', ident))[:30]}", src, get(src, binary=True))
            kind = "image"
        log(a.project, {"file": f"media/{out.name}", "kind": kind, "page": f"https://archive.org/details/{ident}",
                        "author": str(d.get("creator", ""))[:100], "licence": lic.strip()[:120], "note": f"{d.get('title', '')} {d.get('year', '')}"[:100]})
        print(f"  saved media/{out.name}  [{lic.strip()[:40]}]")
        got += 1
        if got >= a.n:
            break
    if not got:
        print("  nothing free found on archive.org - try English words, an old place name, or 'newsreel'.")


# ---------------- Openverse (CC photos from Flickr, museums, many sites) ----------------
def openverse(a):
    url = "https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(
        {"q": a.query, "page_size": min(50, a.n * 5), "license": "cc0,pdm,by,by-sa", "mature": "false"})
    res = json.loads(get(url)).get("results", [])
    got = 0
    for r in res:
        if (r.get("width") or 0) < 800 or ai_made(r.get("title"), " ".join(t.get("name", "") for t in r.get("tags") or [])):
            continue
        try:
            out = save_bytes(a.project, f"{a.prefix}-ov-{got+1:02d}-{safe(r.get('title') or 'photo')[:30]}", r["url"], get(r["url"], binary=True))
        except Exception as e:  # noqa
            print("  skip", e)
            continue
        lic = f"CC {r.get('license', '').upper()} {r.get('license_version', '')}".replace("CC PDM", "Public Domain Mark").replace("CC CC0", "CC0")
        log(a.project, {"file": f"media/{out.name}", "kind": "image", "page": r.get("foreign_landing_url", ""),
                        "author": (r.get("creator") or "")[:100], "licence": lic.strip(), "note": (r.get("title") or "")[:100]})
        print(f"  saved media/{out.name}  [{lic.strip()}]")
        got += 1
        if got >= a.n:
            break
    if not got:
        print("  nothing found on Openverse - try other words.")


# ---------------- Pexels (stock b-roll: money, crowds, cities, nature) ----------------
def pexels(a):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        sys.exit("Set PEXELS_API_KEY first (free at pexels.com/api). Or use commons/loc/page.")
    if a.video:
        url = "https://api.pexels.com/videos/search?" + urllib.parse.urlencode({"query": a.query, "per_page": a.n, "orientation": "landscape"})
        for i, v in enumerate(json.loads(get(url, headers={"Authorization": key})).get("videos", [])):
            files = sorted([f for f in v["video_files"] if f.get("width") and f["width"] <= 1920], key=lambda f: -f["width"])
            if not files:
                continue
            out = save_bytes(a.project, f"{a.prefix}-pexels-{i+1:02d}", files[0]["link"] + "#.mp4", get(files[0]["link"], binary=True))
            if out.suffix != ".mp4":
                out = out.rename(out.with_suffix(".mp4"))
            log(a.project, {"file": f"media/{out.name}", "kind": "video", "page": v["url"], "author": v["user"]["name"], "licence": "Pexels License"})
    else:
        url = "https://api.pexels.com/v1/search?" + urllib.parse.urlencode({"query": a.query, "per_page": a.n})
        for i, p in enumerate(json.loads(get(url, headers={"Authorization": key})).get("photos", [])):
            src = p["src"]["large2x"]
            out = save_bytes(a.project, f"{a.prefix}-pexels-{i+1:02d}", src, get(src, binary=True))
            log(a.project, {"file": f"media/{out.name}", "kind": "image", "page": p["url"], "author": p["photographer"], "licence": "Pexels License"})


# ---------------- one direct url ----------------
def url_cmd(a):
    data = get(a.url, binary=True)
    out = save_bytes(a.project, a.name, a.url, data)
    log(a.project, {"file": f"media/{out.name}", "kind": "video" if out.suffix in (".mp4", ".webm") else "image",
                    "page": a.page or a.url, "author": a.author, "licence": a.licence or "unknown - check before upload", "note": a.note})


# ---------------- a short clip of an online video ----------------
def clip(a):
    out = media_dir(a.project) / f"{safe(a.name)}.mp4"
    cmd = ["yt-dlp", "-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[height<=1080]/b", "--merge-output-format", "mp4",
           "--no-playlist", "-o", str(out), "--force-overwrites"]
    if a.start and a.end:
        cmd += ["--download-sections", f"*{a.start}-{a.end}", "--force-keyframes-at-cuts"]
    cmd.append(a.url)
    subprocess.run(cmd, check=True)
    fix_bars(out)
    info = subprocess.run(["yt-dlp", "--print", "%(uploader)s|%(license)s|%(title)s|%(webpage_url)s", "--skip-download", a.url], capture_output=True, text=True).stdout.strip().split("|")
    log(a.project, {"file": f"media/{out.name}", "kind": "video", "page": info[3] if len(info) > 3 else a.url, "author": info[0] if info else "",
                    "licence": (info[1] if len(info) > 1 and info[1] != "NA" else "unknown - short excerpt, credit on screen"),
                    "note": f"{a.start}-{a.end} {info[2] if len(info) > 2 else ''}"})


def fix_bars(f):
    """Old newsreels on YouTube often have black bars burned in: crop them and fill 16:9 (blurred sides)."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", "1", "-t", "5", "-i", str(f), "-vf", "cropdetect=limit=0.15:round=2:reset=0", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    crops = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", r)
    if not crops:
        return
    w, h, x, y = map(int, crops[-1])
    probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", str(f)],
                           capture_output=True, text=True).stdout.strip().split(",")
    W, H = int(probe[0]), int(probe[1])
    if w >= W - 8 and h >= H - 8:
        return
    tmp = f.with_name(f.stem + "-fix.mp4")
    vf = (f"crop={w}:{h}:{x}:{y},split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30[bg];"
          f"[b]scale=1920:1080:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f), "-filter_complex", vf, "-c:v", "libx264", "-crf", "18", "-c:a", "copy", str(tmp)], check=True)
    tmp.replace(f)
    print(f"  removed black bars ({W}x{H} -> crop {w}x{h}), filled to 16:9")


# ---------------- every big picture on an article page ----------------
class ImgParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.found = []

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "meta" and d.get("property") in ("og:image", "twitter:image") and d.get("content"):
            self.found.insert(0, d["content"])
        if tag == "img":
            for k in ("data-src", "src", "data-original"):
                if d.get(k) and not d[k].startswith("data:"):
                    self.found.append(d[k])
                    break


def page(a):
    html = get(a.url)
    p = ImgParser()
    p.feed(html)
    seen, got = set(), 0
    for u in p.found:
        u = urllib.parse.urljoin(a.url, u)
        if u in seen or re.search(r"(logo|icon|sprite|avatar|ads?[/_-]|pixel|\.svg)", u, re.I):
            continue
        seen.add(u)
        try:
            data = get(u, binary=True)
        except Exception:
            continue
        if len(data) < 40_000:  # skip tiny pictures
            continue
        out = save_bytes(a.project, f"{a.prefix}-page-{got+1:02d}", u, data)
        log(a.project, {"file": f"media/{out.name}", "kind": "image", "page": a.url, "author": urllib.parse.urlparse(a.url).netloc,
                        "licence": "news/editorial - credit on screen, check before monetising", "note": u[:150]})
        got += 1
        if got >= a.n:
            break
    if not got:
        print("  no usable picture on that page (it may load pictures with JavaScript - open it in the browser instead).")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", default=".")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name, fn in (("commons", commons), ("commons-cat", commons_cat), ("loc", loc), ("pexels", pexels),
                     ("archive", archive), ("openverse", openverse)):
        s = sub.add_parser(name)
        s.add_argument("query")
        s.add_argument("--n", type=int, default=5)
        s.add_argument("--prefix", default="img")
        s.add_argument("--video", action="store_true")
        s.add_argument("--start"); s.add_argument("--end")
        s.set_defaults(fn=fn)
    s = sub.add_parser("url")
    s.add_argument("url"); s.add_argument("--name", required=True); s.add_argument("--page", default="")
    s.add_argument("--author", default=""); s.add_argument("--licence", default=""); s.add_argument("--note", default="")
    s.set_defaults(fn=url_cmd)
    s = sub.add_parser("clip")
    s.add_argument("url"); s.add_argument("--name", required=True); s.add_argument("--start"); s.add_argument("--end")
    s.set_defaults(fn=clip)
    s = sub.add_parser("page")
    s.add_argument("url"); s.add_argument("--n", type=int, default=4); s.add_argument("--prefix", default="page")
    s.set_defaults(fn=page)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    import sys as _s
    _s.stdout.reconfigure(encoding="utf-8")
    main()
