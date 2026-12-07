import json
import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import Mock

from backend import ROOT, create_app


class StudyTest(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "db.sqlite3"
        self.app = create_app(self.path)
        self.client = self.app.test_client()

    def create(self):
        response = self.client.post("/api/study/chats")
        self.assertEqual(response.status_code, 201)
        return "/api/study/chats/" + str(response.json["id"])

    def test_crud_and_seed_once(self):
        examples = self.client.get("/api/study/chats").json
        self.assertEqual([c["title"] for c in examples], ["Newton's laws", "Friction"])
        chat = self.create()
        self.assertEqual(self.client.get(chat).json, [])
        for row in examples:
            url = "/api/study/chats/" + str(row["id"])
            self.assertEqual(len(self.client.get(url).json), 2)
            self.assertEqual(self.client.delete(url).status_code, 204)
            self.assertEqual(self.client.get(url).status_code, 404)
        reopened = create_app(self.path).test_client()
        self.assertEqual(len(reopened.get("/api/study/chats").json), 1)
        with self.app.extensions["database"].connect() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM messages").fetchone()[0], 0)

    def test_migrate_v1_preserves_user_data(self):
        path = self.path.with_name("old.sqlite3")
        schema = (ROOT / "backend/storage/schema.sql").read_text(encoding="utf-8")
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript(schema)
            db.execute("PRAGMA user_version=1")
            db.execute("INSERT INTO conversations(title) VALUES ('旧笔记')")
            db.execute("INSERT INTO messages(conversation_id,role,content) VALUES (1,'user','旧问题')")
        migrated = create_app(path).test_client()
        self.assertEqual(migrated.get("/api/study/chats/1").json[0]["content"], "旧问题")
        self.assertEqual(len(migrated.get("/api/study/chats").json), 3)

    def test_injected_stream_and_atomic_commit(self):
        ai = Mock()
        ai.reply.return_value = iter(["第一段", "第二段"])
        self.app.extensions["sp_one"] = replace(self.app.extensions["sp_one"], ai=ai)
        chat = self.create()
        question = {"text": "物理问题", "language": "zh-CN"}
        response = self.client.post(chat + "/reply", json=question, buffered=False)
        chunks = iter(response.response)
        self.assertEqual(json.loads(next(chunks)), {"delta": "第一段"})
        self.assertEqual(self.client.get(chat).json, [])
        self.assertEqual([json.loads(frame) for frame in chunks], [
            {"delta": "第二段"}, {"done": True, "title": "物理问题"}])
        ai.reply.assert_called_once_with([{"role": "user", "content": "物理问题"}], "zh-CN")
        self.assertEqual(create_app(self.path).test_client().get(chat).json, [
            {"role": "user", "content": "物理问题"}, {"role": "assistant", "content": "第一段第二段"}])

    def test_interrupted_and_deleted_streams(self):
        chat = self.create()
        question = {"text": "force", "language": "en"}
        interrupted = self.client.post(chat + "/reply", json=question, buffered=False)
        interrupted.close()
        self.assertEqual(self.client.get(chat).json, [])
        late = self.client.post(chat + "/reply", json=question, buffered=False)
        self.client.delete(chat)
        replacement = self.create()
        self.assertIn("error", json.loads(list(late.response)[-1]))
        self.assertEqual(self.client.get(replacement).json, [])

    def test_voice_adapters_and_validation(self):
        mock = Mock(wraps=self.app.extensions["sp_one"].voice)
        self.app.extensions["sp_one"] = replace(self.app.extensions["sp_one"], voice=mock)
        speak = self.client.post("/api/study/voice/speak", json={"text": "合力", "language": "zh-CN"})
        self.assertEqual(speak.json["mode"], "mock")
        mock.speak.assert_called_once_with("合力", "zh-CN")
        stt = self.client.post("/api/study/voice/transcribe?language=en", data=b"sample")
        self.assertEqual(stt.json["text"], "What is net force?")
        mock.transcribe.assert_called_once_with(b"sample", "en")
        self.assertEqual(self.client.post(self.create()+"/reply", json={"text":" "}).status_code, 400)
