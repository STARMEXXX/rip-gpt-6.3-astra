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
  <img alt="tests" src="https://img.shields.io/badge/tests-317%20passing-2ea44f">
</p>

<p align="center">
  <a href="#install">🚀 Install</a> ·
  <a href="#the-part-that-hurts">🧾 The receipt</a> ·
  <a href="#how-it-works">⚙️ How it works</a> ·
  <a href="#what-your-computer-gets">🖥 Your machine</a> ·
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

<p align="center">
  <img src="assets/price.svg" alt="a year of ChatGPT Pro 500 costs $6,000, rip-gpt-6.3-astra costs $0" width="100%">
</p>

## why bother

| | rip-gpt-6.3-astra | ollama by itself | chatgpt pro / astra |
|---|:---:|:---:|:---:|
| price | **$0** | $0 | up to $500/mo |
| picks the right model for your hardware | ✅ | ❌ you guess | n/a |
| uncensored | ✅ | depends what you pull | ❌ |
| works offline | ✅ | ✅ | ❌ |
| usage limits | none | none | weekly cap |
| fixes the 4K memory default | ✅ | ❌ | n/a |
| your chats stay on your machine | ✅ | ✅ | ❌ |
| telegram bot, coding agents, your writing style | ✅ | ❌ | partly |

ollama is the engine and it's great. the hard part is knowing which of hundreds of models actually fits your gpu, which quant to grab, and what settings to give it. that's the part this does for you.

## install

```bash
curl -fsSL https://raw.githubusercontent.com/STARMEXXX/rip-gpt-6.3-astra/main/install.sh | bash
```

windows:

```powershell
irm https://raw.githubusercontent.com/STARMEXXX/rip-gpt-6.3-astra/main/install.ps1 | iex
```

<img src="assets/terminal.svg" alt="install and chat" width="100%">

it gets python and ollama if you don't have them, then runs the setup. it asks before any big download. if you'd rather read it first, here it is: [install.sh](install.sh) · [install.ps1](install.ps1). or run it from a clone:

```bash
git clone https://github.com/STARMEXXX/rip-gpt-6.3-astra && cd rip-gpt-6.3-astra && python3 rip.py
```

## the part that hurts

every answer shows what astra would've charged you for it. `rip bill` adds it all up.

<img src="assets/receipt.svg" alt="example receipt" width="340">

