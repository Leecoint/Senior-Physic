from time import time_ns


def seed_study(db):
    examples = [
        ("Friction", "What is kinetic friction?",
         r"Its magnitude is proportional to the normal force: \(f_k=\mu_k N\)."),
        ("Newton's laws", "Why does an object accelerate?",
         "A nonzero net force changes its velocity.\n" + r"\[F_{\text{net}} = ma\]"),
    ]
    for title, question, answer in examples:
        chat = db.execute("INSERT INTO conversations(title) VALUES (?)", (title,)).lastrowid
        append_turn(db, chat, question, answer)


def append_turn(db, chat, question, answer):
    db.executemany("INSERT INTO messages(conversation_id, role, content) VALUES (?, ?, ?)",
                   [(chat, "user", question), (chat, "assistant", answer)])


def new_chat(db):
    # A deleted chat must not be confused with a new chat by a late streaming reply.
    db.execute("BEGIN IMMEDIATE")
    largest = db.execute("SELECT coalesce(max(id), 0) FROM conversations").fetchone()[0]
    chat = max(time_ns() // 1000, largest + 1)
    db.execute("INSERT INTO conversations(id, title) VALUES (?, '')", (chat,))
    return {"id": chat, "title": ""}


def history(db, chat):
    rows = db.execute("SELECT role, content FROM messages WHERE conversation_id=? ORDER BY id", (chat,))
    return [{"role": role, "content": text} for role, text in rows]


def finish_turn(database, chat, previous_count, question, answer):
    with database.connect() as db:
        db.execute("BEGIN IMMEDIATE")
        exists = db.execute("SELECT title FROM conversations WHERE id=?", (chat,)).fetchone()
        count = db.execute("SELECT count(*) FROM messages WHERE conversation_id=?", (chat,)).fetchone()[0]
        if not exists or count != previous_count:
            return None
        append_turn(db, chat, question, answer)
        title = exists[0]
        if not previous_count:
            title = " ".join(question.split())[:48]
            db.execute("UPDATE conversations SET title=? WHERE id=?", (title, chat))
        return title
