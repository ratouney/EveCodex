import tempfile
import time
from pathlib import Path

from token_manager import TokenManager


def test_token_manager():
    # Use temp file for testing
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test_tokens.json"
        manager = TokenManager(str(db_path))

        # Test create
        now = time.time()
        expires_at = now + 900  # 15 minutes
        token = manager.create(
            character_id=12345,
            character_name="TestCharacter",
            access_token="access_abc123",
            refresh_token="refresh_xyz789",
            expires_at=expires_at,
        )
        assert token.character_id == 12345
        assert token.character_name == "TestCharacter"
        print("✓ Create token")

        # Test get_by_id
        retrieved = manager.get_by_id(12345)
        assert retrieved is not None
        assert retrieved.character_id == 12345
        print("✓ Get by ID")

        # Test get_by_name
        retrieved = manager.get_by_name("TestCharacter")
        assert retrieved is not None
        assert retrieved.character_name == "TestCharacter"
        print("✓ Get by name")

        # Test is_expired (should not be expired)
        assert not manager.is_expired(token)
        print("✓ Not expired check")

        # Test is_expired (create expired token)
        expired_token = manager.create(
            character_id=54321,
            character_name="ExpiredChar",
            access_token="expired_token",
            refresh_token="expired_refresh",
            expires_at=now - 100,  # Already expired
        )
        assert manager.is_expired(expired_token)
        print("✓ Expired check")

        # Test update_tokens
        new_access = "new_access_token"
        new_refresh = "new_refresh_token"
        new_expires = now + 1800
        updated = manager.update_tokens(12345, new_access, new_refresh, new_expires)
        assert updated is not None
        assert updated.access_token == new_access
        assert updated.refresh_token == new_refresh
        print("✓ Update tokens")

        # Test all
        all_tokens = manager.all()
        assert len(all_tokens) == 2
        print("✓ Get all tokens")

        # Test delete
        success = manager.delete(12345)
        assert success
        assert manager.get_by_id(12345) is None
        print("✓ Delete token")

        manager.close()
        print("\nAll tests passed! ✓")


if __name__ == "__main__":
    test_token_manager()
