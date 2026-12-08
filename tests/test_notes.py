import sqlite3
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from backend import ROOT, create_app
from backend.storage.resources import seed_resources


class NotesTest(TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path=Path(temp.name)/"notes.sqlite3"
        self.app=create_app(self.path)
        self.client=self.app.test_client()

    def test_v3_upgrade_preserves_other_tables_and_existing_note(self):
        path=self.path.with_name("v3.sqlite3")
        with closing(sqlite3.connect(path)) as db, db:
            db.executescript((ROOT/"backend/storage/schema.sql").read_text(encoding="utf-8"))
            seed_resources(db)
            db.execute("UPDATE resources SET downloaded=1 WHERE title='Class Worksheet'")
            db.execute("UPDATE settings SET value='37' WHERE key='brightness'")
            db.execute("INSERT INTO conversations(title) VALUES ('My forces')")
            db.execute("INSERT INTO messages(conversation_id,role,content) VALUES(1,'user','My question')")
            db.execute("INSERT INTO notes(title,body) VALUES ('Old note','Old body')")
            db.execute("INSERT INTO tasks(note_id,position,text,done) VALUES(1,0,'Old task',1)")
            db.execute("PRAGMA user_version=3")
        for _ in range(2):
            api=create_app(path).test_client()
            self.assertEqual(api.get("/api/health").json["schema"],4)
            self.assertEqual(api.get("/api/system").json["brightness"],37)
            self.assertEqual(api.get("/api/study/chats/1").json[0]["content"],"My question")
            self.assertTrue(next(i for i in api.get("/api/resources").json["items"] if i["title"]=="Class Worksheet")["downloaded"])
            self.assertEqual(len(api.get("/api/notes").json),2)
            old=api.get("/api/notes/1").json
            self.assertEqual(old["body"],"Old body")
            self.assertEqual(old["tasks"],[{"key":"task-1","done":True,"text":"Old task"}])

    def test_seed_and_atomic_task_crud(self):
        plan=self.client.get("/api/notes/1").json
        self.assertEqual(plan["title"],"Study Plan")
        self.assertEqual([t["text"] for t in plan["tasks"]],["Review Newton's laws","Finish Chapter 3"])
        self.assertGreater(len(plan["strokes"]),5)
        for stroke in plan["strokes"]:
            self.assertEqual(stroke["tool"],"pen")
            self.assertTrue(all(0<=v<=1 for point in stroke["points"] for v in point))
        created=self.client.post("/api/notes",json={"title":"Practice"})
        self.assertEqual(created.status_code,201)
        doc=created.json
        url="/api/notes/"+str(doc["id"])
        def save():
            response=self.client.put(url,json=doc)
            self.assertEqual(response.status_code,200)
            doc.update(response.json)
        doc.update(body="Work on friction",tasks=[{"key":"a","text":"Read","done":False},{"key":"b","text":"Draw","done":False}])
        save()
        doc["tasks"][1].update(text="Sketch",done=True)
        doc["tasks"].reverse()
        save()
        self.assertEqual(self.client.get(url).json["tasks"],doc["tasks"])
        doc["tasks"].pop()
        save()
        self.assertEqual(create_app(self.path).test_client().get(url).json["tasks"],doc["tasks"])
        self.assertEqual(self.client.delete(url).status_code,204)
        self.assertEqual(self.client.get(url).status_code,404)
        with self.app.extensions["database"].connect() as db:
            self.assertEqual(db.execute("SELECT count(*) FROM tasks WHERE note_id=?",(doc["id"],)).fetchone()[0],0)

    def test_validation_and_concurrent_save(self):
        url="/api/notes/1"
        original=self.client.get(url).json
        for invalid in [{"tasks":[{"key":"a","text":"x","done":1}]},
                        {"tasks":[original["tasks"][0]]*2},{"title":None},{"revision":False},
                        {"strokes":[{"tool":"pen","points":[[1.01,0]]}]},
                        {"strokes":[{"tool":"erase","points":[]}]}]:
            self.assertEqual(self.client.put(url,json={**original,**invalid}).status_code,400)
        self.assertEqual(self.client.get(url).json,original)
        change={**original,"body":"new text"}
        ack=self.client.put(url,json=change).json
        self.assertEqual(self.client.put(url,json=change).json,ack)
        self.assertEqual(self.client.put(url,json={**original,"body":"stale"}).status_code,409)
        self.assertEqual(self.client.get(url).json["body"],"new text")
