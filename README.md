<p align="center">
  <img src="assets/preview.png" alt="rip-gpt-6.3-astra" width="100%">
</p>

<h1 align="center">rip-gpt-6.3-astra</h1>

<p align="center">
  <a href="https://x.com/starmexxx"><img alt="Follow @starmexxx" src="https://img.shields.io/badge/follow-@starmexxx-000000?style=for-the-badge&logo=x&logoColor=white"></a>
  <a href="https://github.com/STARMEXXX/rip-gpt-6.3-astra/stargazers"><img alt="stars" src="https://img.shields.io/github/stars/STARMEXXX/rip-gpt-6.3-astra?style=for-the-badge&logo=github&label=star&color=2ea44f"></a>
  <a href="LICENSE"><img alt="license" src="https://img.shields.io/badge/license-MIT-222222?style=for-the-badge"></a>
</p>

<p align="center">
  <img alt="price" src="https://img.shields.io/badge/price-$0%2Fmonth-2ea44f">
  <img alt="models" src="https://img.shields.io/badge/models-210-2ea44f">
  <img alt="offline" src="https://img.shields.io/badge/works-offline-2ea44f">
  <img alt="limits" src="https://img.shields.io/badge/limits-none-2ea44f">
  <img alt="telegram" src="https://img.shields.io/badge/telegram-bot-2ea44f?logo=telegram&logoColor=white">
  <img alt="deps" src="https://img.shields.io/badge/dependencies-0-2ea44f?logo=python&logoColor=white">
</p>

<p align="center">
  <a href="#install">🚀 Install</a> ·
  <a href="#the-part-that-hurts">🧾 The receipt</a> ·
  <a href="#what-it-picks-for-you">🧠 Models</a> ·
  <a href="#stuff-you-can-do">⚡ Commands</a> ·
  <a href="#telegram">📱 Telegram</a> ·
  <a href="#questions">❓ FAQ</a>
</p>

<p align="center">
  ⭐ if this saved you money, star the repo so others find it, and follow <a href="https://x.com/starmexxx">@starmexxx</a> for more free stuff like this.
</p>

---

openai wants up to $500 a month for astra. and you still hit the weekly limit.

so i stopped paying.

this thing looks at your computer, grabs the strongest free model it can actually run, and sets it all up in one command. no account, no api key, no limits. works with wifi off. and it doesn't say "i can't help with that".

is it astra? no lol. but it's free, it's yours, and nobody can take it away or raise the price.

## install

```bash
curl -fsSL https://raw.githubusercontent.com/STARMEXXX/rip-gpt-6.3-astra/main/install.sh | bash
```

windows:

```powershell
irm https://raw.githubusercontent.com/STARMEXXX/rip-gpt-6.3-astra/main/install.ps1 | iex
```

<img src="assets/terminal.svg" alt="install and chat" width="100%">

## the part that hurts

every answer shows what astra would've charged you for it. `rip bill` adds it all up.

<img src="assets/receipt.svg" alt="example receipt" width="340">

(that one's an example. run it for a month and post yours)

the math uses astra's real api price: $10 per 1M tokens in, $50 per 1M out. it only counts numbers, your messages are never saved.

## what it picks for you

depends on what you've got:

| machine | model | size |
|---|---|---|
| laptop, 8 GB | Qwen3.5-4B-ARA-heresy-v2 | 2.7 GB |
| laptop, 16 GB | Apriel-1.6-15b-Thinker | 7.1 GB |
| RTX 3060 | Rotor_24B_V.1 | 8.9 GB |
| Mac 16 GB | XORTRON 27B | 10.1 GB |
| Mac 32 GB / RTX 4090 | gemma-4-31B-it-heretic | 18.7 GB |

210 models ranked, full list in [MODELS.md](MODELS.md). it refreshes every week.

it also fixes the thing nobody tells you: ollama gives models a 4K memory by default, so they forget the start of the chat. this bumps it to 32-64K depending on your ram.

## stuff you can do

```
rip chat                 chat in the terminal, with the cost counter
rip bill                 how much you didn't pay
rip code claude          claude code running on your own model (also: codex, opencode)
rip tg                   your ai in telegram (runs on your pc, answers only you)
rip style --from tweets.js   learns to write like you from your x archive
rip list                 what else fits your machine
rip compare A B "q"      two models, same question
rip remove               uninstalls only what it installed
```

### telegram

```
rip tg setup <token from @BotFather>
rip tg
```

send the 6 digit code it shows to your bot, and that's it. it answers only you, everyone else gets ignored. no server, no open ports, the model stays on your machine.

## questions

**do i need a gpu?** no. it's faster with one (or any m-series mac), but it runs on cpu too.

**is it safe?** models come only from huggingface and ollama. nothing runs from the model files themselves. it asks before big downloads. read [install.sh](install.sh) first if you want.

**does anything leave my computer?** no. ollama only listens on localhost.

**uncensored?** yes. what you do with it is on you.

---

<p align="center">
  made by <a href="https://x.com/starmexxx">@starmexxx</a> · if it helped, a ⭐ helps a lot
</p>

MIT. based on [all-uncensored-ai](https://github.com/51bodila/all-uncensored-ai).
