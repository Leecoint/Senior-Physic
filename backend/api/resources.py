from flask import Blueprint, abort, current_app, jsonify, request, send_file

from backend.storage.resources import ASSETS, SAMPLES
from . import services

resources = Blueprint("resources", __name__, url_prefix="/api/resources")


@resources.get("")
def catalog():
    with current_app.extensions["database"].connect() as db:
        groups = [{"id": i, "title": title, "zh": zh or title} for i, title, zh in
                  db.execute("SELECT id,title,title_zh FROM collections ORDER BY id")]
        items = [{"id": i, "group": group, "title": title, "zh": zh or title,
                  "kind": ASSETS[path][0], "downloaded": bool(saved)}
                 for i, group, title, zh, path, saved in db.execute(
                     "SELECT id,collection_id,title,title_zh,asset_path,downloaded FROM resources ORDER BY id")
                 if path in ASSETS]
    return jsonify(collections=groups, items=items)


@resources.put("/<int:item>/offline")
def offline(item):
    body = request.get_json()
    if not isinstance(body, dict) or type(body.get("downloaded")) is not bool:
        abort(400)
    with current_app.extensions["database"].connect() as db:
        row = db.execute("SELECT collection_id FROM resources WHERE id=?", (item,)).fetchone()
        if not row:
            abort(404)
        if row[0] is None:
            abort(409)
        db.execute("UPDATE resources SET downloaded=? WHERE id=?", (body["downloaded"], item))
    return jsonify(downloaded=body["downloaded"])


@resources.get("/<int:item>/file")
def file(item):
    with current_app.extensions["database"].connect() as db:
        row = db.execute("SELECT asset_path FROM resources WHERE id=? AND (collection_id IS NULL OR downloaded=1)",
                         (item,)).fetchone()
    if not row or row[0] not in ASSETS:
        abort(404)
    path = (SAMPLES / row[0]).resolve()
    if path.parent != SAMPLES.resolve() or not path.is_file():
        abort(404)
    response = send_file(path, mimetype=ASSETS[row[0]][1], conditional=True)
    response.cache_control.no_store = True
    return response


@resources.post("/groups/join")
def join():
    body = request.get_json()
    code = body.get("invitation") if isinstance(body, dict) else None
    if not isinstance(code, str) or not 0 < len(code.strip()) <= 128:
        abort(400)
    return jsonify(status=services().groups.join(code.strip()))
