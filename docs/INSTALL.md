# Partner 27 Installation

## Quick Start

```bash
./partner27.sh
```

The script creates the venv (once), installs dependencies (once), and runs the engine.

---

## Manual Setup

If you want to use the venv interactively:

```bash
# 1. Create the venv (if it doesn't exist)
python3 -m venv .venv

# 2. Activate it
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the engine
./partner27.sh
```

---

## Dependencies

Installed via `requirements.txt`:

- `chess` — board representation
- `PyYAML` — config parsing
- `requests` — HTTP calls
- `backoff` — retry logic
- `rich` — terminal UI

---

## Running the Engine

| Platform | Command |
|---|---|
| macOS / Linux | `./partner27.sh` |
| Windows | `ChessEngine.cmd` |
| Direct (venv active) | `python driver.py` |

---

## Private Directory

The `private/` directory contains files that are git-ignored:

| File | Purpose |
|---|---|
| `lichess.token` | Lichess OAuth2 authentication token |
| `openings.bin` | Opening book (Polyglot format) |

This directory is intentionally excluded from git and should not be committed.

You will find awesome opening books on [ChrisWhittington/polyglot-books GitHub repo](https://github.com/ChrisWhittington/polyglot-books)

---

## Lichess Bridge

See [LICHESS-BOT.md](LICHESS-BOT.md) for setup.
