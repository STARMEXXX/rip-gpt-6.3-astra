"""rip tg: talk to my-ai from Telegram on your phone. The model still runs on THIS computer.

  rip tg setup <BOT_TOKEN>   token from @BotFather (/newbot), saved on this computer only
  rip tg                     run the bot (keep this window open; Ctrl+C stops it)
  rip tg status              is a token saved, who owns the bot
  rip tg reset               forget the token and the owner

No server, no tunnel, no open port: the bot asks Telegram for new messages (long polling)
and answers with my-ai through Ollama on 127.0.0.1. Only ONE Telegram account can use it:
the first one that sends the pairing code printed in this window. Everyone else is ignored.
Message text is never written to disk or to the log.
"""

import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from rip import modelfile, ollama, state, ui

API = "https://api.telegram.org/bot%s/%s"
POLL_S = 50
MAX_TG = 4000
HISTORY = 20
WELCOME = ("Paired. I'm your private my-ai, running on your own computer, not in a cloud.\n"
           "Just write. /new starts a fresh chat.")


def add_arguments(p):
    p.add_argument("action", nargs="?", default="run", choices=["run", "setup", "status", "reset"],
                   help="run (default), setup <token>, status, reset")
    p.add_argument("token", nargs="?", default=None, help="bot token from @BotFather (for setup)")
    p.add_argument("--model", default=modelfile.MY_AI, help="Ollama model to answer with (default: my-ai)")


# ---------------------------------------------------------------- config

def config_path():
    return Path(state.HOME) / "telegram.json"


