from pathlib import Path

import duckdb


class SdeLoader:
    _instance = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self._db = duckdb.connect(":memory:")
        self.sde_path = Path(__file__).parent.parent / "SDE"
        self.tables_loaded = set()

    @property
    def db(self):
        if self._db is None:
            self._db = duckdb.connect(":memory:")
        return self._db

    def load_table(self, table_name: str) -> bool:
        """Load single JSONL file. Returns True if loaded, False if already loaded."""
        if table_name in self.tables_loaded:
            return False

        file_path = self.sde_path / f"{table_name}.jsonl"
        if not file_path.exists():
            raise FileNotFoundError(f"SDE file not found: {file_path}")

        self.db.execute(f"""
            CREATE TABLE IF NOT EXISTS {table_name} AS
            SELECT * FROM read_json_auto('{file_path}', union_by_name=true)
        """)
        self.tables_loaded.add(table_name)
        return True

    def load_all(self) -> dict:
        """Load all JSONL files. Returns {table_name: record_count}."""
        jsonl_files = sorted(self.sde_path.glob("*.jsonl"))
        results = {}

        for file_path in jsonl_files:
            table_name = file_path.stem
            try:
                self.load_table(table_name)
                count = self.db.execute(
                    f"SELECT COUNT(*) as cnt FROM {table_name}"
                ).fetchall()[0][0]
                results[table_name] = count
            except (FileNotFoundError, duckdb.CatalogException, ValueError) as e:
                results[table_name] = f"Error: {e!s}"

        return results

    def query(self, sql: str):
        """Execute raw SQL query."""
        return self.db.execute(sql).fetchall()

    def query_df(self, sql: str):
        """Execute query and return as pandas DataFrame."""
        return self.db.execute(sql).df()

    def table_exists(self, table_name: str) -> bool:
        """Check if table exists."""
        return table_name in self.tables_loaded

    def list_tables(self) -> list:
        """List all loaded tables."""
        return sorted(self.tables_loaded)

    def close(self):
        """Close database connection."""
        if self._db:
            self._db.close()
            self._db = None
