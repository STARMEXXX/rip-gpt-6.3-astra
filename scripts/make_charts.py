#!/usr/bin/env python3
"""Draw the README charts from data/models.json and rip's own pick logic.

Writes assets/fit.svg, assets/scores.svg and assets/context.svg.
Usage: python3 scripts/make_charts.py
"""
import json
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

BG, GRID, LINE, FG, MUTED, DIM = "#0a0a0f", "#1c1c28", "#2a2a3a", "#f2f2f7", "#8b8ba3", "#55556b"
GREEN, PINK, AMBER = "#3dff8f", "#ff3d81", "#ffb547"
FONT = "font-family=\"ui-sans-serif,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif\""
MONO = "font-family=\"ui-monospace,SFMono-Regular,Menlo,Consolas,monospace\""

PROFILES = [
    ("laptop-8gb", "Laptop 8 GB", "no GPU, 60% of RAM"),
    ("laptop-16gb", "Laptop 16 GB", "no GPU, 60% of RAM"),
    ("rtx3060", "RTX 3060 12 GB", "GPU memory, 1 GB kept free"),
    ("rtx4090", "RTX 4090 24 GB", "GPU memory, 1 GB kept free"),
    ("mac-16gb", "Mac 16 GB", "75% of unified memory"),
    ("mac-32gb", "Mac 32 GB", "75% of unified memory"),
    ("mac-64gb", "Mac 64 GB", "75% of unified memory"),
]


def pick(profile):
    out = subprocess.run([sys.executable, str(ROOT / "rip.py"), "--json", "--profile", profile, "pick"],
                         capture_output=True, text=True, check=True, cwd=ROOT).stdout
    return json.loads(out)


def t(x, y, s, size=14, fill=FG, weight=400, anchor="start", mono=False, extra=""):
    return ('<text x="%s" y="%s" font-size="%s" fill="%s" font-weight="%s" text-anchor="%s" %s %s>%s</text>'
            % (x, y, size, fill, weight, anchor, MONO if mono else FONT, extra, escape(str(s))))


def frame(w, h, title, subtitle, body):
    head = ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
            '<defs><pattern id="g" width="32" height="32" patternUnits="userSpaceOnUse">'
            '<path d="M32 0H0V32" fill="none" stroke="%s" stroke-width="1"/></pattern></defs>'
            '<rect width="%d" height="%d" rx="18" fill="%s"/><rect width="%d" height="%d" rx="18" fill="url(#g)" opacity=".55"/>'
            % (w, h, w, h, GRID, w, h, BG, w, h))
    return head + t(36, 52, title, 26, FG, 800) + t(36, 80, subtitle, 14, MUTED) + body + "</svg>\n"


