"""rip chat: chat with my-ai in the terminal, with a live "what Astra would have charged" meter.

  rip chat                 chat with my-ai
  rip chat <model>         chat with another installed model
  rip chat --plain         plain `ollama run` instead (no meter)

In the chat: /new starts over, /bill shows the receipt, /bye leaves.
"""

import subprocess
import sys

from rip import bill, modelfile, ollama, ui

HISTORY = 40


def add_arguments(p):
    p.add_argument("model", nargs="?", default=None, help="model to chat with (default: my-ai)")
    p.add_argument("--plain", action="store_true", help="open plain `ollama run` (no cost meter)")


def _meter(final, session_usd):
    tokens = int(final.get("eval_count") or 0)
    ns = float(final.get("eval_duration") or 0)
    speed = (" · %.0f tok/s" % (tokens / (ns / 1e9))) if ns > 0 and tokens else ""
    this = bill.cost(int(final.get("prompt_eval_count") or 0), tokens)
    return ui.dim("  ↳ %d tokens%s · Astra would charge %s · you paid $0.00 · saved this chat %s"
                  % (tokens, speed, bill.money(this), bill.money(session_usd)))


def repl(name):
    history, session_usd = [], 0.0
    while True:
        try:
            text = input(ui.bold("you ▸ ") if hasattr(ui, "bold") else "you ▸ ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not text:
            continue
        if text in ("/bye", "/exit", "/quit"):
            return 0
        if text in ("/new", "/clear"):
            history = []
            ui.info("Fresh chat.")
            continue
        if text == "/bill":
            bill.cmd(type("A", (), {"json": False, "reset": False})(), None, None)
            continue
        history.append({"role": "user", "content": text})
        del history[:-HISTORY]
        answer, final = [], None
        sys.stdout.write("ai  ▸ ")
        sys.stdout.flush()
        try:
            for piece in ollama.chat_stream(name, list(history)):
                if isinstance(piece, dict):
                    final = piece
                    break
                answer.append(piece)
                sys.stdout.write(piece)
                sys.stdout.flush()
        except KeyboardInterrupt:
            print()
            ui.info("Stopped.")
        print()
        if final and final.get("error"):
            history.pop()
            ui.err(final["error"])
            continue
        if answer:
            history.append({"role": "assistant", "content": "".join(answer)})
        if final:
            session_usd += bill.cost(int(final.get("prompt_eval_count") or 0), int(final.get("eval_count") or 0))
            print(_meter(final, session_usd))


def cmd(args, hw, models):
    js = ollama.is_json(args)
    model = ollama.as_text(ollama.opt(args, "model", "name")) or modelfile.MY_AI
    if not ollama.installed():
        return ollama.fail(js, "Ollama is not installed. Run rip first.")
    running = ollama.start_server()
    local = ollama.list_local() if running else []
    name = ollama.local_name(model, local)
    if js:
        ui.print_json({"ok": bool(name), "model": model, "found": bool(name),
                       "command": ["rip", "chat", name or model],
                       "app": "Open the Ollama app and pick %s" % model})
        return 0 if name else 1
    if not running:
        ui.err("Ollama is not running and could not be started.")
        return 1
    if not name:
        ui.err("%s is not installed yet. Run rip (or rip install <model>) first." % model)
        return 1
    if getattr(args, "plain", False):
        try:
            return ui.run_interactive([ollama.exe(), "run", name])
        except KeyboardInterrupt:
            return 0
        except (OSError, subprocess.SubprocessError) as e:
            ui.err("Could not start the chat: %s" % e)
            return 1
    ui.info("Chatting with %s on this computer. /new starts over · /bill shows the receipt · /bye leaves."
            % name)
    return repl(name)
