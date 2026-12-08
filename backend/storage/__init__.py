import json
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

from .notes import migrate_notes
from .resources import seed_resources
from .study import seed_study


class Database:
    def __init__(self, path: Path):
        self.path = path

    @contextmanager
    def connect(self):
        with closing(sqlite3.connect(self.path)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")
            with connection:
                yield connection

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        schema = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version == 0:
                for statement in schema.split(";"):
                    if statement.strip():
                        db.execute(statement)
                version = 1
            if version == 1:
                seed_study(db)
                db.execute("CREATE INDEX messages_by_chat ON messages(conversation_id, id)")
                version = 2
            if version == 2:
                seed_resources(db)
                version = 3
            if version == 3:
                migrate_notes(db)
                db.execute("PRAGMA user_version = 4")
            elif version != 4:
                raise RuntimeError(f"Unsupported database schema {version}")

    def settings(self):
        with self.connect() as db:
            return {key: json.loads(value) for key, value in db.execute("SELECT key, value FROM settings")}

    def set_setting(self, key, value):
        with self.connect() as db:
            result = db.execute("UPDATE settings SET value = ? WHERE key = ?", (json.dumps(value), key))
            if result.rowcount != 1:
                raise KeyError(key)
