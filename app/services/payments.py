"""Cash received/paid, expenses and vouchers. Everything posts to the cash book."""
from . import installments
from .common import BusinessError, audited, next_no, now, post_cash, post_ledger, r2


def _amount(a) -> float:
    a = r2(a)
    if a <= 0:
        raise BusinessError("Amount must be greater than zero")
    return a


def _party(c, party_id, kind):
    p = c.execute("SELECT * FROM parties WHERE id=? AND kind=?", (party_id, kind)).fetchone()
    if not p:
        raise BusinessError(f"{kind.title()} not found")
    return p


def _voucher(c, kind, date, party_id, amount, ref_type, ref_id, note):
    no = next_no(c, "RV" if kind == "receipt" else "PV")
    c.execute("INSERT INTO vouchers(no,kind,date,party_id,amount,ref_type,ref_id,note) VALUES(?,?,?,?,?,?,?,?)",
              (no, kind, date, party_id, amount, ref_type, ref_id, note))
    return no


@audited("Cash received from customer", lambda db,a,k,r: f"{r}  amount {a[1] if len(a)>1 else k.get('amount')}  " + db.scalar("SELECT name FROM parties WHERE id=?",(a[0],),""))
def receive_from_customer(db, party_id, amount, note="", date=None) -> str:
    """Cash recovery: reduces what the customer owes. Returns the receipt voucher no."""
    date, amount = date or now(), _amount(amount)
    with db.transaction() as c:
        _party(c, party_id, "customer")
        ref = c.execute("INSERT INTO ledger(party_id,date,credit,ref_type,ref_id,note) VALUES(?,?,?,?,0,?)",
                        (party_id, date, amount, "receipt", note)).lastrowid
        c.execute("UPDATE ledger SET ref_id=? WHERE id=?", (ref, ref))
        post_cash(c, date, "in", amount, "receipt", ref, party_id, note)
        installments.allocate(c, party_id, amount)          # counts towards his qist plan, if he has one
        return _voucher(c, "receipt", date, party_id, amount, "receipt", ref, note)


@audited("Payment to supplier", lambda db,a,k,r: f"{r}  amount {a[1] if len(a)>1 else k.get('amount')}  " + db.scalar("SELECT name FROM parties WHERE id=?",(a[0],),""))
def pay_supplier(db, party_id, amount, note="", date=None) -> str:
    date, amount = date or now(), _amount(amount)
    with db.transaction() as c:
        _party(c, party_id, "supplier")
        ref = c.execute("INSERT INTO ledger(party_id,date,debit,ref_type,ref_id,note) VALUES(?,?,?,?,0,?)",
                        (party_id, date, amount, "payment", note)).lastrowid
        c.execute("UPDATE ledger SET ref_id=? WHERE id=?", (ref, ref))
        post_cash(c, date, "out", amount, "payment", ref, party_id, note)
        return _voucher(c, "payment", date, party_id, amount, "payment", ref, note)


@audited("Payment to customer", lambda db,a,k,r: f"{r}  amount {a[1] if len(a)>1 else k.get('amount')}  " + db.scalar("SELECT name FROM parties WHERE id=?",(a[0],),""))
def pay_customer(db, party_id, amount, note="", date=None) -> str:
    """Refund / payment made to a customer (increases what they are owed, i.e. lowers balance)."""
    date, amount = date or now(), _amount(amount)
    with db.transaction() as c:
        _party(c, party_id, "customer")
        ref = c.execute("INSERT INTO ledger(party_id,date,debit,ref_type,ref_id,note) VALUES(?,?,?,?,0,?)",
                        (party_id, date, amount, "customer_payment", note)).lastrowid
        c.execute("UPDATE ledger SET ref_id=? WHERE id=?", (ref, ref))
        post_cash(c, date, "out", amount, "customer_payment", ref, party_id, note)
        return _voucher(c, "payment", date, party_id, amount, "customer_payment", ref, note)


@audited("Expense", lambda db,a,k,r: f"{a[0]}  amount {a[1]}")
def add_expense(db, category, amount, note="", date=None) -> int:
    date, amount = date or now(), _amount(amount)
    if not category.strip():
        raise BusinessError("Expense category is required")
    with db.transaction() as c:
        eid = c.execute("INSERT INTO expenses(date,category,amount,note) VALUES(?,?,?,?)",
                        (date, category.strip(), amount, note)).lastrowid
        post_cash(c, date, "out", amount, "expense", eid, None, f"{category}: {note}")
        return eid


