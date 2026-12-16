# Documentation

## Environment Variables

Create `.env` file for local development:

```env
# Eve Online OAuth
EVE_CLIENT_ID=4d7c32ec9be443749b90372dc9d04c4d
EVE_CLIENT_SECRET=eat_27LfXyIJE4vhLVsMTWlr8b8Vl9b8YsQk8_sH5Qu
EVE_CALLBACK_URL=http://localhost:8899/callback

# Database
DB_PATH=./DB
SDE_PATH=./SDE

# Server (optional)
SERVER_PORT=8899
SERVER_HOST=localhost
DEBUG=false
```

### Required Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `EVE_CLIENT_ID` | OAuth client ID from Eve Developer Portal | `4d7c32ec...` |
| `EVE_CLIENT_SECRET` | OAuth client secret (keep secret) | `eat_27Lf...` |
| `EVE_CALLBACK_URL` | OAuth callback URL for token exchange | `http://localhost:8899/callback` |

### Optional Variables

| Variable | Purpose | Default |
|----------|---------|---------|
| `DB_PATH` | Path to token database directory | `./DB` |
| `SDE_PATH` | Path to Static Data Export directory | `./SDE` |
| `SERVER_PORT` | Server listen port | `8899` |
| `SERVER_HOST` | Server listen address | `localhost` |
| `DEBUG` | Enable debug logging | `false` |

## Database Schemas

### TinyDB: tokens.json

**Table: tokens**

| Column | Type | Notes |
|--------|------|-------|
| `character_id` | int | Eve character ID (unique) |
| `character_name` | str | Eve character name |
| `access_token` | str | OAuth access token (15 min expiry) |
| `refresh_token` | str | OAuth refresh token for renewal |
| `expires_at` | float | Unix timestamp of access token expiration |
| `created_at` | float | Record creation timestamp |
| `updated_at` | float | Last token refresh timestamp |

**Example record:**
```json
{
  "character_id": 2112625428,
  "character_name": "ExampleCharacter",
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh_token": "refresh_xyz789",
  "expires_at": 1702806000.5,
  "created_at": 1702805100.0,
  "updated_at": 1702805100.0
}
```

### DuckDB: SDE Tables (102 total)

**Large Tables (reference)**

| Table | Records | Purpose |
|-------|---------|---------|
| `mapMoons` | 344,457 | Moon locations, attributes |
| `mapPlanets` | 68,407 | Planet locations, resources |
| `mapAsteroidBelts` | 40,928 | Asteroid belt data |
| `typeDogma` | 26,858 | Item type modifiers/bonuses |
| `planetResources` | 25,798 | Planetary resource types |

**Common Tables**

| Table | Records | Purpose |
|-------|---------|---------|
| `mapStargates` | 13,978 | Stargate connections |
| `npcCharacters` | 11,393 | NPC character data |
| `typeMaterials` | 9,555 | Material composition |
| `mapSolarSystems` | 8,490 | Solar system data |
| `dogmaEffects` | 3,422 | Item effects/modifiers |
| `blueprints` | 5,082 | Blueprint definitions |

**Example Query:**

```python
from DB import SdeLoader

loader = SdeLoader()
loader.load_all()

# Get all moons in a system
moons = loader.query(
    "SELECT * FROM mapMoons WHERE solarSystemID = 30000142"
)

# Count planets with resources
result = loader.query("""
    SELECT COUNT(*) FROM mapPlanets p
    JOIN planetResources pr ON p._key = pr.planetID
""")
```

**Schema Note:** Each JSONL file becomes one table. Field names preserve Eve Online naming convention (camelCase IDs: `solarSystemID`, `typeID`, etc.). All tables indexed automatically by `_key` field.

## Configuration Files

### .env vs .env.example

- `.env` — local secrets (never commit, in .gitignore)
- `.env.example` — template with empty/placeholder values (commit this)

Both files must have identical keys. Add new variables to both files simultaneously.

## Dependencies

See `requirements.txt`:

```
tinydb==4.10.0        # Token storage
duckdb==1.1.3         # In-memory SDE queries
```

Install: `pip install -r requirements.txt`

## First Run

1. Set up `.env` with Eve OAuth credentials
2. `pip install -r requirements.txt`
3. Run application — SdeLoader initializes on first use, loads SDE into memory (~1-2s)
4. OAuth flow creates first token entry in `tokens.json`
