from fastapi.testclient import TestClient
from backend.app.main import app
from unittest.mock import AsyncMock, patch

client = TestClient(app)


def test_accept_revert_swap_triggers_notifications(monkeypatch):
    # Monkeypatch notify_swap_proposed to capture calls
    from backend.app.services import notifications

    called = []

    async def fake_notify(user_id, payload):
        called.append((user_id, payload))
        return True

    monkeypatch.setattr(notifications, 'notify_swap_proposed', fake_notify)

    # Create a fake swap via service (we'll mock the DB operations inside service)
    from backend.app.services import swaps

    async def fake_accept(swap_id):
        return True

    async def fake_revert(swap_id):
        return True

    monkeypatch.setattr(swaps, 'accept_swap', fake_accept)
    monkeypatch.setattr(swaps, 'revert_swap', fake_revert)

    r = client.post('/swaps/some-swap-id/accept')
    assert r.status_code == 200
    assert called and called[-1][1]['message'] == 'Swap accepted'

    r = client.post('/swaps/some-swap-id/revert')
    assert r.status_code == 200
    assert called and called[-1][1]['message'] == 'Swap reverted'
