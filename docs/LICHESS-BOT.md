# Lichess Bot Integration

## Overview

This directory contains the [lichess-bot](https://github.com/lichess-bot-devs/lichess-bot) bridge — a tool that connects a UCI chess engine to Lichess.org.

**Important:** Lichess-bot **runs** the engine (Partner 27), not the other way around. Partner 27 is a UCI chess engine that responds to UCI commands from lichess-bot.

---

## Directory Structure

Assuming you've set up the project at `<project_root>/`:

```
<project_root>/
├── driver.py              # Chess engine (UCI protocol)
├── partner27.sh           # Shell wrapper (creates venv, runs engine)
├── requirements.txt       # Python dependencies for engine
├── lichess-bot/           # Lichess bridge (gitignored)
│   ├── config.yml         # Bot configuration
│   ├── lichess-bot.py     # Entry point
│   └── requirements.txt   # Bridge dependencies
├── private/               # Sensitive files (gitignored)
│   ├── lichess.token      # OAuth token
│   └── openings.bin       # Opening book (Polyglot format)
└── .gitignore
```

---

## Installation

### Step 1: Install lichess-bot

The `lichess-bot/` directory contains the bridge. It is **gitignored** (listed in `.gitignore`) and should not be committed. Install it as a submodule or clone:

#### Option 1: Git Submodule (recommended)

```bash
cd <project_root>
git submodule add https://github.com/lichess-bot-devs/lichess-bot.git lichess-bot
```

#### Option 2: Clone and move

```bash
cd /tmp
git clone https://github.com/lichess-bot-devs/lichess-bot.git
mv lichess-bot <project_root>/lichess-bot
rm -rf /tmp/lichess-bot
```

### Step 2: Install Python dependencies

```bash
cd <project_root>/lichess-bot
pip3 install --break-system-packages -r requirements.txt
```

This installs: `chess`, `PyYAML`, `requests`, `backoff`, `rich`.

### Step 3: Configure

The configuration file `config.yml` is already set up. Key settings:

```yaml
token: "YOUR_LICHESS_TOKEN"    # From private/lichess.token
engine:
  dir: "."                            # lichess-bot directory
  name: "../partner27.sh"             # Engine script (parent directory)
  working_dir: ".."                   # Where engine looks for files (parent dir)
  protocol: "uci"                     # UCI protocol
  ponder: false                       # Engine doesn't ponder
challenge:
  variants: ["standard"]              # Only regular chess
  time_controls: ["blitz", "rapid"]   # No bullet, no correspondence
  concurrency: 2                      # 2 games max
  games_reserved_for_humans: 1        # Reserve 1 slot for humans
  preference: "human"                 # Prioritize human challengers
```

---

## Running the Bot

### Launch

```bash
cd <project_root>/lichess-bot
python3 lichess-bot.py
```

### Expected Output

```
INFO     Engine configuration OK
INFO     Welcome Partner27!
INFO     You're now connected to https://lichess.org/ and awaiting challenges.
```

The bot will automatically accept challenges matching:
- **Variant:** Standard chess only (no Chess960, no variants)
- **Time control:** Blitz and Rapid (no bullet, no correspondence)
- **Max base time:** 1800 seconds (30 minutes)
- **Max increment:** 20 seconds

### Stopping

Press `Ctrl+C` to quit, or:

```bash
pkill -f lichess-bot.py
```

---

## How It Works

```
┌─────────────┐     UCI Commands      ┌──────────────┐
│  Lichess    │ ────────────────────▶ │  Partner 27  │
│  .org       │                       │  (engine)    │
│             │ ◀──────────────────── │              │
│  Human      │     Chess Moves       └──────────────┘
│  Opponent   │
└─────────────┘
```

1. **lichess-bot** connects to Lichess.org and receives challenges
2. When a game starts, lichess-bot launches **partner27.sh** as a UCI engine
3. **partner27.sh** creates/activates a Python virtual environment and runs `driver.py`
4. **driver.py** (the engine) communicates via UCI protocol:
   - Receives `position` commands (board state)
   - Receives `go` commands (start searching)
   - Returns `bestmove` commands (chosen move)
5. lichess-bot sends the move back to Lichess.org

### Opening Book

Partner 27 has an internal Polyglot opening book (`private/openings.bin`). When lichess-bot sends a `go` command, the engine:
1. Checks if the current position exists in the book
2. If found, returns the best (highest weight) move immediately
3. If not found, runs its negamax search with alpha-beta pruning (depth 6)

The book is managed by Partner 27 internally — **no polyglot configuration is needed in lichess-bot's config**.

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

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'chess'"
Install the dependencies:
```bash
cd lichess-bot
pip3 install --break-system-packages -r requirements.txt
```

### "KeyError: 'move overhead'"
This means the engine doesn't support UCI options. Partner 27 doesn't implement `setoption` — remove `uci_options` from `config.yml`.

### Engine not responding
Verify partner27.sh is executable:
```bash
chmod +x ../partner27.sh
```

### Opening book not loading
Ensure `private/openings.bin` exists in the partner27 directory (parent of lichess-bot).
