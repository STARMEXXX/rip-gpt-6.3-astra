#!/usr/bin/env python3
"""Write MODELS.md from data/models.json and print the README tier table.

Usage: python3 scripts/make_docs.py
"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TIERS = [("laptop-8gb", "Laptop, 8 GB RAM, no GPU"), ("laptop-16gb", "Laptop, 16 GB RAM, no GPU"),
         ("rtx3060", "RTX 3060 12 GB"), ("mac-16gb", "Mac M-series 16 GB"),
         ("mac-32gb", "Mac M-series 32 GB"), ("rtx4090", "RTX 4090 24 GB"), ("mac-64gb", "Mac M-series 64 GB")]


def num(v, d=1):
    return "-" if v is None else ("%.*f" % (d, v)).rstrip("0").rstrip(".")


def models_md():
    data = json.loads((ROOT / "data/models.json").read_text(encoding="utf-8"))
    rows = [m for m in data["models"] if m.get("platform", "computer") == "computer" and m.get("size")]
    rows.sort(key=lambda m: -(m.get("score") or 0))
    out = ["# Models", "",
           "Every model rip knows, best first. Copy the id and run `rip install <id>`, or just run "
           "`rip pick` and let it choose what fits your machine.", "",
           "`UGI` = how freely it answers (higher = fewer refusals). `NatInt` = general smarts. "
           "`Size` = Q4_K_M download.", "",
           "| # | Model | Kind | Params | Size | UGI | NatInt | Install id |",
           "|---|---|---|---|---|---|---|---|"]
    for i, m in enumerate(rows, 1):
        out.append("| %d | %s | %s | %s | %s GB | %s | %s | `%s` |" % (
            i, m["name"].replace("|", "/"), m.get("kind", ""), m.get("params") or "-", num(m["size"]),
            num(m.get("ugi")), num(m.get("natint")), m["id"]))
    (ROOT / "MODELS.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    return len(rows)


def tiers():
    env = dict(os.environ, RIP_HOME=str(ROOT / ".docs-tmp"))
    lines = ["| Your machine | rip installs | Download | Answers hard questions |", "|---|---|---|---|"]
    for prof, label in TIERS:
        r = subprocess.run([sys.executable, str(ROOT / "rip.py"), "pick", "--profile", prof,
                            "--kind", "uncensored", "--json"], capture_output=True, text=True, env=env)
        p = json.loads(r.stdout)["pick"]
        lines.append("| %s | **%s** | %s GB | %s |" % (label, p["name"], num(p.get("size_gb")),
                                                       p.get("answers") or p.get("w10") or "-"))
    return "\n".join(lines)


if __name__ == "__main__":
    n = models_md()
    print("MODELS.md: %d models" % n, file=sys.stderr)
    print(tiers())
