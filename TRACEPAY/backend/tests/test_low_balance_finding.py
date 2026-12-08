"""A balance below zero on debit days becomes one finding tied to what left and the fees."""

from datetime import date, timedelta
from decimal import Decimal

from categorisation.classifier import classify_transaction
from leak_intelligence.behaviour_engine import analyze_behaviour
from leak_intelligence.engine import build_financial_features
from leak_intelligence.leak_engine import detect_leaks
from leak_intelligence.models import FeatureTransaction

USER = "user-a"
FOCUS = "low_balance_debit_days"


def _tx(
    index: int,
    day: date,
    amount: str,
    description: str,
    balance: str | None,
    kind: str = "debit",
) -> FeatureTransaction:
    return FeatureTransaction(
        transaction_id=f"t{index}",
        user_id=USER,
        amount=Decimal(amount),
        transaction_date=day,
        description=description,
        transaction_type=kind,  # type: ignore[arg-type]
        categorisation=classify_transaction(description, kind),
        balance=Decimal(balance) if balance is not None else None,
    )


def _findings(transactions: list[FeatureTransaction]) -> list:
    snapshot = build_financial_features(USER, transactions)
    leaks = detect_leaks(snapshot, analyze_behaviour(snapshot)).leaks
    return [leak for leak in leaks if leak.evidence.get("finding_focus") == FOCUS]


def _history(with_balance: bool = True) -> list[FeatureTransaction]:
    """Six weeks of ordinary activity so the engine has enough history."""
    rows = []
    start = date(2026, 7, 1)
    for week in range(7):
        rows.append(
            _tx(
                100 + week,
                start + timedelta(days=week * 7),
                "150.00",
                "POS PURCHASE CHECKERS SANDTON",
                "4000.00" if with_balance else None,
            )
        )
    return rows


def _overdrawn_month(balance_printed: bool = True) -> list[FeatureTransaction]:
    b = (lambda value: value) if balance_printed else (lambda value: None)
    return [
        _tx(1, date(2026, 8, 15), "5400.00", "WESBANK VEHICLE FINANCE", b("-200.00")),
        _tx(2, date(2026, 8, 15), "99.00", "CARTRACK SUBSCRIPTION", b("-299.00")),
        _tx(3, date(2026, 8, 18), "10.00", "NO FUNDS ALERT SMS", b("-309.00")),
        _tx(4, date(2026, 8, 20), "6000.00", "SALARY ACME PAYROLL", b("5691.00"), "credit"),
    ]


def test_overdrawn_debit_day_is_one_finding_with_the_pulls_and_fees() -> None:
    found = _findings(_history() + _overdrawn_month())
    assert len(found) == 1
    evidence = found[0].evidence
    assert evidence["episode_count"] == 1
    assert evidence["lowest_balance"] == Decimal("-309.00")
    assert set(evidence["pull_transaction_ids"]) == {"t1", "t2"}
    assert evidence["fee_transaction_ids"] == ["t3"]
    assert found[0].estimated_monthly_impact == Decimal("10.00")
    assert evidence["evidence_status"] == "confirmed"


def test_balance_that_stays_above_zero_raises_nothing() -> None:
    rows = _history() + [
        _tx(1, date(2026, 8, 15), "5400.00", "WESBANK VEHICLE FINANCE", "600.00"),
        _tx(2, date(2026, 8, 15), "99.00", "CARTRACK SUBSCRIPTION", "501.00"),
    ]
    assert _findings(rows) == []


def test_statement_without_printed_balances_raises_nothing() -> None:
    assert _findings(_history(with_balance=False) + _overdrawn_month(balance_printed=False)) == []


def test_a_few_rands_overdrawn_once_without_fees_is_not_raised() -> None:
    rows = _history() + [
        _tx(1, date(2026, 8, 15), "5400.00", "WESBANK VEHICLE FINANCE", "-4.35"),
    ]
    assert _findings(rows) == []


def test_two_small_dips_are_raised_as_a_pattern() -> None:
    rows = _history() + [
        _tx(1, date(2026, 8, 15), "5400.00", "WESBANK VEHICLE FINANCE", "-4.35"),
        _tx(3, date(2026, 8, 25), "6000.00", "SALARY ACME PAYROLL", "5995.65", "credit"),
        _tx(2, date(2026, 9, 15), "5400.00", "WESBANK VEHICLE FINANCE", "-8.00"),
    ]
    found = _findings(rows)
    assert len(found) == 1
    assert found[0].evidence["episode_count"] == 2


def test_order_of_rows_within_a_day_does_not_change_the_result() -> None:
    forward = _findings(_history() + _overdrawn_month())
    reversed_day = _overdrawn_month()
    reversed_day[0], reversed_day[1] = reversed_day[1], reversed_day[0]
    backward = _findings(_history() + reversed_day)
    assert forward[0].evidence["lowest_balance"] == backward[0].evidence["lowest_balance"]
    assert forward[0].evidence["episode_count"] == backward[0].evidence["episode_count"]
