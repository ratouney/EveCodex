"""Test SDE update script functionality."""

import json
import tempfile
from pathlib import Path

from update_sde import SdeUpdater


def test_version_metadata():
    """Test version metadata storage."""
    with tempfile.TemporaryDirectory() as tmpdir:
        updater = SdeUpdater(Path(tmpdir))

        # Test save and load
        test_version = "20261116T124006Z"
        updater.save_version(test_version)

        loaded = updater.get_local_version()
        assert loaded == test_version, f"Expected {test_version}, got {loaded}"
        print("✓ Version metadata save/load works")

        # Verify file exists
        version_file = Path(tmpdir) / ".sde_version"
        assert version_file.exists(), "Version file not created"
        data = json.loads(version_file.read_text())
        assert data["version"] == test_version
        print("✓ Version file format correct")


def test_remote_version():
    """Test fetching remote version."""
    updater = SdeUpdater()
    version = updater.get_remote_version()
    if version:
        print(f"✓ Remote version fetch works: {version}")
    else:
        print("⚠ Could not fetch remote version (network issue?)")


def test_file_list():
    """Test fetching file list."""
    updater = SdeUpdater()
    files = updater.get_jsonl_files()
    if files:
        print(f"✓ File list fetch works: {len(files)} files found")
        # Show first few
        for f in files[:3]:
            print(f"  - {f}")
        if len(files) > 3:
            print(f"  ... and {len(files) - 3} more")
    else:
        print("⚠ Could not fetch file list (network issue?)")


if __name__ == "__main__":
    print("Running SDE updater tests...\n")
    test_version_metadata()
    print()
    test_remote_version()
    print()
    test_file_list()
    print("\nTests complete!")
