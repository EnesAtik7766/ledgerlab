import pytest
from fastapi.testclient import TestClient
from sqlalchemy import delete
from sqlalchemy.orm import Session

from app.main import app, engine, initialize_database
from app.models import AccountRow, Base, TransferRow


@pytest.fixture
def client():
    if engine is None:
        pytest.fail("Test için DATABASE_URL tanımlanmalı.")

    if not (engine.url.database or "").endswith("_test"):
        pytest.fail("Test veritabanının adı _test ile bitmeli.")

    Base.metadata.create_all(engine)

    with Session(engine) as session:
        with session.begin():
            session.execute(delete(TransferRow))
            session.execute(delete(AccountRow))

    initialize_database()

    with TestClient(app) as test_client:
        yield test_client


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

    balances = {
        account["id"]: account["balance_kurus"]
        for account in client.get("/accounts").json()
    }

    assert balances["demo-001"] == 240000
    assert balances["demo-002"] == 190000
    assert len(client.get("/transfers").json()) == 1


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

    balances = {
        account["id"]: account["balance_kurus"]
        for account in client.get("/accounts").json()
    }

    assert balances["demo-001"] == 250000
    assert balances["demo-002"] == 180000
    assert client.get("/transfers").json() == []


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