(that one's an example. run it for a month and post yours)

the math uses astra's real api price: $10 per 1M tokens in, $50 per 1M out. it only counts numbers, your messages are never saved.

## how it works

<p align="center">
  <img src="assets/flow.svg" alt="detect, pick, install, tune" width="100%">
</p>

```mermaid
flowchart LR
    A[rip] --> B{your hardware}
    B -->|nvidia / amd gpu| C[VRAM budget]
    B -->|apple silicon| D[unified memory budget]
    B -->|cpu only| E[RAM budget]
    C & D & E --> F[best model that fits<br/>210 ranked models]
    F --> G[ollama + GGUF<br/>from huggingface]
    G --> H[my-ai<br/>big context · your facts · your voice]
    H --> I[terminal]
    H --> J[telegram]
    H --> K[claude code / codex / opencode]
```

1. **detect.** it reads your gpu, ram and free disk, and keeps some memory back for the screen and your open apps.
2. **pick.** it scores every model on two public leaderboards (how uncensored it is, and how smart it is) and takes the best one that still fits, at the best quant that fits.
3. **install.** ollama pulls the GGUF straight from huggingface.
4. **tune.** it builds `my-ai` with the biggest context your leftover memory allows, plus your facts (`rip me`) and your writing style (`rip style`) if you want them.

## what your computer gets

<p align="center">
  <img src="assets/fit.svg" alt="model picked for each example computer, drawn against its memory budget" width="100%">
</p>

| machine | budget | model | quant | size | context |
|---|---:|---|:---:|---:|---:|
| laptop, 8 GB | 4.8 GB | Qwen3.5-4B-ARA-heresy-v2 | Q4_K_M | 2.7 GB | 8K |
| laptop, 16 GB | 9.6 GB | Apriel-1.6-15b-Thinker | Q3_K_M | 7.1 GB | 16K |
| RTX 3060 12 GB | 11 GB | Rotor_24B_V.1 | Q2_K | 8.9 GB | 8K |
| Mac 16 GB | 12 GB | XORTRON 27B | Q2_K | 10.1 GB | 8K |
| RTX 4090 24 GB | 23 GB | gemma-4-31B-it-heretic | Q4_K_M | 18.7 GB | 16K |
| Mac 32 GB | 24 GB | gemma-4-31B-it-heretic | Q4_K_M | 18.7 GB | 32K |
| Mac 64 GB | 48 GB | gemma-4-31B-it-heretic | Q4_K_M | 18.7 GB | 64K |

these come straight from `rip pick --profile <name>`, so you can check any of them yourself. run `rip detect` to see your own budget and `rip list` to see everything else that fits.

210 models ranked, full list in [MODELS.md](MODELS.md). a github action refreshes the list every week, and `rip update` tells you when a stronger model fits your machine.

### uncensored doesn't mean dumb

<p align="center">
  <img src="assets/scores.svg" alt="uncensored score and intelligence score of the picked models" width="100%">
</p>

a lot of "uncensored" models got that way by breaking the model's brain. so the pick looks at both scores. a model that answers everything but can't follow a simple instruction loses to one that is a bit less wild and a lot smarter.

want to check it yourself? `rip test` asks 20 harmless questions that cloud models often refuse and counts how many it answered.

### the 4K trap

<p align="center">
  <img src="assets/context.svg" alt="how much of a long chat the model remembers" width="100%">
</p>

the thing nobody tells you: ollama gives every model a 4K memory by default. after a few long messages it quietly forgets the start of the chat, and you think the model is bad. rip measures how much memory is left after the model loads and bakes a bigger context (up to 64K) into `my-ai`.

## stuff you can do

```
rip                      guided setup, start here
rip chat                 chat in the terminal, with the cost counter
rip bill                 how much you didn't pay
rip code claude          claude code running on your own model (also: codex, opencode)
rip tg                   your ai in telegram (runs on your pc, answers only you)
rip style --from tweets.js   learns to write like you from your x archive
rip me                   facts my-ai should always know about you
rip list                 what else fits your machine
rip compare A B "q"      two models, same question
rip test                 20-question refusal check
rip phone                the best model for your phone, with PocketPal steps
rip update               newer model list, tells you if a stronger one fits
rip remove               uninstalls only what it installed
```

add `--json` to any command for clean machine output, and `--profile rtx4090` (or any profile from the table) to see what a different computer would get.

### telegram

<table>
<tr>
<td width="300"><img src="assets/telegram.svg" alt="telegram chat with my-ai" width="280"></td>
<td>

```
rip tg setup <token from @BotFather>
rip tg
```

send the 6 digit code it shows to your bot, and that's it. it answers only you, everyone else gets ignored.

there's no server and no open port. your pc asks telegram for new messages, hands them to the model on localhost, and sends the answer back. the model never leaves your machine.

</td>
</tr>
</table>

```mermaid
sequenceDiagram
    participant P as your phone
    participant T as telegram
    participant R as rip tg (your pc)
    participant O as ollama 127.0.0.1
    R->>T: any new messages?
    P->>T: "write a tweet about..."
    T-->>R: message (only from you)
    R->>O: my-ai + last 20 messages
    O-->>R: answer
    R->>T: send answer
    T-->>P: answer
```

### it writes like you

<p align="center">
  <img src="assets/style.svg" alt="your X archive turns into my-ai's writing style" width="100%">
</p>

download your archive from x (settings → your account → download an archive), then:

```
rip style --from tweets.js
```

it ranks your posts by likes and reposts, skips replies and retweets, and teaches `my-ai` your voice from your best ones. after that "write a tweet about X" comes out sounding like you, not like a press release.

### coding agents on your own model

```
rip code claude      # or: codex, opencode
```

your coding agent runs on `my-ai` through ollama. no tokens to buy and no rate limits. it wants a 64K context, so this one shines on 32 GB+ machines.

### grokbot

want grokbot to use your own model for the stuff it would refuse? `rip grokbot` opens a private link to your machine, protected by a key. the full one-paste setup is in [GROKBOT.md](GROKBOT.md).

### phone

no computer nearby? `rip phone` picks a model that fits your phone and walks you through PocketPal AI. the steps are also in [PHONE.md](PHONE.md).

## what stays on your machine

```mermaid
flowchart LR
    subgraph pc[your computer]
        R[rip] --> O[ollama<br/>127.0.0.1 only]
        O --> M[(model files)]
        R --> S[(token counts for rip bill<br/>no message text)]
    end
    HF[huggingface] -. model download, once .-> O
    GH[github] -. weekly model list .-> R
    TG[telegram] <-. only if you run rip tg .-> R
```

the only things it downloads are the model and the weekly model list. your chats don't go anywhere.

## questions

**do i need a gpu?** no. it's faster with one (or any m-series mac), but it runs on cpu too.

**how fast is it?** on a 32 GB mac or a 4090 it feels like a normal chatbot. on an 8 GB laptop it's slower but fine for short stuff. `rip list` marks every model as fits / slow / no, so you know before you download.

**is it safe?** models come only from huggingface and ollama. nothing runs from the model files themselves. it asks before big downloads and never auto-accepts anything over 20 GB. read [install.sh](install.sh) first if you want.

**does anything leave my computer?** no. ollama only listens on localhost.

**how do i get rid of it?** `rip remove`. it asks before each item and removes only what it installed, so your other ollama models stay.

**can my coding agent set it up for me?** yes. point claude code, codex or any cli agent at this repo. [AGENTS.md](AGENTS.md) has the exact steps.

**uncensored?** yes. what you do with it is on you.

---

<p align="center">
  <a href="https://github.com/STARMEXXX"><img src="https://github.com/STARMEXXX.png" width="72" alt="STARMEXXX"></a>
  <br>
  made by <a href="https://x.com/starmexxx">@starmexxx</a> · if it helped, a ⭐ helps a lot
</p>

MIT. based on [all-uncensored-ai](https://github.com/51bodila/all-uncensored-ai).
