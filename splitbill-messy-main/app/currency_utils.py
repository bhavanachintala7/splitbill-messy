import re
from decimal import Decimal, InvalidOperation


_MONEY_PATTERN = re.compile(r"^[0-9]+\.[0-9]{2}$")


def parse_rupees(value):
    if not isinstance(value, str) or not _MONEY_PATTERN.fullmatch(value):
        raise ValueError("amount")
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise ValueError("amount")
    if amount <= 0:
        raise ValueError("amount")
    return amount


def to_float(value):
    return float(parse_rupees(value))


def round_rupees(value):
    amount = parse_rupees(value) if isinstance(value, str) else Decimal(str(value))
    return float(amount.quantize(Decimal("0.01")))


def as_money(value):
    if isinstance(value, str):
        amount = parse_rupees(value)
    else:
        amount = Decimal(str(value)).quantize(Decimal("0.01"))
    return f"{amount:.2f}"
