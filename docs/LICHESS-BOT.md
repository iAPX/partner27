# Lichess Bot Installation

## Overview

The `lichess-bot/` directory contains the [lichess-bot](https://github.com/lichess-bot-devs/lichess-bot) bridge — a free tool that connects a UCI chess engine to Lichess.org.

Lichess-bot **runs** the engine (Partner 27), not the other way around.

---

## Installation

The `lichess-bot` project is **gitignored** (listed in `.gitignore`) and should not be committed to this repository. Install it as a submodule or copy:

### Option 1: Git Submodule (recommended)

```bash
cd /Users/philippe/Services/partner27
git submodule add https://github.com/lichess-bot-devs/lichess-bot.git lichess-bot
```

### Option 2: Clone and move

```bash
cd /tmp
git clone https://github.com/lichess-bot-devs/lichess-bot.git
mv lichess-bot /Users/philippe/Services/partner27/lichess-bot
rm -rf /tmp/lichess-bot
```

### Option 3: Download as zip

Download from https://github.com/lichess-bot-devs/lichess-bot, extract, and place the contents into `lichess-bot/`.

---

## Configuration

1. Copy and edit the config:
   ```bash
   cp lichess-bot/config.yml.default lichess-bot/config.yml
   ```

2. Add your Lichess OAuth token to `private/lichess.token` (gitignored).

3. Point `config.yml` to the Partner 27 engine:
   ```yaml
   engine:
     dir: "."
     name: "partner27.sh"
     protocol: "homemade"
   ```

4. Reference the opening book:
   ```yaml
   engine:
     polyglot:
       enabled: true
       book:
         standard:
           - private/openings.bin
   ```

5. Run:
   ```bash
   python lichess-bot/lichess-bot.py
   ```

---

## Private Directory

The `private/` directory contains files that are git-ignored:

| File | Purpose |
|---|---|
| `lichess.token` | Lichess OAuth2 authentication token |
| `openings.bin` | Opening book (Polyglot format) |

This directory is intentionally excluded from git.

---

## Git Ignore

Both `lichess-bot/` and `private/` are listed in `.gitignore`:

```
/lichess-bot
/private
```

This keeps the main repository lean — the bridge and sensitive files are maintained separately.
