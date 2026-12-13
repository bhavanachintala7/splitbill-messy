import os

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.routes_expenses import _check_expense
from app.routes_groups import _require_name


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("SPLITBILL_DB", os.path.join(tmp_path, "contract.db"))
    with TestClient(create_app()) as test_client:
        yield test_client


def create_group(client, participants=("Dev", "Rhea", "Asha")):
    response = client.post(
        "/groups",
        json={"name": "Dinner", "participants": list(participants)},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_group_creation_preserves_names_and_order(client):
    response = client.post(
        "/groups",
        json={"name": " O'Brien dinner ", "participants": ["O'Brien", " Asha "]},
    )

    assert response.status_code == 201
    assert response.json()["name"] == " O'Brien dinner "
    assert response.json()["participants"] == ["O'Brien", " Asha "]
    assert client.get(f"/groups/{response.json()['id']}").json() == response.json()


def test_apostrophe_name_can_pay_and_be_stored_on_an_expense(client):
    group_id = create_group(client, participants=("O'Brien", "Asha"))
    expense = client.post(
        f"/groups/{group_id}/expenses",
        json={"payer": "O'Brien", "amount": "10.00", "description": "meal"},
    )

    assert expense.status_code == 201
    assert expense.json()["payer"] == "O'Brien"
    assert client.get(f"/groups/{group_id}/settlement").json()["transfers"] == [
        {"from": "Asha", "to": "O'Brien", "amount": "5.00"}
    ]


@pytest.mark.parametrize(
    "payload",
    [
        {"name": "", "participants": ["Asha"]},
        {"name": "Dinner", "participants": [" "]},
        {"name": "Dinner", "participants": []},
        {"name": "Dinner", "participants": ["Asha", "Asha"]},
    ],
)
def test_invalid_group_data_is_rejected(client, payload):
    response = client.post("/groups", json=payload)

    assert response.status_code in (400, 422)


@pytest.mark.parametrize(
    "url, method, payload",
    [
        ("/groups/999", "get", None),
        ("/groups/999/settlement", "get", None),
        ("/groups/999/summary", "get", None),
        ("/groups/999/expenses", "post", {}),
    ],
)
def test_missing_group_returns_not_found(client, url, method, payload):
    request = getattr(client, method)
    response = request(url, json=payload) if payload is not None else request(url)

    assert response.status_code == 404


def test_omitted_participants_use_group_order_and_whole_rupee_remainder(client):
    group_id = create_group(client)
    created = client.post(
        f"/groups/{group_id}/expenses",
        json={"payer": "Asha", "amount": "100.00", "description": "dinner"},
    )

    assert created.status_code == 201
    assert created.json()["participants"] == ["Dev", "Rhea", "Asha"]
    assert client.get(f"/groups/{group_id}/settlement").json() == {
        "transfers": [
            {"from": "Dev", "to": "Asha", "amount": "34.00"},
            {"from": "Rhea", "to": "Asha", "amount": "33.00"},
        ]
    }


def test_payer_listed_first_keeps_the_remainder_rupee(client):
    group_id = create_group(client, participants=("Asha", "Dev", "Rhea"))
    client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "100.00",
            "description": "dinner",
        },
    )

    assert client.get(f"/groups/{group_id}/settlement").json()["transfers"] == [
        {"from": "Dev", "to": "Asha", "amount": "33.00"},
        {"from": "Rhea", "to": "Asha", "amount": "33.00"},
    ]


def test_fractional_expense_distributes_rupees_before_cents(client):
    group_id = create_group(client)
    client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "100.50",
            "description": "dinner",
        },
    )

    assert client.get(f"/groups/{group_id}/settlement").json()["transfers"] == [
        {"from": "Dev", "to": "Asha", "amount": "34.17"},
        {"from": "Rhea", "to": "Asha", "amount": "33.17"},
    ]


def test_settlement_can_pay_multiple_creditors_from_one_debtor(client):
    group_id = create_group(client, participants=("Dev", "Asha", "Rhea"))
    client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "20.00",
            "description": "first bill",
            "participants": ["Dev", "Asha"],
        },
    )
    client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Rhea",
            "amount": "10.00",
            "description": "second bill",
            "participants": ["Asha", "Rhea"],
        },
    )

    assert client.get(f"/groups/{group_id}/settlement").json()["transfers"] == [
        {"from": "Dev", "to": "Asha", "amount": "5.00"},
        {"from": "Dev", "to": "Rhea", "amount": "5.00"},
    ]


def test_self_only_expense_creates_no_transfer(client):
    group_id = create_group(client)
    response = client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "10.00",
            "description": "personal",
            "participants": ["Asha"],
        },
    )

    assert response.status_code == 201
    assert client.get(f"/groups/{group_id}/settlement").json() == {"transfers": []}


@pytest.mark.parametrize(
    "expense",
    [
        {"payer": "Nobody", "amount": "10.00", "description": "invalid payer"},
        {"payer": "Asha", "amount": "10.0", "description": "invalid precision"},
        {"payer": "Asha", "amount": "10.999", "description": "too many decimals"},
        {"payer": "Asha", "amount": "0.00", "description": "zero"},
        {
            "payer": "Asha",
            "amount": "10.00",
            "description": "unknown",
            "participants": ["Nobody"],
        },
        {
            "payer": "Asha",
            "amount": "10.00",
            "description": "empty",
            "participants": [],
        },
        {
            "payer": "Asha",
            "amount": "10.00",
            "description": "null",
            "participants": None,
        },
        {"payer": "Asha", "amount": "10.00"},
    ],
)
def test_invalid_expense_data_is_rejected(client, expense):
    group_id = create_group(client)
    response = client.post(f"/groups/{group_id}/expenses", json=expense)

    assert response.status_code in (400, 422)


def test_summary_uses_configured_currency_and_settled_message(client, monkeypatch):
    group_id = create_group(client)
    monkeypatch.setenv("SPLITBILL_CURRENCY", "CAD")
    client.post(
        f"/groups/{group_id}/expenses",
        json={"payer": "Asha", "amount": "20.00", "description": "dinner"},
    )

    summary = client.get(f"/groups/{group_id}/summary").json()["summary"]
    assert summary == "Dinner | Dev pays Asha CAD 7.00 | Rhea pays Asha CAD 7.00"

    solo_id = create_group(client, participants=("Asha",))
    assert client.get(f"/groups/{solo_id}/summary").json()["summary"] == "Dinner is settled"


@pytest.mark.parametrize(
    "validator, payload, members",
    [
        (_require_name, None, None),
        (_require_name, {"name": "Dinner", "participants": [1]}, None),
        (_check_expense, None, ["Asha"]),
        (_check_expense, {"payer": " "}, ["Asha"]),
        (_check_expense, {"payer": "Asha", "amount": "1.00", "description": 1}, ["Asha"]),
        (
            _check_expense,
            {
                "payer": "Asha",
                "amount": "1.00",
                "description": "meal",
                "participants": ["Asha", "Asha"],
            },
            ["Asha"],
        ),
    ],
)
def test_payload_validators_reject_malformed_data(validator, payload, members):
    with pytest.raises(ValueError):
        if members is None:
            validator(payload)
        else:
            validator(payload, members)
