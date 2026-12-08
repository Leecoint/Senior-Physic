from time import time_ns
from flask import Blueprint, abort, current_app, jsonify, request
from backend.storage.notes import snapshot, write_note

notes = Blueprint("notes", __name__, url_prefix="/api/notes")


def text(value, limit):
    return isinstance(value,str) and len(value)<=limit


def validate(data):
    if not isinstance(data,dict) or not text(data.get("title"),256) or not text(data.get("body"),100000):
        abort(400)
    if type(data.get("revision")) is not int or data["revision"] < 0:
        abort(400)
    tasks = data.get("tasks")
    if not isinstance(tasks,list) or len(tasks)>1000:
        abort(400)
    keys = set()
    for task in tasks:
        if not isinstance(task,dict) or not text(task.get("key"),80) or not task["key"] or task["key"] in keys:
            abort(400)
        if not text(task.get("text"),2048) or type(task.get("done")) is not bool:
            abort(400)
        keys.add(task["key"])
    strokes = data.get("strokes")
    if not isinstance(strokes,list) or len(strokes)>10000:
        abort(400)
    for stroke in strokes:
        if not isinstance(stroke,dict) or stroke.get("tool") not in ("pen","erase"):
            abort(400)
        points = stroke.get("points")
        if not isinstance(points,list) or not points or len(points)>100000:
            abort(400)
        for pair in points:
            if not isinstance(pair,list) or len(pair)!=2 or not all(type(v) in (int,float) and 0<=v<=1 for v in pair):
                abort(400)


@notes.route("", methods=["GET","POST"])
def collection():
    with current_app.extensions["database"].connect() as db:
        if request.method=="GET":
            return jsonify([{"id":i,"title":title,"updated_at":date} for i,title,date in
                            db.execute("SELECT id,title,updated_at FROM notes ORDER BY updated_at DESC,id DESC")])
        data=request.get_json()
        if not isinstance(data,dict) or not text(data.get("title"),256):
            abort(400)
        db.execute("BEGIN IMMEDIATE")
        largest = db.execute("SELECT coalesce(max(id),0) FROM notes").fetchone()[0]
        note=max(time_ns()//1000,largest+1)
        db.execute("INSERT INTO notes(id,title) VALUES(?,?)",(note,data["title"]))
        return jsonify(snapshot(db,note)),201


@notes.route("/<int:note>", methods=["GET","PUT","DELETE"])
def detail(note):
    with current_app.extensions["database"].connect() as db:
        db.execute("BEGIN" if request.method=="GET" else "BEGIN IMMEDIATE")
        old=snapshot(db,note)
        if old is None:
            abort(404)
        if request.method=="DELETE":
            db.execute("DELETE FROM notes WHERE id=?",(note,))
            return "",204
        if request.method=="GET":
            return jsonify(old)
        data=request.get_json()
        validate(data)
        if any(data[k]!=old[k] for k in ("title","body","strokes","tasks")):
            if data["revision"]!=old["revision"]:
                return jsonify(error="revision_conflict"),409
            write_note(db,note,data)
            old=snapshot(db,note)
        return jsonify(revision=old["revision"],updated_at=old["updated_at"])
