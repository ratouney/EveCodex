# DB Module — Data Management

Token storage (TinyDB) + Static Data Export (DuckDB in-memory).

## Token Management

```python
from DB import TokenManager

manager = TokenManager()

# Create token after OAuth login
token = manager.create(
    character_id=12345,
    character_name="YourCharacter",
    access_token="eyJhbGc...",
    refresh_token="refresh_xyz789",
    expires_at=time.time() + 900,  # 15 minutes
)

# Retrieve token
token = manager.get_by_id(12345)
token = manager.get_by_name("YourCharacter")

# Check if expired
if manager.is_expired(token):
    # Refresh using refresh_token
    pass

# Update after refresh
manager.update_tokens(
    character_id=12345,
    access_token="new_access_token",
    refresh_token="new_refresh_token",
    expires_at=time.time() + 900,
)

# List all stored tokens
all_tokens = manager.all()

# Delete token
manager.delete(12345)
```

**Token Schema:**
- `character_id` (int) — Eve character ID, unique
- `character_name` (str) — Eve character name
- `access_token` (str) — Current OAuth access token
- `refresh_token` (str) — OAuth refresh token for renewal
- `expires_at` (float) — Unix timestamp of expiration
- `created_at` (float) — Record creation time
- `updated_at` (float) — Last update time

**Storage:** `tokens.json` (auto-created on first use).

## SDE Data (DuckDB)

Eve Online Static Data Export, loaded into memory at startup.

```python
from DB import SdeLoader

loader = SdeLoader()

# Load all SDE data (102 tables, 553MB)
# ~1-2 seconds on first load, then in-memory
results = loader.load_all()

# Query raw SQL
moons = loader.query("SELECT * FROM mapMoons WHERE solarSystemID = 30000142")

# Get as pandas DataFrame
df = loader.query_df("SELECT * FROM mapPlanets LIMIT 10")

# Check what's loaded
tables = loader.list_tables()

# Close connection
loader.close()
```

**Available tables:** 102 tables from SDE (moons, planets, stargates, types, dogma, etc.)

**Singleton:** One loader instance per process (auto-created).

## Notes

- Tokens: Local-only storage, no encryption. Add layer for production.
- SDE: In-memory DuckDB provides instant queries on 553MB dataset.
- Singleton pattern ensures one database connection.
