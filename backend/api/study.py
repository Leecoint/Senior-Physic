import json

from flask import Blueprint, Response, abort, current_app, jsonify, request

from backend.storage.study import finish_turn, history, new_chat
from . import services

study = Blueprint("study", __name__, url_prefix="/api/study")


def database():
    return current_app.extensions["database"]


def checked_text(payload, key):
    value = payload.get(key) if isinstance(payload, dict) else None
    if not isinstance(value, str) or not value.strip() or len(value) > 16000:
        abort(400)
    return value.strip()


def language(value):
    if value not in ("en", "zh-CN"):
        abort(400)
    return value


@study.route("/chats", methods=["POST", "GET"])
def chats():
    with database().connect() as db:
        if request.method == "POST":
            return jsonify(new_chat(db)), 201
        rows = db.execute("SELECT id, title FROM conversations ORDER BY id DESC")
        return jsonify([{"id": chat, "title": title} for chat, title in rows])


@study.route("/chats/<int:chat>", methods=["GET", "DELETE"])
def detail(chat):
    with database().connect() as db:
        if request.method == "DELETE":
            if not db.execute("DELETE FROM conversations WHERE id=?", (chat,)).rowcount:
                abort(404)
            return "", 204
        if not db.execute("SELECT 1 FROM conversations WHERE id=?", (chat,)).fetchone():
            abort(404)
        return jsonify(history(db, chat))


@study.post("/chats/<int:chat>/reply")
def reply(chat):
    payload = request.get_json()
    question = checked_text(payload, "text")
    lang = language(payload.get("language"))
    storage = database()
    ai = services().ai
    logger = current_app.logger
    with storage.connect() as db:
        if not db.execute("SELECT 1 FROM conversations WHERE id=?", (chat,)).fetchone():
            abort(404)
        previous = history(db, chat)

    def event(**fields):
        return json.dumps(fields, ensure_ascii=False) + "\n"

    def generate():
        chunks = []
        try:
            for chunk in ai.reply([*previous, {"role": "user", "content": question}], lang):
                if chunk:
                    chunks.append(chunk)
                    yield event(delta=chunk)
            title = finish_turn(storage, chat, len(previous), question, "".join(chunks)) if chunks else None
            if title is None:
                yield event(error="turn_not_saved")
                return
            yield event(done=True, title=title)
        except Exception:
            logger.exception("Study reply failed")
            yield event(error="reply_failed")

    return Response(generate(), mimetype="application/x-ndjson", headers={"Cache-Control": "no-store"})


@study.post("/voice/speak")
def speak():
    payload = request.get_json()
    text = checked_text(payload, "text")
    return jsonify(services().voice.speak(text, language(payload.get("language"))))


@study.post("/voice/transcribe")
def transcribe():
    lang = language(request.args.get("language"))
    audio = request.stream.read(1024 * 1024 + 1)
    if len(audio) > 1024 * 1024:
        abort(413)
    return jsonify(text=services().voice.transcribe(audio, lang))
