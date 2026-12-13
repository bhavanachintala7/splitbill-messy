"""Load the Friday dinner sample and print the settlement the app produces."""

import os

from fastapi.testclient import TestClient

from app.main import create_app


def load(client: TestClient) -> int:
    created = client.post(
        "/groups",
        json={"name": "Friday dinner", "participants": ["Dev", "Rhea", "Asha"]},
    )
    group_id = created.json()["id"]
    client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "100.00",
            "description": "dinner",
            "participants": ["Asha", "Dev", "Rhea"],
        },
    )
    client.post(
        f"/groups/{group_id}/expenses",
        json={
            "payer": "Asha",
            "amount": "100.00",
            "description": "dinner",
            "participants": ["Dev", "Rhea", "Asha"],
        },
    )
    return group_id


if __name__ == "__main__":
    os.environ.setdefault("SPLITBILL_DB", "splitbill.db")
    with TestClient(create_app()) as client:
        group_id = load(client)
        print(client.get(f"/groups/{group_id}/summary").json()["summary"])