@audited("Expense deleted", lambda db,a,k,r: f"expense id {a[0]}")
def delete_expense(db, expense_id):
    with db.transaction() as c:
        c.execute("DELETE FROM cash_book WHERE ref_type='expense' AND ref_id=?", (expense_id,))
        c.execute("DELETE FROM expenses WHERE id=?", (expense_id,))


__all__ = ["post_ledger"]


def invoice_settlement(db, invoice_ids=None) -> dict:
    """Paid / Partially Paid / Unpaid of each sale invoice. Nothing is stored for this: money received from a
    customer goes to his account (as always) and is counted against his OLDEST unpaid bills first. So each
    bill's status follows from what was paid at the sale and from what he still owes now.
    Returns {invoice_id: {"settled", "left", "status"}}. The Android app works it out the same way."""
    where, args = "", ()
    if invoice_ids is not None:
        ids = [int(i) for i in invoice_ids]
        if not ids:
            return {}
        where = f" AND party_id IN (SELECT party_id FROM invoices WHERE id IN ({','.join('?' * len(ids))}))"
        args = tuple(ids)
    rows = db.query("SELECT id, party_id, total, paid, status FROM invoices WHERE 1=1" + where
                    + " ORDER BY date, id", args)
    owed = {r["id"]: r["balance"] for r in db.query(
        "SELECT p.id, p.opening_balance + COALESCE((SELECT SUM(debit-credit) FROM ledger WHERE party_id=p.id),0) "
        "AS balance FROM parties p WHERE p.kind='customer'")}
    by_party = {}
    for r in rows:
        by_party.setdefault(r["party_id"], []).append(r)
    out = {}
    for pid, invs in by_party.items():
        active = [r for r in invs if r["status"] != "cancelled"]
        pool = r2(sum(max(r["total"] - r["paid"], 0) for r in active) - max(owed.get(pid, 0) or 0, 0))
        for r in invs:
            if r["status"] == "cancelled":
                out[r["id"]] = {"settled": 0.0, "left": 0.0, "status": "Cancelled"}
                continue
            left = max(r2(r["total"] - r["paid"]), 0)
            take = min(left, max(pool, 0))
            pool = r2(pool - take)
            left = r2(left - take)
            settled = r2(r["total"] - left)
            status = "Paid" if left <= 0.004 else ("Partially Paid" if settled > 0.004 else "Unpaid")
            out[r["id"]] = {"settled": settled, "left": left, "status": status}
    return out


# =============== customer due / advance ===============
# A customer has ONE running balance in the ledger (as always): positive = he owes the shop (Due),
# negative = the shop holds his money (Advance). Nothing extra is stored, so cancelling or editing a bill
# (which removes that bill's ledger lines) gives back any advance it used and takes away any advance it made.
def customer_position(conn, party_id) -> dict:
    from .common import customer_balance
    b = r2(customer_balance(conn, party_id) or 0)
    return {"balance": b, "due": max(b, 0.0), "advance": max(-b, 0.0)}


def sale_split(balance_before, total, received) -> dict:
    """How a sale settles against the customer's account.
    P = advance applied = MIN(advance, bill); payable = bill - P;
    extra = MAX(0, received - payable): first clears his older dues, the rest becomes new advance;
    bill_due = MAX(0, payable - received)."""
    b, total, received = r2(balance_before), r2(total), r2(received)
    due0, adv0 = max(b, 0.0), max(-b, 0.0)
    applied = min(adv0, total)
    payable = r2(total - applied)
    extra = r2(max(0.0, received - payable))
    bill_due = r2(max(0.0, payable - received))
    to_old_due = r2(min(extra, due0))
    new_advance = r2(extra - to_old_due)
    after = r2(b + total - received)
    return {"previous_due": due0, "previous_advance": adv0, "advance_applied": r2(applied), "payable": payable,
            "received": received, "bill_due": bill_due, "extra": extra, "to_old_due": to_old_due,
            "new_advance": new_advance, "balance_after": after,
            "due_after": max(after, 0.0), "advance_after": max(-after, 0.0)}
