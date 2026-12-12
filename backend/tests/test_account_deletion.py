from types import SimpleNamespace

from services import F_supabase_client, Y_contract_service
from conftest import USER_A, USER_B


def test_account_deletion_removes_only_owned_files_before_auth(client, fake_db, signed_in_as, monkeypatch):
    signed_in_as(USER_A)
    owned = fake_db.add_contract(USER_A, 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa')
    other = fake_db.add_contract(USER_B, 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb')
    calls = []

    class Admin:
        def delete_user(self, user_id):
            assert owned not in fake_db.files
            assert other in fake_db.files
            calls.append(user_id)

    auth = SimpleNamespace(admin=Admin(), close=lambda: None)
    monkeypatch.setattr(F_supabase_client, 'get_supabase_client', lambda: SimpleNamespace(auth=auth))
    assert client.delete('/api/auth/me').status_code == 204
    assert calls == [USER_A]
    assert [row['user_id'] for row in fake_db.tables['contracts']] == [USER_B]


def test_account_deletion_requires_authentication(client):
    assert client.delete('/api/auth/me').status_code == 401


def test_account_deletion_keeps_account_when_storage_fails(client, fake_db, signed_in_as, monkeypatch):
    signed_in_as(USER_A)
    fake_db.add_contract(USER_A, 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa')
    def fail(*args):
        raise Y_contract_service.ContractServiceUnavailable()
    monkeypatch.setattr(Y_contract_service, 'delete_contract', fail)
    monkeypatch.setattr(F_supabase_client, 'get_supabase_client', lambda: (_ for _ in ()).throw(AssertionError('Auth deletion called')))
    assert client.delete('/api/auth/me').status_code == 503
    assert len(fake_db.tables['contracts']) == 1
