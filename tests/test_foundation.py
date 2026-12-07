from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from backend import create_app


class FoundationTest(TestCase):
    def test_settings_survive_restart_and_invalid_writes(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "sp.sqlite3"
            client = create_app(path).test_client()
            self.assertEqual(client.get("/api/health").json, {"status": "ok", "schema": 2})
            self.assertEqual(client.patch("/api/system/language", json={"value": "zh-CN"}).status_code, 200)
            for key, value in [("wifi", 1), ("brightness", -1), ("battery", 10)]:
                self.assertEqual(client.patch("/api/system/" + key, json={"value": value}).status_code, 400)
            restored = create_app(path).test_client().get("/api/system").json
            self.assertEqual(restored["language"], "zh-CN")
            self.assertIs(restored["wifi"], True)
            self.assertEqual(restored["brightness"], 100)

    def test_mock_services(self):
        with TemporaryDirectory() as directory:
            services = create_app(Path(directory) / "sp.sqlite3").extensions["sp_one"]
            text = "".join(services.ai.reply([], "zh-CN"))
            self.assertIn("=ma", text)
            self.assertEqual(services.voice.speak(text, "zh-CN")["text"], text)
            self.assertTrue(services.voice.transcribe(b"", "en"))
            self.assertEqual(services.groups.join("demo"), "unavailable")
