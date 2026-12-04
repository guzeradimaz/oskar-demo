"""Подделка AsyncAnthropic: настоящий Claude API в тестах не вызывается."""
from types import SimpleNamespace


class FakeMessages:
    def __init__(self, text=None, exc=None, stop="end_turn"):
        self.text, self.exc, self.stop, self.calls = text, exc, stop, []

    async def create(self, **kw):
        self.calls.append(kw)
        if self.exc:
            raise self.exc
        return SimpleNamespace(stop_reason=self.stop, content=[SimpleNamespace(type="text", text=self.text)])


def fake(**kw):
    return SimpleNamespace(messages=FakeMessages(**kw))


FRENCH_STONES = ('{"is_nails": true, "length": "medium", "coating": "gel", '
                 '"designs": [{"id": "french", "nails": 10}, {"id": "rhinestones", "nails": 2}], "confidence": 0.86}')
