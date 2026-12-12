from types import SimpleNamespace

from dependencies.F_auth import get_current_user
from main import app
from services import F_supabase_client


def test_ai_endpoints_require_consent(client):
    app.dependency_overrides[get_current_user] = lambda: SimpleNamespace(id='11111111-1111-1111-1111-111111111111', app_metadata={})
    contract = 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'
    try:
        calls = [
            (f'/api/contracts/{contract}/analyze', None),
            (f'/api/contracts/{contract}/chat', {'question': 'What is the term?'}),
            (f'/api/contracts/{contract}/analysis/translate', {'language': 'ar'}),
            ('/api/assistant/chat', {'messages': [{'role': 'user', 'content': 'Hello'}]}),
        ]
        for url, payload in calls:
            response = client.post(url, json=payload) if payload is not None else client.post(url)
            assert response.status_code == 403
            assert response.json()['detail'] == 'AI processing consent is required'
    finally:
        app.dependency_overrides.clear()


def test_consent_updates_server_controlled_metadata(client, monkeypatch):
    user = SimpleNamespace(id='11111111-1111-1111-1111-111111111111', app_metadata={'provider': 'email'})
    app.dependency_overrides[get_current_user] = lambda: user
    updates = []
    admin = SimpleNamespace(update_user_by_id=lambda user_id, data: updates.append((user_id, data)))
    auth = SimpleNamespace(admin=admin, close=lambda: None)
    monkeypatch.setattr(F_supabase_client, 'get_supabase_client', lambda: SimpleNamespace(auth=auth))
    try:
        response = client.post('/api/auth/ai-consent')
        assert response.status_code == 200
        assert updates[-1][1]['app_metadata']['maeen_ai_consent_at']
        assert updates[-1][1]['app_metadata']['provider'] == 'email'
        assert client.delete('/api/auth/ai-consent').status_code == 200
        assert updates[-1][1]['app_metadata']['maeen_ai_consent_at'] is None
    finally:
        app.dependency_overrides.clear()
