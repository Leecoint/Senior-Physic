import json
from uuid import uuid4


def force_diagram():
    # Each path, including the letterforms, uses the same 700 x 500 drawing plane.
    paths = [
        [(105,304),(596,304)], [(246,303),(246,184),(406,184),(406,303),(246,303)],
        [(327,391),(327,97)], [(314,119),(327,97),(340,119)],
        [(327,239),(536,239)], [(514,226),(536,239),(514,252)],
        [(313,370),(327,391),(340,370)],
        [(351,113),(358,85),(371,113),(378,85)],  # N
        [(549,251),(555,223),(575,223)], [(552,236),(568,236)],  # F
        [(357,388),(361,368),(361,378),(368,369),(373,370),(370,388),(375,374),(382,369),(386,372),(382,388)],
        [(405,370),(399,368),(392,376),(390,384),(394,388),(402,382),(406,370),(400,395),(395,400),(387,398)],
    ]
    return [{"tool":"pen", "points":[[x/700, y/500] for x, y in path]} for path in paths]


def migrate_notes(db):
    db.execute("ALTER TABLE notes ADD COLUMN revision INTEGER NOT NULL DEFAULT 0")
    db.execute("ALTER TABLE tasks ADD COLUMN client_key TEXT")
    db.execute("UPDATE tasks SET client_key='task-' || id")
    db.execute("CREATE UNIQUE INDEX tasks_per_note ON tasks(note_id,client_key)")
    note = db.execute("INSERT INTO notes(title,strokes) VALUES (?,?)",
                      ("Study Plan", json.dumps(force_diagram()))).lastrowid
    for position, text in enumerate(["Review Newton's laws", "Finish Chapter 3"]):
        db.execute("INSERT INTO tasks(note_id,position,text,client_key) VALUES(?,?,?,?)",
                   (note, position, text, uuid4().hex))


def snapshot(db, note):
    row = db.execute("SELECT title,body,strokes,updated_at,revision FROM notes WHERE id=?", (note,)).fetchone()
    if row is None:
        return None
    tasks = db.execute("SELECT client_key,text,done FROM tasks WHERE note_id=? ORDER BY position,id", (note,))
    return {"id":note, "title":row[0], "body":row[1], "strokes":json.loads(row[2]),
            "updated_at":row[3], "revision":row[4],
            "tasks":[{"key":key,"text":text,"done":bool(done)} for key,text,done in tasks]}


def write_note(db, note, data):
    db.execute("""UPDATE notes SET title=?,body=?,strokes=?,revision=revision+1,
                  updated_at=CURRENT_TIMESTAMP WHERE id=?""",
               (data["title"], data["body"], json.dumps(data["strokes"], separators=(",",":")), note))
    keys = {task["key"] for task in data["tasks"]}
    old = db.execute("SELECT client_key FROM tasks WHERE note_id=?", (note,)).fetchall()
    db.executemany("DELETE FROM tasks WHERE note_id=? AND client_key=?", [(note,key) for key, in old if key not in keys])
    for position, task in enumerate(data["tasks"]):
        values = (position,task["text"],task["done"],note,task["key"])
        updated = db.execute("UPDATE tasks SET position=?,text=?,done=? WHERE note_id=? AND client_key=?", values)
        if not updated.rowcount:
            db.execute("INSERT INTO tasks(position,text,done,note_id,client_key) VALUES(?,?,?,?,?)", values)