def load_config():
    try:
        data = json.loads(config_path().read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def save_config(cfg):
    state.ensure_home()
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    modelfile.write_private(path, json.dumps(cfg, indent=2))


def valid_token(token):
    t = (token or "").strip()
    head, _, tail = t.partition(":")
    return head.isdigit() and len(tail) >= 30 and all(c.isalnum() or c in "_-" for c in tail)


def mask(token):
    return (token[:6] + "..." + token[-4:]) if token else ""


# ---------------------------------------------------------------- Telegram API

def call(token, method, params=None, timeout=POLL_S + 15):
    data = urllib.parse.urlencode(params or {}).encode("utf-8")
    req = urllib.request.Request(API % (token, method), data=data)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        out = json.loads(r.read().decode("utf-8"))
    if not out.get("ok"):
        raise RuntimeError(out.get("description") or "Telegram error")
    return out.get("result")


def chunks(text, size=MAX_TG):
    """Split a long answer on paragraph / line / space boundaries, Telegram allows 4096 chars."""
    text = (text or "").strip() or "(empty answer)"
    out = []
    while len(text) > size:
        cut = max(text.rfind("\n\n", 0, size), text.rfind("\n", 0, size), text.rfind(" ", 0, size))
        if cut < size // 2:
            cut = size
        out.append(text[:cut].rstrip())
        text = text[cut:].lstrip()
    out.append(text)
    return out


def send(token, chat_id, text):
    for part in chunks(text):
        call(token, "sendMessage", {"chat_id": chat_id, "text": part}, timeout=30)


# ---------------------------------------------------------------- bot logic

class Bot:
    def __init__(self, token, model, cfg, asker=None, sender=None, saver=None):
        self.token, self.model, self.cfg = token, model, cfg
        self.history = {}
        self.ask = asker or (lambda msgs: ollama.chat(self.model, msgs, timeout=900))
        self.send = sender or (lambda chat_id, text: send(self.token, chat_id, text))
        self.save = saver or save_config
        self.code = None
        if not cfg.get("owner_id"):
            self.code = "%06d" % secrets.randbelow(10 ** 6)

    def handle(self, msg):
        """One incoming message -> maybe one answer. Returns what happened (for tests/logs)."""
        chat = msg.get("chat") or {}
        user = msg.get("from") or {}
        text = (msg.get("text") or "").strip()
        if chat.get("type") != "private" or not text:
            return "ignored"
        uid = user.get("id")
        owner = self.cfg.get("owner_id")

        if not owner:
            if self.code and self.code in text:
                self.cfg["owner_id"] = uid
                self.cfg["owner_name"] = user.get("username") or user.get("first_name") or str(uid)
                self.save(self.cfg)
                self.code = None
                self.send(chat["id"], WELCOME)
                return "paired"
            return "ignored"
        if uid != owner:
            return "ignored"

        if text in ("/new", "/reset"):
            self.history.pop(chat["id"], None)
            self.send(chat["id"], "Fresh chat.")
            return "reset"
        if text in ("/start", "/help"):
            self.send(chat["id"], WELCOME)
            return "help"

        hist = self.history.setdefault(chat["id"], [])
        hist.append({"role": "user", "content": text})
        del hist[:-HISTORY]
        resp = self.ask(list(hist))
        if resp.get("error"):
            hist.pop()
            self.send(chat["id"], "my-ai error: %s" % resp["error"])
            return "error"
        answer = ollama.response_text(resp)
        hist.append({"role": "assistant", "content": answer})
        del hist[:-HISTORY]
        self.send(chat["id"], answer)
        return "answered"


def run(token, model):
    cfg = load_config()
    try:
        me = call(token, "getMe", timeout=20)
    except Exception as e:  # noqa: BLE001 - any network or token problem
        ui.err("Telegram did not accept the token: %s" % e)
        return 1
    if not ollama.start_server():
        ui.err("Ollama is not running and could not be started.")
        return 1
    bot = Bot(token, model, cfg)
    name = "@" + me.get("username", "your_bot")
    ui.ok("Bot %s is online. It answers with %s on this computer." % (name, model))
    if bot.code:
        ui.box("Pair your phone", ["Open %s in Telegram and send:" % name, "", "    " + bot.code, "",
                                   "The first account that sends this code becomes the only owner."])
    else:
        ui.info("Owner: %s. Ctrl+C stops the bot." % cfg.get("owner_name", cfg.get("owner_id")))

    offset, backoff = None, 2
    while True:
        try:
            params = {"timeout": POLL_S, "allowed_updates": json.dumps(["message"])}
            if offset is not None:
                params["offset"] = offset
            updates = call(token, "getUpdates", params)
            backoff = 2
            for u in updates or []:
                offset = u["update_id"] + 1
                msg = u.get("message")
                if not msg:
                    continue
                try:
                    if msg.get("chat", {}).get("type") == "private" and cfg.get("owner_id") == (msg.get("from") or {}).get("id"):
                        call(token, "sendChatAction", {"chat_id": msg["chat"]["id"], "action": "typing"}, timeout=10)
                    what = bot.handle(msg)
                except Exception as e:  # noqa: BLE001
                    what = "failed (%s)" % e.__class__.__name__
                if what == "paired":
                    ui.ok("Paired with %s. Write to the bot." % cfg.get("owner_name"))
                elif what not in ("ignored",):
                    ui.info(time.strftime("%H:%M:%S") + "  " + what)
        except KeyboardInterrupt:
            ui.info("Bot stopped.")
            return 0
        except (urllib.error.URLError, OSError, RuntimeError, ValueError) as e:
            ui.warn("Telegram connection problem (%s), retrying in %ds." % (e.__class__.__name__, backoff))
            try:
                time.sleep(backoff)
            except KeyboardInterrupt:
                ui.info("Bot stopped.")
                return 0
            backoff = min(backoff * 2, 60)


def cmd(args, hw, models):
    js = ollama.is_json(args)
    action = getattr(args, "action", "run") or "run"
    cfg = load_config()

    if action == "setup":
        token = (getattr(args, "token", None) or os.environ.get("RIP_TG_TOKEN") or "").strip()
        if not token and not js:
            token = (ui.ask("Paste the bot token from @BotFather: ") or "").strip()
        if not valid_token(token):
            return ollama.fail(js, "That does not look like a bot token (it looks like 123456789:AA...).", 2)
        cfg = {"token": token}  # a new token means a new owner
        save_config(cfg)
        if js:
            ui.print_json({"ok": True, "token": mask(token), "path": str(config_path())})
        else:
            ui.ok("Token saved. Start the bot: rip tg")
        return 0

    if action == "reset":
        had = config_path().exists()
        if had:
            config_path().unlink()
        if js:
            ui.print_json({"ok": True, "reset": had})
        else:
            ui.ok("Telegram token and owner removed." if had else "Nothing to reset.")
        return 0

    if action == "status":
        out = {"ok": True, "token": mask(cfg.get("token")), "configured": bool(cfg.get("token")),
               "owner": cfg.get("owner_name"), "paired": bool(cfg.get("owner_id"))}
        if js:
            ui.print_json(out)
        elif not out["configured"]:
            ui.info("Not set up. Create a bot with @BotFather, then: rip tg setup <token>")
        else:
            ui.info("Token %s, owner: %s" % (out["token"], out["owner"] or "not paired yet"))
        return 0

    token = cfg.get("token")
    if not token:
        return ollama.fail(js, "No bot token yet. Create a bot with @BotFather (/newbot), then: rip tg setup <token>", 2)
    if js:
        return ollama.fail(js, "The bot runs in the foreground; start it without --json.", 2)
    return run(token, getattr(args, "model", None) or modelfile.MY_AI)


if __name__ == "__main__":  # pragma: no cover
    sys.exit(1)
