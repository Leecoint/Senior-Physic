from time import sleep
from typing import Iterable, Literal

from backend.storage import Database
from .contracts import Language, Message, Services, Setting


class MockAI:
    def reply(self, history: list[Message], language: Language) -> Iterable[str]:
        prompt = history[-1]["content"].casefold() if history else ""
        chinese = language == "zh-CN"
        if any(word in prompt for word in ("friction", "摩擦")):
            explanation = "滑动摩擦力的大小与支持力成正比。" if chinese else "Kinetic friction is proportional to the normal force."
            equation = r"f_k=\mu_k N"
        elif any(word in prompt for word in ("energy", "kinetic", "动能", "能量")):
            explanation = "速度加倍时，动能变为原来的四倍。" if chinese else "Doubling the speed quadruples the kinetic energy."
            equation = r"E_k=\frac{1}{2}mv^2"
        else:
            explanation = "合力改变物体的速度。" if chinese else "A nonzero net force changes its velocity."
            equation = r"F_{\text{net}}=ma"
        answer = explanation + "\n\\[" + equation + "\\]"
        for i in range(0, len(answer), 5):
            yield answer[i:i + 5]
            sleep(0.065)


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
