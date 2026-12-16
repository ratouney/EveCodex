# Architecture

Eve Online local data management library.

## Project Structure

```
EveCodex/
├── DB/                          # Data management layer
│   ├── token_manager.py        # OAuth token storage (TinyDB)
│   ├── sde_loader.py           # Static Data Export loader (DuckDB)
│   ├── __init__.py             # Module exports
│   └── test_*.py               # Test suites
├── SDE/                         # Static Data Export (553MB, 102 tables)
│   └── *.jsonl                 # Eve Online reference data
├── requirements.txt            # Python dependencies
├── AGENTS.md                   # Agent specifications
├── README.md                   # Quick start
├── ARCHITECTURE.md             # This file
└── DOCUMENTATION.md            # Configuration & schema docs
```

## Modules

### DB Module

**Token Management** (`token_manager.py`)
- `Token` dataclass — OAuth token record
- `TokenManager` ORM — CRUD operations, expiration tracking
- Storage: TinyDB (`tokens.json`)
- One entry per character, expandable schema

**SDE Loader** (`sde_loader.py`)
- `SdeLoader` singleton — in-memory query engine
- Storage: DuckDB (`:memory:`)
- 102 tables from Static Data Export
- Raw SQL + pandas DataFrame queries

## Data Flow

```
Eve OAuth API
    ↓
TokenManager.create()  → tokens.json (TinyDB)
    ↓
App retrieves access_token for queries
    ↓
ESI API calls + SdeLoader.query()
    ↓
Application logic
```

## Technology Stack

- **Python 3.14** — runtime
- **TinyDB 4.10.0** — token persistence
- **DuckDB 1.1.3** — in-memory analytics, SDE queries
- **Ruff** — code formatting

## Design Decisions

1. **TinyDB for tokens** — small dataset (~100 entries), simple KV storage, local-only
2. **DuckDB for SDE** — 553MB in-memory, fast queries, SQL interface, columnar efficiency
3. **Singleton SdeLoader** — one database connection, shared across app
4. **JSONL import** — no transformation layer, direct DuckDB read
5. **Modular separation** — token (user data) vs SDE (reference data) decoupled

## Scaling Notes

- **Tokens** → TinyDB fine for local development; add encryption/migration for production
- **SDE** → DuckDB loads in ~1s; queries instant on 344K+ records
- **Relations** — planned for future (character metadata, skill training, assets)

## Monorepo

Single repo, single-concern modules:
- DB module handles all persistence
- No cross-module dependencies
- Each module independently testable
