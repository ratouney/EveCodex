# Scripts

Utility scripts for managing application data.

## update_sde.py

Update Eve Online Static Data Export from official servers.

**Usage:**
```bash
python scripts/update_sde.py
```

**Behavior:**
- Checks local SDE version (stored in `SDE/.sde_version`)
- Compares with latest version from `sde.evetech.net`
- If up-to-date: displays version message
- If outdated: downloads new tables with progress bar
- Files extracted to `SDE/` folder automatically

**Example output:**
```
Checking SDE version...
  Local:  20261209T090000Z
  Remote: 20261216T110833Z
Updating SDE...
categories.jsonl: 100%|████████| 11.2 kB/11.2 kB [00:01<00:00, 10.5 kB/s]
mapMoons.jsonl: 100%|████████| 214 MB/214 MB [02:30<00:00, 1.4 MB/s]
...
✓ SDE updated to version 20261216T110833Z
```

## Notes

- SDE folder ignored in git (run update script to fetch)
- Download takes ~5-10 minutes for full SDE (~553MB)
- Files decompressed automatically by requests library
