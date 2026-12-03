"""Unit tests for the debt-simplification core (no database needed)."""

from decimal import Decimal

from app.src.payments.services import assign, filter_user_transfer


def D(x: str) -> Decimal:
    return Decimal(x)


def net_after(transfers, balances):
    """Apply transfers to starting balances; every balance should end at zero."""
    result = dict(balances)
    for debtor, creditor, amount in transfers:
        result[debtor] += amount
        result[creditor] -= amount
    return result


def test_one_creditor_many_debtors():
    transfers = assign([(1, D("30.00"))], [(2, D("-10.00")), (3, D("-20.00"))])
    assert transfers == [(2, 1, D("10.00")), (3, 1, D("20.00"))]


def test_cycle_collapses_to_nothing():
    # A owes B 10, B owes C 10, C owes A 10 -> every net balance is zero -> no payments
    assert assign([], []) == []


def test_all_balances_settle_to_zero_with_few_transfers():
    balances = {1: D("50.00"), 2: D("25.50"), 3: D("-40.25"), 4: D("-20.25"), 5: D("-15.00")}
    creditors = sorted([(u, b) for u, b in balances.items() if b > 0], key=lambda x: x[1], reverse=True)
    debtors = sorted([(u, b) for u, b in balances.items() if b < 0], key=lambda x: x[1])

    transfers = assign(creditors, debtors)

    assert all(v == 0 for v in net_after(transfers, balances).values())
    assert len(transfers) <= len(balances) - 1
    assert all(amount > 0 for _, _, amount in transfers)


def test_filter_user_transfer_directions():
    transfers = [(2, 1, D("10.00")), (3, 1, D("20.00")), (2, 4, D("5.00"))]
    assert filter_user_transfer(2, transfers, is_debitor=True) == [(1, D("10.00")), (4, D("5.00"))]
    assert filter_user_transfer(1, transfers) == [(2, D("10.00")), (3, D("20.00"))]
