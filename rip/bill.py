"""rip bill: what the same tokens would have cost on GPT-6 Astra. You paid $0.

Every answer that goes through rip (chat, Telegram bot, test, compare, speed test)
adds its token counts to HOME/usage.json. Only numbers are stored, never text.

  rip bill            the receipt
  rip bill --reset    start counting from zero
"""

import json
import time
from pathlib import Path

from rip import modelfile, ollama, state, ui

# GPT-6 Astra standard API price, USD per 1M tokens (OpenAI pricing page, Dec 2026).
ASTRA_INPUT_PER_M = 10.0
ASTRA_OUTPUT_PER_M = 50.0
PRO_500_MONTH = 500.0
FILE = "usage.json"


def add_arguments(p):
    p.add_argument("--reset", action="store_true", help="set the counter back to zero")


def path():
    return Path(state.HOME) / FILE


def cost(prompt_tokens, output_tokens):
    """USD the Astra API would charge for these tokens."""
    return prompt_tokens * ASTRA_INPUT_PER_M / 1e6 + output_tokens * ASTRA_OUTPUT_PER_M / 1e6


def load():
    try:
        data = json.loads(path().read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return {}


def _int(v):
    try:
        return max(0, int(v or 0))
    except (TypeError, ValueError):
        return 0


def record(resp):
    """Add one Ollama response (prompt_eval_count / eval_count) to the counter. Never raises."""
    try:
        if not isinstance(resp, dict) or resp.get("error"):
            return 0.0
        pin, pout = _int(resp.get("prompt_eval_count")), _int(resp.get("eval_count"))
        if not (pin or pout):
            return 0.0
        data = load()
        data["prompt_tokens"] = _int(data.get("prompt_tokens")) + pin
        data["output_tokens"] = _int(data.get("output_tokens")) + pout
        data["answers"] = _int(data.get("answers")) + 1
        data.setdefault("since", time.strftime("%Y-%m-%d"))
        state.ensure_home()
        modelfile.write_private(path(), json.dumps(data, indent=2))
        return cost(pin, pout)
    except Exception:  # noqa: BLE001 - the counter must never break an answer
        return 0.0


def money(v):
    return "$%.4f" % v if v < 1 else "$%.2f" % v


def summary():
    d = load()
    pin, pout = _int(d.get("prompt_tokens")), _int(d.get("output_tokens"))
    return {"prompt_tokens": pin, "output_tokens": pout, "answers": _int(d.get("answers")),
            "since": d.get("since"), "astra_usd": round(cost(pin, pout), 4), "you_paid_usd": 0.0}


def cmd(args, hw, models):
    js = ollama.is_json(args)
    if getattr(args, "reset", False):
        if path().exists():
            path().unlink()
        if js:
            ui.print_json({"ok": True, "reset": True})
        else:
            ui.ok("Counter reset.")
        return 0
    s = summary()
    if js:
        ui.print_json(dict(ok=True, **s, astra_price_per_m={"input": ASTRA_INPUT_PER_M, "output": ASTRA_OUTPUT_PER_M}))
        return 0
    if not s["answers"]:
        ui.info("Nothing counted yet. Chat with it first: rip chat")
        return 0
    ui.box("RECEIPT  ·  since %s" % s["since"], [
        "answers              %12s" % "{:,}".format(s["answers"]),
        "tokens in            %12s" % "{:,}".format(s["prompt_tokens"]),
        "tokens out           %12s" % "{:,}".format(s["output_tokens"]),
        "",
        "GPT-6 Astra API      %12s" % money(s["astra_usd"]),
        "your own machine     %12s" % "$0.00",
        "",
        "saved                %12s" % money(s["astra_usd"]),
        "(Astra: $%g in / $%g out per 1M tokens)" % (ASTRA_INPUT_PER_M, ASTRA_OUTPUT_PER_M),
    ])
    return 0
