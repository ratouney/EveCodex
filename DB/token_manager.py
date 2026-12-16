import time
from dataclasses import dataclass
from pathlib import Path

from tinydb import Query, TinyDB


@dataclass
class Token:
    character_id: int
    character_name: str
    access_token: str
    refresh_token: str
    expires_at: float
    created_at: float
    updated_at: float

    def to_dict(self):
        return {
            "character_id": self.character_id,
            "character_name": self.character_name,
            "access_token": self.access_token,
            "refresh_token": self.refresh_token,
            "expires_at": self.expires_at,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @staticmethod
    def from_dict(data):
        return Token(**data)


class TokenManager:
    def __init__(self, db_path: str | None = None):
        if db_path is None:
            db_path = Path(__file__).parent / "tokens.json"
        self.db = TinyDB(db_path)
        self.tokens_table = self.db.table("tokens")
        self.query = Query()

    def create(
        self,
        character_id: int,
        character_name: str,
        access_token: str,
        refresh_token: str,
        expires_at: float,
    ) -> Token:
        now = time.time()
        token_data = {
            "character_id": character_id,
            "character_name": character_name,
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at,
            "created_at": now,
            "updated_at": now,
        }
        self.tokens_table.insert(token_data)
        return Token.from_dict(token_data)

    def get_by_id(self, character_id: int) -> Token | None:
        result = self.tokens_table.get(self.query.character_id == character_id)
        return Token.from_dict(result) if result else None

    def get_by_name(self, character_name: str) -> Token | None:
        result = self.tokens_table.get(self.query.character_name == character_name)
        return Token.from_dict(result) if result else None

    def update_tokens(
        self,
        character_id: int,
        access_token: str,
        refresh_token: str,
        expires_at: float,
    ) -> Token | None:
        token = self.get_by_id(character_id)
        if not token:
            return None

        updated_data = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at,
            "updated_at": time.time(),
        }
        self.tokens_table.update(updated_data, self.query.character_id == character_id)
        return self.get_by_id(character_id)

    def delete(self, character_id: int) -> bool:
        return bool(self.tokens_table.remove(self.query.character_id == character_id))

    def all(self) -> list[Token]:
        return [Token.from_dict(doc) for doc in self.tokens_table.all()]

    def is_expired(self, token: Token) -> bool:
        return time.time() >= token.expires_at

    def close(self):
        self.db.close()
