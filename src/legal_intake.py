"""Matter intake and deadline follow-up for an experiment migration."""
from dataclasses import dataclass
from datetime import date
from typing import Any

from infrai_client import InfraiClient, InfraiError


@dataclass(frozen=True)
class Matter:
    matter_id: str
    client_user_id: str
    signed_document: bool
    deadline: date


@dataclass(frozen=True)
class IntakeDecision:
    bucket: str
    delivery: str
    follow_up: str


def decide(matter: Matter, flag_value: Any) -> IntakeDecision:
    """Turn the stable flag result into the observable legal workflow."""
    bucket = str(flag_value)
    delivery = "signed-download" if bucket == "new-intake" else "incumbent-delivery"
    follow_up = "deadline-review" if matter.deadline <= date.today() else "scheduled"
    if not matter.signed_document:
        delivery = "signature-request"
    return IntakeDecision(bucket, delivery, follow_up)


def run_intake(client: InfraiClient, matter: Matter, experiment_key: str) -> IntakeDecision:
    client.user(matter.client_user_id)
    flag = client.value(experiment_key, matter.client_user_id)
    value = flag.get("value", flag.get("default_value"))
    if value is None:
        raise InfraiError("REQUEST_REJECTED", {"field": "value"}, 200)
    return decide(matter, value)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Run one legal-tech matter through the A/B decision.")
    parser.add_argument("--user-id", required=True)
    parser.add_argument("--experiment-key", required=True)
    parser.add_argument("--matter-id", default="matter-demo")
    args = parser.parse_args()
    matter = Matter(args.matter_id, args.user_id, True, date.today())
    print(run_intake(InfraiClient(), matter, args.experiment_key))

