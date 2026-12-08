from collections import Counter
from contextlib import closing
from dataclasses import replace
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from backend import create_app, ROOT
from backend.storage.resources import SAMPLES


class ResourceTest(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "resources.sqlite3"
        self.app = create_app(self.path)
        self.client = self.app.test_client()
        self.catalog = self.client.get("/api/resources").json

    def test_migrate_existing_v2_once(self):
        path = self.path.with_name("v2.sqlite3")
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript((ROOT / "backend/storage/schema.sql").read_text(encoding="utf-8"))
            db.execute("CREATE INDEX messages_by_chat ON messages(conversation_id,id)")
            db.execute("PRAGMA user_version=2")
            db.execute("UPDATE settings SET value='39' WHERE key='volume'")
            db.execute("INSERT INTO conversations(title) VALUES ('my study')")
            db.execute("INSERT INTO messages(conversation_id,role,content) VALUES(1,'user','saved question')")
            db.execute("INSERT INTO notes(title) VALUES('my note')")
            db.execute("INSERT INTO tasks(note_id,position,text) VALUES(1,0,'my task')")
            db.execute("INSERT INTO collections(title) VALUES('existing collection')")
        first = create_app(path).test_client()
        second = create_app(path)
        self.assertEqual(first.get("/api/resources").json, second.test_client().get("/api/resources").json)
        self.assertEqual(first.get("/api/system").json["volume"], 39)
        self.assertEqual(first.get("/api/study/chats/1").json[0]["content"], "saved question")
        self.assertEqual(first.get("/api/health").json["schema"], 3)
        with second.extensions["database"].connect() as db:
            self.assertEqual(db.execute("SELECT title,text FROM notes JOIN tasks ON tasks.note_id=notes.id").fetchone(),
                             ("my note","my task"))
            self.assertEqual(db.execute("SELECT title FROM collections WHERE id=1").fetchone()[0], "existing collection")

    def test_collections_download_and_remove(self):
        groups = self.catalog["collections"]
        counts = Counter(i["group"] for i in self.catalog["items"])
        self.assertEqual([counts[g["id"]] for g in groups], [6, 2])
        item = next(i for i in self.catalog["items"] if not i["downloaded"])
        base = f"/api/resources/{item['id']}"
        self.assertEqual(self.client.get(base+"/file").status_code, 404)
        for value in [True, True, False]:
            self.assertEqual(self.client.put(base+"/offline", json={"downloaded":value}).json, {"downloaded":value})
            reopened = create_app(self.path).test_client()
            current = next(i for i in reopened.get("/api/resources").json["items"] if i["id"]==item["id"])
            self.assertIs(current["downloaded"], value)
            with reopened.get(base+"/file") as response:
                self.assertEqual(response.status_code, 200 if value else 404)

    def test_media_byte_ranges(self):
        for kind, filename in [("audio","octave.wav"),("video","motion.mp4")]:
            item = next(i for i in self.catalog["items"] if i["kind"]==kind and i["group"] is None)
            url = f"/api/resources/{item['id']}/file"
            data = (SAMPLES / filename).read_bytes()
            with self.client.get(url,headers={"Range":"bytes=144-255"}) as response:
                self.assertEqual(response.status_code,206)
                self.assertEqual(response.headers["Content-Range"],f"bytes 144-255/{len(data)}")
                self.assertEqual(response.data,data[144:256])
            self.assertEqual(self.client.get(url,headers={"Range":f"bytes={len(data)}-"}).status_code,416)

    def test_catalog_path_is_confined(self):
        item = self.catalog["items"][0]["id"]
        with self.app.extensions["database"].connect() as db:
            db.execute("UPDATE resources SET asset_path=? WHERE id=?", ("../requirements.txt",item))
        self.assertEqual(self.client.get(f"/api/resources/{item}/file").status_code,404)
        self.assertEqual(self.client.get("/api/resources/missing/file").status_code,404)

    def test_join_uses_injected_service(self):
        groups = Mock()
        groups.join.return_value = "unavailable"
        self.app.extensions["sp_one"] = replace(self.app.extensions["sp_one"],groups=groups)
        url = "/api/resources/groups/join"
        self.assertEqual(self.client.post(url,json={"invitation":"  LAB01  "}).json,{"status":"unavailable"})
        self.assertEqual(self.client.post(url,json={"invitation":" "}).status_code,400)
        groups.join.assert_called_once_with("LAB01")
