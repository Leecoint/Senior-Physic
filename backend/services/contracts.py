from dataclasses import dataclass
from typing import Iterable, Literal, Protocol, TypedDict

Language = Literal["en", "zh-CN"]
Setting = str | int | bool | None


class Message(TypedDict):
    role: Literal["user", "assistant"]
    content: str


class AIService(Protocol):
    def reply(self, history: list[Message], language: Language) -> Iterable[str]: ...


class VoiceService(Protocol):
    def speak(self, text: str, language: Language) -> dict[str, str]: ...
    def transcribe(self, audio: bytes, language: Language) -> str: ...


class CloudGroupService(Protocol):
    def join(self, invitation: str) -> Literal["unavailable", "joined"]: ...


class SystemAdapter(Protocol):
    def status(self) -> dict[str, Setting]: ...
    def configure(self, key: str, value: Setting) -> None: ...


@dataclass(frozen=True)
class Services:
    ai: AIService
    voice: VoiceService
    groups: CloudGroupService
    system: SystemAdapter
