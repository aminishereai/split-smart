from collections import deque
from decimal import Decimal
from typing import Sequence

from app.src.expenses.models import ExpenseSplit
from app.src.payments.models import Payments


def calculate_balance (paid : Sequence[Payments] , to_get : Sequence[ExpenseSplit] , expenses_split : Sequence[ExpenseSplit] , recived_amt : Sequence[Payments]):
    balance : Decimal | int  = Decimal(0)

    paid_balance = sum([x.payed_amt for x in paid])
    to_pay = sum([x.decided_amt for x in expenses_split])
    to_get_amt = sum([x.decided_amt for x in to_get])
    recived_paid_amt = sum([x.payed_amt for x in recived_amt])

    balance = paid_balance - to_pay + to_get_amt - recived_paid_amt

    return balance

def assign(creditors_in : list[tuple[int , Decimal | int]] , debitors_in : list[tuple[int , Decimal | int]]) -> list[tuple[int , int , Decimal|int]]:
    """Greedy settlement: match the largest creditor with the largest debtor until all balances are zero.

    creditors_in: (user_id, balance > 0), people who are owed money.
    debitors_in:  (user_id, balance < 0), people who owe money.
    Returns (debtor_id, creditor_id, amount) transfers, i.e. "debtor pays creditor amount".
    At most len(creditors) + len(debitors) - 1 transfers are produced.
    """
    creditors , debitors = deque(creditors_in) , deque(debitors_in)
    transfer : list[tuple[int , int , Decimal|int]] = []
    while creditors and debitors :
        creditor ,creditor_balance = creditors.popleft()
        debitor , debitor_balance = debitors.popleft()

        # debitor_balance is negative, so compare against what the debtor actually owes
        settle = min(creditor_balance , -debitor_balance)
        creditor_balance -= settle
        debitor_balance += settle

        transfer.append((debitor , creditor , settle))

        if creditor_balance :
            creditors.appendleft((creditor , creditor_balance))

        if debitor_balance :
            debitors.appendleft((debitor , debitor_balance))
        
    return transfer


def filter_user_transfer(user_id : int , transfer : list[tuple[int , int , Decimal|int]] , is_debitor: bool=False)-> list[tuple[int , Decimal|int]] :
    """From (debtor, creditor, amount) transfers, return what this user pays (is_debitor=True)
    as (creditor, amount), or what this user receives as (debtor, amount)."""
    if is_debitor:
        return [(creditor , amount) for debitor , creditor , amount in transfer if debitor == user_id]
    return [(debitor , amount) for debitor , creditor , amount in transfer if creditor == user_id]