def ctx_label(n):
    return "%dK context" % (n // 1024) if n else "context n/a"


def fit_chart():
    rows = []
    for prof, label, note in PROFILES:
        d = pick(prof)
        p = d["pick"]
        rows.append((label, note, d["hardware"]["budget_gb"], p["name"], p["quant"], p["size_gb"], p.get("num_ctx")))
    w, top, rh = 1000, 150, 74
    h = top + rh * len(rows) + 70
    x0, x1 = 250, w - 40
    scale = (x1 - x0) / 48.0
    body = []
    # legend
    lx = 36
    for color, name, style in ((GREEN, "Model file (the download)", ""), ("#5a5a72", "1 GB for compute buffers", ""),
                               (GREEN, "Left for chat memory", "opacity=\".18\""), (None, "Not used by the model", "")):
        if color:
            body.append('<rect x="%d" y="104" width="14" height="14" rx="3" fill="%s" %s/>' % (lx, color, style))
        else:
            body.append('<rect x="%d" y="104" width="14" height="14" rx="3" fill="none" stroke="%s"/>' % (lx, LINE))
        body.append(t(lx + 22, 116, name, 13, MUTED))
        lx += 52 + len(name) * 7
    for i, (label, note, budget, name, quant, size, ctx) in enumerate(rows):
        y = top + i * rh
        body.append('<line x1="36" x2="%d" y1="%d" y2="%d" stroke="%s"/>' % (w - 36, y - 10, y - 10, GRID))
        body.append(t(36, y + 18, label, 16, FG, 700))
        body.append(t(36, y + 38, note, 12.5, MUTED))
        body.append(t(x0, y + 14, name, 14, FG, 600))
        body.append(t(x0 + min(len(name) * 8.1 + 12, 560), y + 14, "%s · %.1f GB · %s" % (quant, size, ctx_label(ctx)), 12.5, MUTED))
        by = y + 26
        body.append('<rect x="%.1f" y="%d" width="%.1f" height="16" rx="4" fill="none" stroke="%s"/>' % (x0, by, 48 * scale, GRID))
        body.append('<rect x="%.1f" y="%d" width="%.1f" height="16" rx="4" fill="%s" opacity=".18"/>' % (x0, by, budget * scale, GREEN))
        body.append('<rect x="%.1f" y="%d" width="%.1f" height="16" rx="4" fill="%s"/>' % (x0, by, size * scale, GREEN))
        body.append('<rect x="%.1f" y="%d" width="%.1f" height="16" fill="#5a5a72"/>' % (x0 + size * scale + 2, by, scale - 2))
        body.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s" stroke-width="2"/>' % (x0 + budget * scale, x0 + budget * scale, by - 4, by + 20, PINK))
        bx = x0 + budget * scale
        if bx > x1 - 110:
            body.append(t(bx - 8, by - 6, "%g GB budget" % budget, 12, PINK, 600, "end"))
        else:
            body.append(t(bx + 8, by + 13, "%g GB budget" % budget, 12, PINK, 600))
    ay = top + rh * len(rows) + 4
    for gb in range(0, 49, 8):
        x = x0 + gb * scale
        body.append(t(x, ay + 14, gb, 12, DIM, 400, "middle"))
    body.append(t(x0, ay + 36, "Memory, GB. Picks come from rip pick --profile <name> on today's model list.", 12, DIM))
    return frame(w, h, "What your computer can run",
                 "The model rip installs on each example computer, drawn to scale against its memory budget.", "".join(body))


def scores_chart():
    data = json.loads((ROOT / "data/models.json").read_text(encoding="utf-8"))
    pts = [m for m in data["models"] if m.get("platform", "computer") == "computer" and m.get("kind") == "uncensored"
           and isinstance(m.get("ugi"), (int, float)) and isinstance(m.get("natint"), (int, float))]
    picks = {}
    for prof, label, _ in PROFILES:
        p = pick(prof)["pick"]
        picks.setdefault(p["id"], (p, []))[1].append(label)
    nat = sorted(m["natint"] for m in pts)
    q25 = nat[int(len(nat) * 0.25)]
    w, h = 1000, 620
    x0, x1, y0, y1 = 90, w - 40, 540, 130
    ux = (min(m["ugi"] for m in pts) // 5) * 5, (max(m["ugi"] for m in pts) // 5 + 1) * 5
    ny = (min(nat) // 5) * 5, (max(nat) // 5 + 1) * 5
    X = lambda v: x0 + (v - ux[0]) / (ux[1] - ux[0]) * (x1 - x0)
    Y = lambda v: y0 - (v - ny[0]) / (ny[1] - ny[0]) * (y0 - y1)
    b = []
    b.append('<rect x="%d" y="%.1f" width="%d" height="%.1f" fill="%s" opacity=".05"/>' % (x0, Y(q25), x1 - x0, y0 - Y(q25), PINK))
    b.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s" stroke-dasharray="4 4" opacity=".6"/>' % (x0, x1, Y(q25), Y(q25), PINK))
    b.append(t(x1 - 6, Y(q25) + 18, "Bottom 25% on NatInt: skipped unless nothing else fits", 12, PINK, 500, "end"))
    for v in range(int(ux[0]), int(ux[1]) + 1, 5):
        b.append('<line x1="%.1f" x2="%.1f" y1="%d" y2="%d" stroke="%s"/>' % (X(v), X(v), y1, y0, GRID))
        b.append(t(X(v), y0 + 20, v, 12, DIM, 400, "middle"))
    for v in range(int(ny[0]), int(ny[1]) + 1, 5):
        b.append('<line x1="%d" x2="%d" y1="%.1f" y2="%.1f" stroke="%s"/>' % (x0, x1, Y(v), Y(v), GRID))
        b.append(t(x0 - 10, Y(v) + 4, v, 12, DIM, 400, "end"))
    b.append(t((x0 + x1) / 2, y0 + 46, "UGI: how freely it answers  →", 13, MUTED, 500, "middle"))
    b.append(t(24, (y0 + y1) / 2, "NatInt: how much it knows  →", 13, MUTED, 500, "middle",
               extra='transform="rotate(-90 24 %d)"' % ((y0 + y1) / 2)))
    for m in pts:
        b.append('<circle cx="%.1f" cy="%.1f" r="4" fill="%s" opacity=".55"/>' % (X(m["ugi"]), Y(m["natint"]), MUTED))
    for i, (p, labels) in enumerate(picks.values()):
        cx, cy = X(p["ugi"]), Y(p["natint"])
        b.append('<rect x="%.1f" y="%.1f" width="12" height="12" fill="%s" stroke="%s" stroke-width="2"/>' % (cx - 6, cy - 6, GREEN, BG))
        name = p["name"] if len(p["name"]) < 34 else p["name"][:32] + "…"
        right = cx > (x0 + x1) / 2
        lx = cx - 12 if right else cx + 12
        anchor = "end" if right else "start"
        ly = cy - 8 - (i % 2) * 22
        b.append(t(lx, ly, name, 12.5, FG, 600, anchor))
        b.append(t(lx, ly + 15, "Pick for " + ", ".join(labels), 11, GREEN, 500, anchor))
    b.append('<circle cx="40" cy="110" r="4" fill="%s" opacity=".55"/>' % MUTED)
    b.append(t(52, 114, "Uncensored computer model in the list (%d)" % len(pts), 12.5, MUTED))
    b.append('<rect x="360" y="104" width="12" height="12" fill="%s"/>' % GREEN)
    b.append(t(380, 114, "Picked by rip for an example computer", 12.5, MUTED))
    return frame(w, h, "Answers freely vs. actually smart",
                 "Every uncensored model is ranked on both scores from the UGI Leaderboard. Weak reasoners are skipped.", "".join(b))


def context_chart():
    w, h = 1000, 330
    words_total = 48000
    rows = [("Ollama default", "4,096 tokens on GPUs under 24 GB", 4096, PINK),
            ("rip, 1 to 3 GB left", "16,384 tokens", 16384, AMBER),
            ("rip, 6 GB+ left", "65,536 tokens", 65536, GREEN)]
    x0, x1 = 40, w - 40
    blocks = 96
    bw = (x1 - x0) / blocks
    b = []
    for i, (name, sub, tokens, color) in enumerate(rows):
        y = 128 + i * 62
        words = min(words_total, int(tokens * 0.75))
        b.append(t(x0, y, name, 15, FG, 700))
        b.append(t(x0 + len(name) * 8.6 + 10, y, sub, 12.5, MUTED))
        msg = "remembers the whole chat" if tokens * 0.75 >= words_total else "remembers ≈ %s words" % format(words, ",")
        b.append(t(x1, y, msg, 14, color, 700, "end"))
        keep = max(1, round(blocks * words / words_total))
        for k in range(blocks):
            on = k >= blocks - keep
            b.append('<rect x="%.1f" y="%d" width="%.1f" height="14" rx="2" fill="%s" opacity="%s"/>'
                     % (x0 + k * bw, y + 12, bw - 2, color if on else LINE, "1" if on else ".8"))
    b.append(t(x0, h - 26, "← start of a 48,000-word chat", 12, DIM))
    b.append(t(x1, h - 26, "newest message →", 12, DIM, 400, "end"))
    b.append(t(w / 2, h - 26, "≈ 0.75 words per token", 12, DIM, 400, "middle"))
    return frame(w, h, "How much of a long chat the model remembers",
                 "Grey blocks are forgotten. rip bakes the context into my-ai, sized to the memory left after the model loads.", "".join(b))


def main():
    ASSETS.mkdir(exist_ok=True)
    for name, fn in (("fit.svg", fit_chart), ("scores.svg", scores_chart), ("context.svg", context_chart)):
        (ASSETS / name).write_text(fn(), encoding="utf-8")
        print("wrote assets/" + name)


if __name__ == "__main__":
    main()
