from typing import Iterable, Literal

from backend.storage import Database
from .contracts import Language, Message, Services, Setting


class MockAI:
    def reply(self, history: list[Message], language: Language) -> Iterable[str]:
        yield "牛顿第二定律：" if language == "zh-CN" else "Newton's second law: "
        yield r"\(F_{\mathrm{net}}=ma\)"


class MockVoice:
    def speak(self, text: str, language: Language) -> dict[str, str]:
        return {"mode": "mock", "language": language, "text": text}

    def transcribe(self, audio: bytes, language: Language) -> str:
        return "什么是合力？" if language == "zh-CN" else "What is net force?"


class MockGroups:
    def join(self, invitation: str) -> Literal["unavailable"]:
        return "unavailable"


class MockSystem:
    def __init__(self, database: Database):
        self.database = database

    def status(self) -> dict[str, Setting]:
        return self.database.settings()

    def configure(self, key: str, value: Setting) -> None:
        allowed = {
            "language": value in ("en", "zh-CN"),
            "wifi": isinstance(value, bool),
            "bluetooth": isinstance(value, bool),
            "network": value is None or isinstance(value, str),
            "paired_device": value is None or isinstance(value, str),
            "volume": type(value) is int and 0 <= value <= 100,
            "brightness": type(value) is int and 0 <= value <= 100,
        }
        if not allowed.get(key):
            raise ValueError("Unsupported setting or value")
        self.database.set_setting(key, value)


def mock_services(database: Database) -> Services:
    return Services(MockAI(), MockVoice(), MockGroups(), MockSystem(database))
