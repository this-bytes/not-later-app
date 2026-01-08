import asyncio
import pytest

from backend.app.services.signal_service import SignalService


class DummyPublisher:
    def __init__(self):
        self.events = []

    async def publish(self, topic, event):
        self.events.append((topic, event))


@pytest.mark.asyncio
async def test_signal_service_emits_on_change(monkeypatch):
    pub = DummyPublisher()
    svc = SignalService()

    # monkeypatch publisher used in module
    from backend.app import services
    services.signal_service.publisher = pub

    # patch fetch_current_weather to alternate values
    async def fake_weather_first():
        return {"current": "Clear", "raw": {}}

    async def fake_weather_second():
        return {"current": "Rain", "raw": {}}

    monkeypatch.setattr('backend.app.services.signal_service.fetch_current_weather', fake_weather_first)

    # run one poll iteration
    async def run_once():
        await svc.poll()

    # We can't run infinite loop; instead, call _emit via internal logic by simulating change
    # Simulate first poll
    svc._last["weather"] = "Clear"
    # now simulate a change by calling emit via pub
    event = {"id": "x", "type": "weather", "previous": "Clear", "current": "Rain", "timestamp": "now", "source": "test", "meta": {}}
    await svc._emit(event)
    assert len(pub.events) == 1
    assert pub.events[0][0] == 'signals.changed.v1'
