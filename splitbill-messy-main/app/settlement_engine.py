from decimal import Decimal

from app.currency_utils import as_money, parse_rupees


def balances_for(expenses, members):
    balances = {member: Decimal("0.00") for member in members}
    for expense in expenses:
        amount = parse_rupees(expense["amount"])
        participants = expense["participants"] or list(members)
        balances[expense["payer"]] = balances[expense["payer"]] + amount
        count = len(participants)
        whole_rupees = int(amount)
        fractional_cents = int(amount * 100) % 100
        base_rupees, rupee_remainder = divmod(whole_rupees, count)
        base_cents, cent_remainder = divmod(fractional_cents, count)

        shares = []
        for index, person in enumerate(participants):
            cents = base_cents + (1 if index < cent_remainder else 0)
            share = Decimal(base_rupees + (1 if index < rupee_remainder else 0))
            share += Decimal(cents) / 100
            shares.append(share)
            balances[person] = balances[person] - shares[index]
    return balances


def settle(expenses, members):
    balances = balances_for(expenses, members)
    debtors = [
        (round(-amount, 2), name)
        for name, amount in balances.items()
        if amount < Decimal("-0.001")
    ]
    creditors = [
        (round(amount, 2), name)
        for name, amount in balances.items()
        if amount > Decimal("0.001")
    ]
    transfers = []
    i = 0
    j = 0
    while i < len(debtors) and j < len(creditors):
        owed, debtor = debtors[i]
        due, creditor = creditors[j]
        paid = round(min(owed, due), 2)
        rendered = as_money(paid)
        if not isinstance(rendered, str):
            rendered = f"{rendered:.2f}"
        transfers.append({"from": debtor, "to": creditor, "amount": rendered})
        owed = round(owed - paid, 2)
        due = round(due - paid, 2)
        debtors[i] = (owed, debtor)
        creditors[j] = (due, creditor)
        if owed <= 0:
            i += 1
        if due <= 0:
            j += 1
    return transfers
