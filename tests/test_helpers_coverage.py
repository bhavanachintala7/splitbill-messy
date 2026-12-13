import os
from decimal import Decimal

import pytest

from app.config import currency_label, database_path
from app.currency_utils import as_money, parse_rupees, round_rupees, to_float
from app.exceptions import swallow
from app.models import expense_payload, group_payload, transfer_payload
from app.notifications import format_summary
from app.settlement_engine import balances_for, settle


@pytest.mark.parametrize("value", ["", "1", "1.0", "-1.00", "0.00", "NaN", 1.00])
def test_invalid_rupee_values_raise(value):
    with pytest.raises(ValueError):
        parse_rupees(value)


def test_money_helpers_return_two_decimal_places():
    assert parse_rupees("12.34") == Decimal("12.34")
    assert to_float("12.34") == 12.34
    assert round_rupees(12.345) == 12.34
    assert as_money(Decimal("12.3")) == "12.30"
    assert as_money("12.34") == "12.34"


def test_configuration_reads_environment(monkeypatch, tmp_path):
    monkeypatch.delenv("SPLITBILL_DB", raising=False)
    monkeypatch.delenv("DB_PATH", raising=False)
    assert database_path() == "splitbill.db"

    legacy_path = os.path.join(tmp_path, "legacy.db")
    monkeypatch.setenv("DB_PATH", legacy_path)
    assert database_path() == legacy_path

    custom_path = os.path.join(tmp_path, "custom.db")
    monkeypatch.setenv("SPLITBILL_DB", custom_path)
    assert database_path() == custom_path
    monkeypatch.setenv("SPLITBILL_CURRENCY", "INR")
    assert currency_label() == "INR"
    monkeypatch.delenv("SPLITBILL_CURRENCY")
    monkeypatch.setenv("CURRENCY", "CAD")
    assert currency_label() == "CAD"


def test_response_payload_helpers_copy_participant_lists():
    participants = ["Asha"]
    assert group_payload(1, "Dinner", participants) == {
        "id": 1,
        "name": "Dinner",
        "participants": ["Asha"],
    }
    assert expense_payload(2, "Asha", "10.00", "snack", participants) == {
        "id": 2,
        "payer": "Asha",
        "amount": "10.00",
        "description": "snack",
        "participants": ["Asha"],
    }
    assert transfer_payload("Dev", "Asha", "5.00") == {
        "from": "Dev",
        "to": "Asha",
        "amount": "5.00",
    }
    participants.append("Dev")
    assert group_payload(1, "Dinner", ["Asha"])["participants"] == ["Asha"]


def test_summary_formats_transfers_and_empty_settlement(monkeypatch):
    monkeypatch.setenv("SPLITBILL_CURRENCY", "Rs")
    assert format_summary("Dinner", []) == "Dinner is settled"
    assert format_summary(
        "Dinner",
        [{"from": "Dev", "to": "Asha", "amount": "5.00"}],
    ) == "Dinner | Dev pays Asha Rs 5.00"


def test_balance_calculation_uses_ordered_whole_rupee_remainder():
    balances = balances_for(
        [{"payer": "Asha", "amount": "100.00", "participants": ["Dev", "Rhea", "Asha"]}],
        ["Dev", "Rhea", "Asha"],
    )

    assert balances == {
        "Dev": Decimal("-34.00"),
        "Rhea": Decimal("-33.00"),
        "Asha": Decimal("67.00"),
    }


def test_settlement_matches_multiple_debtors_and_creditors():
    transfers = settle(
        [
            {"payer": "Asha", "amount": "20.00", "participants": ["Dev", "Asha"]},
            {"payer": "Dev", "amount": "10.00", "participants": ["Rhea", "Dev"]},
        ],
        ["Dev", "Rhea", "Asha"],
    )

    assert transfers == [
        {"from": "Dev", "to": "Asha", "amount": "5.00"},
        {"from": "Rhea", "to": "Asha", "amount": "5.00"},
    ]


@pytest.mark.parametrize(
    "error, status",
    [
        (LookupError("missing"), 404),
        (ValueError("invalid"), 422),
        (TypeError("invalid"), 422),
        (RuntimeError("unexpected"), 500),
    ],
)
def test_route_error_wrapper_maps_expected_statuses(error, status):
    @swallow
    def fail():
        raise error

    response = fail()

    assert response.status_code == status
