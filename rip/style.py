"""rip style: teach my-ai to write posts in YOUR voice.

  rip style --from tweets.js      your X archive (Settings > Your account > Download an archive)
  rip style --from posts.txt      any text file: one post per line, or posts split by empty lines
  rip style "one post of mine"    add a single sample
  rip style --show | --clear

The best posts (most likes in an X archive) are kept in HOME/style.md, on this computer only.
my-ai is rebuilt with them, so "write a tweet about X" comes out sounding like you.
"""

import json
import re
from pathlib import Path

from rip import modelfile, ollama, ui

HEADER = "# My posts: my-ai copies this voice (stays on this computer)\n"
DEFAULT_COUNT = 30
MIN_LEN = 25
MAX_LEN = 600
LINK_RE = re.compile(r"https?://\S+")


def add_arguments(p):
    p.add_argument("text", nargs="*", help="one post of yours to add as a sample")
    p.add_argument("--from", dest="source", metavar="FILE",
                   help="X archive tweets.js (or tweet.js), .json, or a .txt with your posts")
    p.add_argument("--count", type=int, default=DEFAULT_COUNT,
                   help="how many of your best posts to keep (default %d, max %d)" % (DEFAULT_COUNT, modelfile.MAX_STYLE_SAMPLES))
    p.add_argument("--show", action="store_true", help="show the saved samples")
    p.add_argument("--clear", action="store_true", help="delete all saved samples")


# ---------------------------------------------------------------- parsing

def _clean(text):
    t = LINK_RE.sub("", str(text or ""))
    t = t.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return modelfile.clean_fact(t)


def _usable(text):
    return MIN_LEN <= len(text) <= MAX_LEN and not text.startswith("RT @")


def _int(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def parse_archive(raw):
    """Posts from an X archive tweets.js / plain JSON list. Returns [(text, likes)], replies skipped."""
    start = raw.find("[")
    if start < 0:
        return []
    try:
        items = json.loads(raw[start:])
    except ValueError:
        return []
    out = []
    for it in items if isinstance(items, list) else []:
        tw = it.get("tweet", it) if isinstance(it, dict) else None
        if not isinstance(tw, dict):
            continue
        if tw.get("in_reply_to_status_id") or tw.get("in_reply_to_status_id_str"):
            continue
        text = _clean(tw.get("full_text") or tw.get("text"))
        if _usable(text):
            out.append((text, _int(tw.get("favorite_count")) + 2 * _int(tw.get("retweet_count"))))
    return out


def parse_text(raw):
    """Posts from plain text: split on empty lines if there are any, else one post per line."""
    raw = raw.replace("\r\n", "\n")
    chunks = re.split(r"\n\s*\n", raw) if re.search(r"\n\s*\n", raw) else raw.split("\n")
    out = []
    for c in chunks:
        c = c.strip()
        if c[:2] in ("- ", "* "):
            c = c[2:]
        text = _clean(c)
        if _usable(text):
            out.append((text, 0))
    return out


def load_posts(path):
    raw = Path(path).expanduser().read_text(encoding="utf-8", errors="replace")
    stripped = raw.lstrip()
    if stripped.startswith("window.YTD") or stripped.startswith("["):
        return parse_archive(raw)
    return parse_text(raw)


def best(posts, count):
    """Top posts by score, no duplicates, original order kept for ties."""
    seen, out = set(), []
    for text, _ in sorted(posts, key=lambda p: -p[1]):
        key = text.lower()
        if key not in seen:
            seen.add(key)
            out.append(text)
        if len(out) >= count:
            break
    return out


# ---------------------------------------------------------------- storage

def save(samples):
    path = modelfile.style_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    modelfile.write_private(path, HEADER + "".join("- %s\n" % s for s in samples))


def _rebuild(js):
    res = modelfile.rebuild_my_ai()
    if not js:
        if res is True:
            ui.ok("my-ai was rebuilt. Try: ollama run my-ai \"write a tweet about local AI\"")
        elif res is False:
            ui.warn("Could not rebuild my-ai. Samples are saved and apply next time it is built.")
        else:
            ui.info("Samples apply when my-ai is installed.")
    return res


def cmd(args, hw, models):
    js = ollama.is_json(args)
    count = max(1, min(int(getattr(args, "count", DEFAULT_COUNT) or DEFAULT_COUNT), modelfile.MAX_STYLE_SAMPLES))
    source = getattr(args, "source", None)
    text = ollama.as_text(ollama.opt(args, "text"))

    if getattr(args, "clear", False):
        path = modelfile.style_path()
        had = path.exists()
        if had:
            path.unlink()
        rebuilt = _rebuild(js) if had else None
        if js:
            ui.print_json({"ok": True, "cleared": had, "rebuilt": rebuilt})
        else:
            ui.ok("Style samples cleared." if had else "No samples saved.")
        return 0

    if source:
        try:
            posts = load_posts(source)
        except OSError as e:
            return ollama.fail(js, "Cannot read %s: %s" % (source, e), 2)
        picked = best(posts, count)
        if not picked:
            return ollama.fail(js, "No usable posts found in %s (replies, retweets and very short posts are skipped)." % source, 2)
        save(picked)
        if not js:
            ui.ok("Learned your voice from %d of %d posts." % (len(picked), len(posts)))
        rebuilt = _rebuild(js)
        if js:
            ui.print_json({"ok": True, "found": len(posts), "kept": len(picked), "rebuilt": rebuilt,
                           "path": str(modelfile.style_path())})
        return 0

    if text:
        sample = _clean(text)
        if not sample:
            return ollama.fail(js, "Empty post, nothing saved.", 2)
        current = modelfile.read_style()
        save(([sample] + [s for s in current if s.lower() != sample.lower()])[:modelfile.MAX_STYLE_SAMPLES])
        if not js:
            ui.ok("Added a sample of your voice.")
        rebuilt = _rebuild(js)
        if js:
            ui.print_json({"ok": True, "added": sample, "rebuilt": rebuilt})
        return 0

    samples = modelfile.read_style()
    if js:
        ui.print_json({"ok": True, "samples": samples, "path": str(modelfile.style_path())})
        return 0
    if samples:
        ui.box("Your voice (%d posts)" % len(samples), ["- " + s for s in samples])
    else:
        ui.info("No samples yet. Feed it your X archive: rip style --from tweets.js")
    return 0
