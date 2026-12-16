# EveCodex

Eve Online local data management library. Rebuilding with clean architecture.

## Project Structure

- **DB/** — Token management and data persistence
  - `token_manager.py` — TokenManager ORM for OAuth tokens
  - `sde_loader.py` — DuckDB in-memory Static Data Export loader
  - `tokens.json` — Local token storage (auto-created)
- **SDE/** — Eve Online Static Data Export (fetched on demand, ~553MB)
- **scripts/** — Utility scripts
  - `update_sde.py` — Download/update SDE from official servers

## Setup

```bash
pip install -r requirements.txt
python scripts/update_sde.py      # Download SDE (~5-10 min first time)
```

## First Run

1. Install dependencies: `pip install -r requirements.txt`
2. Download SDE: `python scripts/update_sde.py` (~553MB, takes ~5-10 min)
3. Run application

## Usage

See `DB/README.md` for token management and SDE query APIs.

See `scripts/README.md` for utility scripts.
