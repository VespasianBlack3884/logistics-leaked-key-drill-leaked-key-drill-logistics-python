"""Executable logistics migration workflow."""

from __future__ import annotations

import argparse
from dataclasses import dataclass

try:
    from .infrai_client import InfraiClient
except ImportError:
    from infrai_client import InfraiClient


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    status: str
    proof_of_delivery: str


@dataclass(frozen=True)
class ShipmentException:
    shipment: ShipmentEvent
    kind: str
    detail: str


def decision(exc: ShipmentException) -> str:
    return "report_and_rotate" if exc.kind == "leaked_key" else "record_for_review"


def run(exc: ShipmentException, key_id: str, client: InfraiClient) -> dict[str, object]:
    action = decision(exc)
    report = client.report_compromise(key_id) if action == "report_and_rotate" else None
    temporary = client.create_key(f"drill-{exc.shipment.shipment_id}") if report else None
    temporary_id = (temporary or {}).get("data", {}).get("id") if temporary else None
    rotated = client.rotate_key(str(temporary_id)) if temporary_id else None
    logs = client.search_logs(exc.shipment.shipment_id)
    if temporary_id:
        client.revoke_key(str(temporary_id))
    return {"shipment": exc.shipment.shipment_id, "decision": action, "report": report, "rotation": rotated, "logs": logs}


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the logistics leaked-key drill")
    parser.add_argument("--shipment", required=True)
    parser.add_argument("--proof", required=True)
    parser.add_argument("--key-id", required=True)
    args = parser.parse_args()
    event = ShipmentEvent(args.shipment, "delivered", args.proof)
    result = run(ShipmentException(event, "leaked_key", "key appeared in an external report"), args.key_id, InfraiClient())
    print(result)


if __name__ == "__main__":
    main()
