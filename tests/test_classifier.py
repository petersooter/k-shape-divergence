"""Tests for the K-Shape divergence classifier."""

import sys
from pathlib import Path
from datetime import date

sys.path.insert(0, str(Path(__file__).parent.parent))

from kshape import classify_account, classify_accounts

TODAY = date(2026, 5, 17)


def make_account(**kwargs):
    base = {
        "account_name": "Test Account",
        "implementation_status": "In Progress",
        "tier": 1,
        "champion_engagement": "passive",
        "meeting_quality_trend": "stable",
        "meeting_quality_avg_30d": 5.0,
        "low_value_streak": 0,
        "last_interaction": "2026-05-10",
        "oldest_open_item_days": 5,
        "expansion_potential": "low",
        "milestones": [{"name": "API credentials issued", "completed": "2026-04-01"}],
    }
    base.update(kwargs)
    return base


def test_implemented_short_circuits():
    a = make_account(implementation_status="Implemented")
    r = classify_account(a, TODAY)
    assert r.trajectory == "implemented"
    assert r.stall_score == 0
    assert r.accel_score == 0


def test_stalling_account():
    a = make_account(
        champion_engagement="lost",
        meeting_quality_trend="down",
        meeting_quality_avg_30d=2.5,
        low_value_streak=3,
        last_interaction="2026-04-01",
        oldest_open_item_days=40,
        milestones=[],
    )
    r = classify_account(a, TODAY)
    assert r.trajectory == "stalling"
    assert r.stall_score > r.accel_score


def test_accelerating_account():
    a = make_account(
        champion_engagement="active",
        meeting_quality_trend="up",
        meeting_quality_avg_30d=8.5,
        low_value_streak=0,
        last_interaction="2026-05-16",
        expansion_potential="high",
        milestones=[
            {"name": "API credentials issued", "completed": "2026-04-01"},
            {"name": "First successful API call", "completed": "2026-04-10"},
            {"name": "First data flowing", "completed": "2026-04-25"},
            {"name": "First use case in production", "completed": "2026-05-10"},
        ],
    )
    r = classify_account(a, TODAY)
    assert r.trajectory == "accelerating"
    assert r.accel_score > r.stall_score


def test_neutral_account():
    a = make_account(
        champion_engagement="passive",
        meeting_quality_trend="stable",
        meeting_quality_avg_30d=5.5,
        last_interaction="2026-05-12",
        milestones=[{"name": "API credentials issued", "completed": "2026-04-20"}],
    )
    r = classify_account(a, TODAY)
    assert r.trajectory == "neutral"


def test_sort_order():
    accounts = [
        make_account(account_name="Safe",  champion_engagement="active",  last_interaction="2026-05-16"),
        make_account(account_name="Risky", champion_engagement="lost",    last_interaction="2026-04-01",
                     meeting_quality_trend="down", milestones=[]),
    ]
    results = classify_accounts(accounts, TODAY)
    assert results[0].account_name == "Risky"


def test_intervention_provided_for_stalling():
    a = make_account(champion_engagement="lost", milestones=[])
    r = classify_account(a, TODAY)
    if r.trajectory == "stalling":
        assert r.intervention is not None


if __name__ == "__main__":
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    passed = failed = 0
    for t in tests:
        try:
            t()
            print(f"  PASS  {t.__name__}")
            passed += 1
        except AssertionError as e:
            print(f"  FAIL  {t.__name__}  {e}")
            failed += 1
    print(f"\n{passed} passed, {failed} failed")
