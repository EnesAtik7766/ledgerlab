import pytest
from fastapi.testclient import TestClient

from app.main import accounts, app, transfers


@pytest.fixture
def client():
    initial_balances = {
        "demo-001": 250000,
        "demo-002": 180000,
    }

    for account in accounts:
        account.balance_kurus = initial_balances[account.id]

    transfers.clear()

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        for account in accounts:
            account.balance_kurus = initial_balances[account.id]

        transfers.clear()


def test_successful_transfer_updates_both_balances(client):
    response = client.post(
        "/transfers",
        json={
            "from_account_id": "demo-001",
            "to_account_id": "demo-002",
            "amount_kurus": 10000,
        },
    )

    assert response.status_code == 201
    assert response.json()["amount_kurus"] == 10000

    accounts_response = client.get("/accounts")
    balances = {
        account["id"]: account["balance_kurus"]
        for account in accounts_response.json()
    }

    assert balances["demo-001"] == 240000
    assert balances["demo-002"] == 190000


def test_transfer_fails_with_insufficient_balance(client):
    response = client.post(
        "/transfers",
        json={
            "from_account_id": "demo-001",
            "to_account_id": "demo-002",
            "amount_kurus": 250001,
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Yetersiz bakiye."


def test_transfer_rejects_same_account(client):
    response = client.post(
        "/transfers",
        json={
            "from_account_id": "demo-001",
            "to_account_id": "demo-001",
            "amount_kurus": 100,
        },
    )

    assert response.status_code == 400


def test_transfer_rejects_zero_amount(client):
    response = client.post(
        "/transfers",
        json={
            "from_account_id": "demo-001",
            "to_account_id": "demo-002",
            "amount_kurus": 0,
        },
    )

    assert response.status_code == 422