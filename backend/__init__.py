from pathlib import Path
from flask import Flask, send_from_directory
from .api import api
from .api.notes import notes
from .api.study import study
from .api.resources import resources
from .services.contracts import Services
from .services.mock import mock_services
from .storage import Database

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "frontend" / "dist"


def create_app(database_path: Path | None = None, services: Services | None = None) -> Flask:
    app = Flask(__name__, static_folder=str(DIST), static_url_path="")
    database = Database(database_path or ROOT / "data" / "sp-one.sqlite3")
    database.initialize()
    app.extensions.update(database=database, sp_one=services or mock_services(database))
    app.register_blueprint(api)
    app.register_blueprint(study)
    app.register_blueprint(resources)
    app.register_blueprint(notes)

    @app.get("/")
    def index():
        return send_from_directory(DIST, "index.html")

    return app
