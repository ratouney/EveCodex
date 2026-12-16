#!/usr/bin/env python3
"""Update Eve Online Static Data Export from sde.evetech.net."""

import json
import shutil
import sys
import tempfile
from pathlib import Path

import requests
from tqdm import tqdm


class SdeUpdater:
    BASE_URL = "https://sde.evetech.net/tranquility/latest"
    MANIFEST_FILE = "_manifest"

    def __init__(self, sde_path: Path | None = None):
        if sde_path is None:
            sde_path = Path(__file__).parent.parent / "SDE"
        self.sde_path = Path(sde_path)
        self.sde_path.mkdir(parents=True, exist_ok=True)
        self.version_file = self.sde_path / ".sde_version"

    def get_local_version(self) -> str | None:
        """Get locally stored SDE version."""
        if self.version_file.exists():
            try:
                data = json.loads(self.version_file.read_text())
                return data.get("version")
            except (json.JSONDecodeError, KeyError):
                return None
        return None

    def get_remote_version(self) -> str | None:
        """Get remote version from redirect location."""
        try:
            url = f"{self.BASE_URL}/categories.jsonl"
            # Allow redirects to follow
            response = requests.head(url, timeout=10, allow_redirects=False)
            if response.status_code in (301, 302, 303, 307, 308):
                # Extract version from location header
                location = response.headers.get("Location", "")
                # Location looks like: /tranquility/20261216T110833Z/categories.jsonl
                parts = location.split("/")
                if len(parts) >= 3:
                    return parts[2]  # version timestamp
            return None
        except requests.RequestException as e:
            print(f"✗ Failed to fetch remote version: {e}")
            return None

    def get_jsonl_files(self) -> list[str]:
        """Get list of JSONL files from existing SDE or hardcoded list."""
        # Hardcoded list of common SDE tables (can be expanded)
        common_files = [
            "accountingEntryTypes",
            "agentTypes",
            "agentsInSpace",
            "ancestries",
            "appliedProximityEffects",
            "archetypes",
            "bloodlines",
            "blueprints",
            "categories",
            "certificates",
            "characterAttributes",
            "characterTitles",
            "cloneGrades",
            "compressibleTypes",
            "contrabandTypes",
            "controlTowerResources",
            "corporationActivities",
            "corporationRoleGroups",
            "corporationRoles",
            "dbuffCollections",
            "dogmaAttributeCategories",
            "dogmaAttributes",
            "dogmaEffects",
            "dogmaUnits",
            "dungeons",
            "dynamicItemAttributes",
            "factionStarbases",
            "graphicIDs",
            "groupIDs",
            "iconIDs",
            "industryActivities",
            "industryActivityDuration",
            "industryActivityMaterials",
            "industryActivityProbabilities",
            "industryActivityProducts",
            "industryActivityRaceRequirements",
            "industryActivitySkills",
            "industryBlueprints",
            "industryInstallationTypes",
            "industryModifierSources",
            "industryTargetFilters",
            "mapConstellations",
            "mapAsteroidBelts",
            "mapCelestials",
            "mapDenormalize",
            "mapJumps",
            "mapLandmarks",
            "mapMoons",
            "mapPlanets",
            "mapRegions",
            "mapSecondarySuns",
            "mapSolarSystems",
            "mapStargates",
            "mapStars",
            "marketGroups",
            "materials",
            "npcCharacters",
            "npcCorporationDivisionsTraits",
            "npcCorporationResearchFields",
            "npcCorporations",
            "npcCorporationTrades",
            "npcStations",
            "planetResources",
            "races",
            "ramActivities",
            "ramAssemblyLineTypeDetailPerCategory",
            "ramAssemblyLineTypeDetailPerGroup",
            "ramAssemblyLineTypes",
            "ramTypeRequirements",
            "regions",
            "scholarships",
            "shipTreeElements",
            "shipTreeFactions",
            "shipTreeGroups",
            "skinLicenses",
            "skins",
            "sovereigntyStructures",
            "stationOperations",
            "stationServices",
            "typeBonus",
            "typeDogma",
            "typeMaterials",
            "universe",
        ]
        return sorted([f"{name}.jsonl" for name in common_files])

    def download_file(
        self, filename: str, dest_path: Path, show_progress: bool = True
    ) -> bool:
        """Download single JSONL file. Returns False for 404, True for success."""
        url = f"{self.BASE_URL}/{filename}"
        try:
            response = requests.get(url, stream=True, timeout=30)
            if response.status_code == 404:
                return False  # File not in this release, skip silently
            response.raise_for_status()

            total_size = int(response.headers.get("content-length", 0))

            if show_progress and total_size > 0:
                pbar = tqdm(
                    total=total_size,
                    unit="B",
                    unit_scale=True,
                    desc=filename,
                    ncols=80,
                )
                with open(dest_path, "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
                pbar.close()
            else:
                dest_path.write_bytes(response.content)

            return True
        except requests.RequestException as e:
            print(f"✗ Failed to download {filename}: {e}")
            return False

    def save_version(self, version: str) -> None:
        """Save version metadata."""
        data = {"version": version}
        self.version_file.write_text(json.dumps(data, indent=2))

    def update(self) -> bool:
        """Check and update SDE if needed."""
        print("Checking SDE version...")

        local_version = self.get_local_version()
        remote_version = self.get_remote_version()

        if not remote_version:
            print("✗ Could not fetch remote version")
            return False

        if local_version == remote_version:
            print(f"✓ SDE up to date (version {remote_version})")
            return True

        if local_version:
            print(f"  Local:  {local_version}")
            print(f"  Remote: {remote_version}")
            print("Updating SDE...")
        else:
            print(f"  Downloading initial SDE (version {remote_version})...")

        files = self.get_jsonl_files()
        if not files:
            print("✗ Could not fetch file list")
            return False

        # Download to temp folder first
        with tempfile.TemporaryDirectory() as tmpdir:
            tmpdir_path = Path(tmpdir)
            skipped = 0
            downloaded = 0

            for filename in files:
                dest = tmpdir_path / filename
                result = self.download_file(filename, dest)
                if result:
                    downloaded += 1
                else:
                    skipped += 1

            print(
                f"\n✓ Downloaded {downloaded} files, skipped {skipped} (not in release)"
            )

            # Move files to SDE folder
            print("\nExtracting files...")
            for file_path in tmpdir_path.glob("*.jsonl"):
                dest = self.sde_path / file_path.name
                shutil.move(str(file_path), str(dest))

        self.save_version(remote_version)
        print(f"✓ SDE updated to version {remote_version}")
        return True


def main():
    """Main entry point."""
    updater = SdeUpdater()
    success = updater.update()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
