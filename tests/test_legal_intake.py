from datetime import date

from legal_intake import Matter, decide


def test_new_intake_keeps_signed_delivery_and_deadline_review_together():
    matter = Matter("m-17", "user-17", True, date(2020, 1, 1))

    decision = decide(matter, "new-intake")

    assert decision.bucket == "new-intake"
    assert decision.delivery == "signed-download"
    assert decision.follow_up == "deadline-review"

