"""Report builders: turn service data into a plain table (headers/rows/summary).

A report is a dict:
  title, subtitle, headers, rows (list of lists of display strings), numeric (set of right-aligned
  column indexes), bold_rows (set of row indexes), summary [(label, value)], key_col (optional).
The same structure feeds the on-screen table, CSV, Excel and PDF, so they always agree.
"""
from ..services import reports as R


def money(x) -> str:
    return f"{x:,.2f}"


DUE_RED, ADVANCE_GREEN = "#C62828", "#1E8E4E"


def _new(title, subtitle, headers, numeric=()):
    # colors: {(row, column): "#rrggbb"} text colour of single cells (customer Due red, Advance green)
    return {"title": title, "subtitle": subtitle, "headers": headers, "rows": [], "numeric": set(numeric),
            "bold_rows": set(), "summary": [], "colors": {}}


def _due_adv(balance):
    """'1,500.00 Due' / '20.00 Advance' and its colour, for a customer's running balance."""
    if balance > 0.004:
        return f"{money(balance)} Due", DUE_RED
    if balance < -0.004:
        return f"{money(-balance)} Advance", ADVANCE_GREEN
    return money(0), None


def _desc(r):
    labels = {"invoice": "Sale", "purchase": "Purchase", "receipt": "Cash received", "payment": "Paid to supplier",
              "customer_payment": "Paid to customer", "expense": "Expense", "sale_return": "Sale return",
              "purchase_return": "Purchase return", "repair": "Repair", "cash_adjust": "Cash adjustment",
              "cash_loan": "Cash loan given", "loan_repayment": "Cash loan repaid"}
    base = labels.get(r["ref_type"], r["ref_type"])
    return f"{base}: {r['note']}" if r.get("note") else base


def cash_book_report(db, date_from, date_to):
    cb = R.cash_book(db, date_from, date_to)
    rep = _new("Cash Book", f"{date_from}  to  {date_to}",
               ["Date", "Description", "Party", "Cash In", "Cash Out", "Balance"], (3, 4, 5))
    bal = cb["opening"]
    rep["rows"].append(["", "Opening balance", "", "", "", money(bal)])
    rep["bold_rows"].add(0)
    for r in cb["rows"]:
        bal += r["amount"] if r["direction"] == "in" else -r["amount"]
        rep["rows"].append([r["date"][:16], _desc(r), r["party_name"] or "",
                            money(r["amount"]) if r["direction"] == "in" else "",
                            money(r["amount"]) if r["direction"] == "out" else "", money(bal)])
    rep["rows"].append(["", "Closing balance", "", money(cb["total_in"]), money(cb["total_out"]),
                        money(cb["closing"])])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Opening", money(cb["opening"])), ("Total in", money(cb["total_in"])),
                      ("Total out", money(cb["total_out"])), ("Closing", money(cb["closing"]))]
    return rep


def balance_sheet_report(db, as_of=None):
    b = R.balance_sheet(db)
    rep = _new("Balance Sheet", f"As of {as_of or 'today'}", ["Particulars", "Amount"], (1,))
    rows = [("ASSETS", ""), ("Cash in hand", money(b["cash"])), ("Stock value (at cost)", money(b["stock_value"])),
            ("Receivables (customers owe us)", money(b["receivables"])),
            ("Cash loans given (to be received)", money(b["cash_loans"])), ("TOTAL ASSETS", money(b["total_assets"])),
            ("", ""), ("LIABILITIES", ""), ("Payables (we owe suppliers)", money(b["payables"])),
            ("TOTAL LIABILITIES", money(b["total_liabilities"])), ("", ""),
            ("EQUITY / NET WORTH (Assets - Liabilities)", money(b["equity"]))]
    for i, r in enumerate(rows):
        rep["rows"].append(list(r))
        if r[0].isupper() and r[0]:
            rep["bold_rows"].add(i)
    rep["summary"] = [("Total assets", money(b["total_assets"])), ("Total liabilities", money(b["total_liabilities"])),
                      ("Equity", money(b["equity"]))]
    return rep


def vouchers_report(db, date_from, date_to):
    rep = _new("Vouchers", f"{date_from}  to  {date_to}", ["Voucher No", "Date", "Type", "Party", "Amount", "Note"], (4,))
    rows = db.query("SELECT v.*, p.name AS party_name FROM vouchers v LEFT JOIN parties p ON p.id=v.party_id "
                    "WHERE v.date BETWEEN ? AND ? ORDER BY v.date, v.id",
                    (date_from + " 00:00:00", date_to + " 23:59:59"))
    rec = pay = 0.0
    for v in rows:
        rep["rows"].append([v["no"], v["date"][:16], "Receipt" if v["kind"] == "receipt" else "Payment",
                            v["party_name"] or "", money(v["amount"]), v["note"] or ""])
        if v["kind"] == "receipt":
            rec += v["amount"]
        else:
            pay += v["amount"]
    rep["summary"] = [("Receipts", money(rec)), ("Payments", money(pay))]
    return rep


# ======================= more reports =======================
_LEDGER_LABELS = {"invoice": "Sale", "purchase": "Purchase", "receipt": "Cash received", "payment": "Payment",
                  "customer_payment": "Paid to customer", "sale_return": "Sale return",
                  "purchase_return": "Purchase return",
                  "adjustment": "Balance cleared"}


def _ledger_desc(r):
    base = _LEDGER_LABELS.get(r["ref_type"], r["ref_type"])
    return f"{base}: {r['note']}" if r.get("note") else base


def _empty(title, message):
    rep = _new(title, "", [message])
    return rep


def customer_transactions_report(db, date_from, date_to, party_id=None):
    if not party_id:
        return _empty("Customer Transactions", "Select a customer above")
    led = R.customer_ledger(db, party_id, date_from, date_to)
    party = led["party"]
    is_cust = party["kind"] == "customer"
    rep = _new("Customer Transactions" if is_cust else "Supplier Transactions",
               f"{party['name']} (ID {party['id']})   {date_from}  to  {date_to}",
               ["Date", "Description", "Debit", "Credit", "Balance"], (2, 3, 4))
    opening, closing = led["period_opening"], led["period_closing"]

    def bal(v):
        if not is_cust:
            return money(v)
        text, color = _due_adv(v)
        if color:
            rep["colors"][(len(rep["rows"]), 4)] = color
        return text

    rep["rows"].append(["", "Balance before this period", "", "", bal(opening)])
    rep["bold_rows"].add(0)
    for r in led["rows"]:
        desc = _customer_desc(r) if is_cust else _ledger_desc(r)
        rep["rows"].append([r["date"][:16], desc, money(r["debit"]) if r["debit"] else "",
                            money(r["credit"]) if r["credit"] else "", bal(r["balance"])])
    rep["rows"].append(["", "Closing balance", money(sum(r["debit"] for r in led["rows"])),
                        money(sum(r["credit"] for r in led["rows"])), bal(closing)])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    if is_cust:
        rep["summary"] = [("Closing balance", money(closing)),
                          ("Customer Due", money(max(closing, 0))), ("Customer Advance", money(max(-closing, 0))),
                          ("Net Outstanding", money(closing))]
    else:
        rep["summary"] = [("Closing balance", money(closing)), ("Meaning", "we owe supplier")]
    return rep


def _customer_desc(r):
    """Plain words for a customer's ledger line: what happened and, for advances, where it came from / went."""
    note = r.get("note") or ""
    t = r["ref_type"]
    if t == "invoice" and r["debit"]:
        base = "New Sale / Bill"
        if " - advance " in note:
            base += " (Advance Applied)"
    elif t == "invoice":
        base = "Payment at sale"
        if "kept as advance" in note:
            base += " (Customer Advance Created)"
    elif t == "receipt":
        base = "Payment Received"
    elif t == "adjustment":
        base = "Outstanding Adjustment"
    else:
        base = _LEDGER_LABELS.get(t, t)
    return f"{base}: {note}" if note else base


def cash_received_report(db, date_from, date_to):
    rows = db.query("SELECT c.*, p.name AS party_name FROM cash_book c LEFT JOIN parties p ON p.id=c.party_id "
                    "WHERE c.direction='in' AND c.ref_type IN ('invoice','receipt') AND c.date BETWEEN ? AND ? "
                    "ORDER BY c.date, c.id", (date_from + " 00:00:00", date_to + " 23:59:59"))
    rep = _new("Cash Received", f"{date_from}  to  {date_to}", ["Date", "Customer", "Description", "Amount"], (3,))
    total = 0.0
    for r in rows:
        rep["rows"].append([r["date"][:16], r["party_name"] or "", _desc(r), money(r["amount"])])
        total += r["amount"]
    rep["rows"].append(["", "TOTAL", "", money(total)])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Total received", money(total))]
    return rep


def profit_loss_report(db, date_from, date_to):
    p = R.profit_loss(db, date_from, date_to)
    rep = _new("Profit & Loss", f"{date_from}  to  {date_to}", ["Particulars", "Amount"], (1,))
    rows = [("Sales", p["sales"]), ("Less: sale returns", p["sale_returns"]), ("NET SALES", p["net_sales"]),
            ("Cost of goods sold", p["cost_of_goods"]), ("Repair income (delivered jobs)", p["repair_income"]),
            ("Less: repair parts cost", p["repair_cost"]), ("GROSS PROFIT", p["gross_profit"]),
            ("Expenses", p["expenses"]), ("NET PROFIT / (LOSS)", p["net_profit"])]
    for i, (a, b) in enumerate(rows):
        rep["rows"].append([a, money(b)])
        if a.isupper() or a.startswith("NET"):
            rep["bold_rows"].add(i)
    rep["summary"] = [("Net profit" if p["net_profit"] >= 0 else "Net loss", money(abs(p["net_profit"])))]
    return rep


def invoice_wise_report(db, date_from, date_to):
    rows = R.invoice_wise_summary(db, date_from, date_to)
    rep = _new("Invoice Wise Sale Summary", f"{date_from}  to  {date_to}",
               ["Invoice", "Date", "Customer", "Total", "Paid", "Balance", "Profit"], (3, 4, 5, 6))
    tt = tp = tb = tf = 0.0
    for r in rows:
        rep["rows"].append([r["no"], r["date"][:16], r["customer"], money(r["total"]), money(r["paid"]),
                            money(r["balance"]), money(r["profit"])])
        tt, tp, tb, tf = tt + r["total"], tp + r["paid"], tb + r["balance"], tf + r["profit"]
    rep["rows"].append(["TOTAL", "", f"{len(rows)} invoices", money(tt), money(tp), money(tb), money(tf)])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Sales", money(tt)), ("Received", money(tp)), ("Profit", money(tf))]
    return rep


def stock_position_report(db):
    sp = R.stock_position(db)
    rep = _new("Stock Position", "Quantity and value at average cost",
               ["ID", "Product", "Category", "Unit", "Quantity", "Avg Cost", "Value", "Sale Price", "Status"],
               (4, 5, 6, 7))
    low = 0
    for r in sp["rows"]:
        rep["rows"].append([r["id"], r["name"], r["category"] or "", r["unit"] or "", f"{r['qty']:g}",
                            money(r["avg_cost"]), money(r["value"]), money(r["sale_price"]),
                            "LOW STOCK" if r["low"] else ""])
        low += r["low"]
    rep["rows"].append(["", "TOTAL STOCK VALUE", "", "", "", "", money(sp["total_value"]), "", ""])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Products", str(len(sp["rows"]))), ("Low stock", str(low)),
                      ("Stock value", money(sp["total_value"]))]
    rep["low_rows"] = {i for i, r in enumerate(sp["rows"]) if r["low"]}   # highlighted on screen
    return rep


def low_stock_report(db):
    """Only the products that are finished or at/below their low-stock level (no cost figures: staff may open it)."""
    sp = R.stock_position(db)
    items = sorted((r for r in sp["rows"] if r["low"]), key=lambda r: (r["qty"] > 0, r["qty"], r["name"].lower()))
    rep = _new("Low Stock", "Products that are finished or running low",
               ["ID", "Product", "Category", "Quantity", "Low-stock level", "Sale Price", "Status"], (3, 4, 5))
    for r in items:
        rep["rows"].append([r["id"], r["name"], r["category"] or "", f"{r['qty']:g}", f"{r['low_stock_level']:g}",
                            money(r["sale_price"]), "OUT OF STOCK" if r["qty"] <= 0 else "LOW STOCK"])
    out = sum(1 for r in items if r["qty"] <= 0)
    rep["summary"] = [("Finished", str(out)), ("Running low", str(len(items) - out)), ("Total", str(len(items)))]
    rep["low_rows"] = set(range(len(items)))
    return rep


def product_ledger_report(db, date_from, date_to, product_id=None):
    if not product_id:
        return _empty("Products Ledger", "Select a product above")
    pl = R.product_ledger(db, product_id, date_from, date_to)
    p = pl["product"]
    rep = _new("Products Ledger", f"{p['name']} (ID {p['id']})   {date_from}  to  {date_to}",
               ["Date", "Description", "Qty In", "Qty Out", "Balance"], (2, 3, 4))
    labels = {"invoice": "Sale", "purchase": "Purchase", "sale_return": "Sale return",
              "purchase_return": "Purchase return", "repair": "Repair",
              "phone_edit": "Phone details corrected", "phone_removed": "Phone removed from stock"}
    first = pl["rows"][0] if pl["rows"] else None
    opening = (first["balance"] - first["qty"]) if first else pl["closing"]
    rep["rows"].append(["", "Balance before this period", "", "", f"{opening:g}"])
    rep["bold_rows"].add(0)
    for m in pl["rows"]:
        rep["rows"].append([m["date"][:16], labels.get(m["ref_type"], m["ref_type"]),
                            f"{m['qty']:g}" if m["qty"] > 0 else "", f"{-m['qty']:g}" if m["qty"] < 0 else "",
                            f"{m['balance']:g}"])
    rep["rows"].append(["", "Closing stock", "", "", f"{pl['rows'][-1]['balance'] if pl['rows'] else opening:g}"])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Current stock", f"{pl['closing']:g}")]
    return rep


def all_customer_balance_report(db):
    b = R.all_balances(db, "customer")
    rep = _new("All Customer Balance", "Customers who owe us (Due) and customers' money we hold (Advance)",
               ["ID", "Customer", "Phone", "Due", "Advance", "Net Balance"], (3, 4, 5))
    for r in b["rows"]:
        _cust_row(rep, [r["id"], r["name"], r["phone"] or ""], r["balance"])
    rep["rows"].append(["", "TOTAL", "", money(b["due"]), money(b["advance"]), money(b["total"])])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Customers", str(len(b["rows"]))), ("Total", money(b["total"])),
                      ("Total Due", money(b["due"])), ("Total Advance", money(b["advance"]))]
    return rep


def _cust_row(rep, head, balance, pad=0):
    """Customer row: Due (red) and Advance (green) in their own columns, then the net balance."""
    n, col = len(rep["rows"]), len(head)
    due, adv = max(balance, 0), max(-balance, 0)
    if due > 0.004:
        rep["colors"][(n, col)] = DUE_RED
    if adv > 0.004:
        rep["colors"][(n, col + 1)] = ADVANCE_GREEN
    rep["rows"].append(head + [money(due) if due > 0.004 else "", money(adv) if adv > 0.004 else "",
                               money(balance)] + [""] * pad)


def outstanding_report(db):
    """Outstanding: everyone who still owes the shop money - customers (credit sales) and persons who took
    a cash loan. The two kinds are listed and totalled apart, then added once. Suppliers are not listed."""
    o = R.outstanding(db)
    rep = _new("Outstanding", "Money to be received (customer advances are taken off)",
               ["ID", "Type", "Name", "Phone", "Due", "Advance", "Net Balance"], (4, 5, 6))
    for r in o["customers"]:
        _cust_row(rep, [r["id"], "Customer", r["name"], r["phone"] or ""], r["balance"])
    rep["rows"].append(["", "", "CUSTOMER OUTSTANDING", "", money(o["customer_due"]), money(o["customer_advance"]),
                        money(o["customer_total"])])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    if o["loans"]:
        for r in o["loans"]:
            rep["rows"].append([f"L-{r['id']}", "Cash Loan", r["name"], r["phone"] or "", money(r["balance"]), "",
                                money(r["balance"])])
        rep["rows"].append(["", "", "CASH LOAN OUTSTANDING", "", "", "", money(o["loan_total"])])
        rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["rows"].append(["", "", "TOTAL TO RECEIVE (NET)", "", "", "", money(o["total"])])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Customers", str(len(o["customers"]))), ("Total to receive", money(o["total"]))]
    if o["customer_advance"]:
        rep["summary"] += [("Customer due", money(o["customer_due"])),
                           ("Customer advance", money(o["customer_advance"]))]
    if o["loans"]:
        rep["summary"] += [("Customer outstanding", money(o["customer_total"])),
                           ("Cash loan outstanding", money(o["loan_total"]))]
    return rep


def sale_summary_report(db, date_from, date_to):
    rep = _new("Sale Summary", f"{date_from}  to  {date_to}", ["Period", "Invoices", "Sales", "Received"], (1, 2, 3))
    for title, group in (("DAILY", "day"), ("MONTHLY", "month")):
        s = R.sale_summary(db, date_from, date_to, group)
        rep["rows"].append([title, "", "", ""])
        rep["bold_rows"].add(len(rep["rows"]) - 1)
        for r in s["rows"]:
            rep["rows"].append([r["period"], r["invoices"], money(r["sales"]), money(r["received"])])
        rep["rows"].append(["Total", sum(r["invoices"] for r in s["rows"]), money(s["total"]),
                            money(sum(r["received"] for r in s["rows"]))])
        rep["bold_rows"].add(len(rep["rows"]) - 1)
        if group == "day":
            rep["summary"] = [("Total sales", money(s["total"]))]
    return rep


def products_report(db):
    rows = R.stock_position(db)["rows"]
    tags = {r["id"]: r["tags"] or "" for r in db.query("SELECT id, tags FROM products")}
    rep = _new("Products", "All active products",
               ["ID", "Product", "Category", "Tags", "Unit", "Avg Cost", "Sale Price", "Stock"], (5, 6, 7))
    for r in rows:
        rep["rows"].append([r["id"], r["name"], r["category"] or "", tags.get(r["id"], ""), r["unit"] or "",
                            money(r["avg_cost"]), money(r["sale_price"]), f"{r['qty']:g}"])
    rep["summary"] = [("Products", str(len(rows)))]
    return rep


def invoice_list_report(db, date_from, date_to):
    """Used by the Invoice Print screen: first column is the invoice number."""
    rows = db.query("SELECT i.*, p.name AS customer FROM invoices i JOIN parties p ON p.id=i.party_id "
                    "WHERE i.date BETWEEN ? AND ? ORDER BY i.date DESC, i.id DESC",
                    (date_from + " 00:00:00", date_to + " 23:59:59"))
    rep = _new("Invoice Print", f"{date_from}  to  {date_to}",
               ["Invoice", "Date", "Customer", "Total", "Paid", "Balance", "Status"], (3, 4, 5))
    from ..services.payments import invoice_settlement
    state = invoice_settlement(db, [r["id"] for r in rows])     # later receipts count against the oldest bills
    for r in rows:
        s = state.get(r["id"], {"settled": r["paid"], "left": r["total"] - r["paid"], "status": ""})
        rep["rows"].append([r["no"], r["date"][:16], r["customer"], money(r["total"]), money(s["settled"]),
                            money(s["left"]), s["status"]])
    rep["summary"] = [("Invoices", str(len(rows)))]
    return rep


def _warranty_text(r) -> str:
    from datetime import date
    from ..services.common import add_months
    months = r.get("warranty_months") or 0
    if r["status"] != "sold" or not r.get("invoice_date"):
        return ""
    if not months:
        return "No warranty"
    until = add_months(r["invoice_date"][:10], months)
    state = "valid" if date.today().isoformat() <= until else "EXPIRED"
    return f"till {until[8:10]}-{until[5:7]}-{until[:4]} ({state})"


def imei_search_report(db, text=""):
    rep = _new("IMEI Search / History", "Type at least 3 digits of an IMEI and press Enter",
               ["IMEI 1", "IMEI 2", "Phone", "Status", "Bought from", "Purchase", "Sold to", "Invoice", "Sold on",
                "Sold price", "Warranty"], (9,))
    rows = R.imei_lookup(db, text)
    for r in rows:
        rep["rows"].append([r["serial"], r["imei2"] or "", r["product"],
                            "In stock" if r["status"] == "in_stock" else "SOLD", r["supplier"] or "",
                            f"{r['purchase_no'] or ''} {(r['purchase_date'] or '')[:10]}".strip(),
                            (r["customer"] or "") + (f" ({r['cphone']})" if r["cphone"] else ""),
                            r["invoice_no"] or "", (r["invoice_date"] or "")[:10],
                            money(r["sold_price"]) if r["sold_price"] is not None else "", _warranty_text(r)])
    rep["summary"] = [("Found", str(len(rows)))]
    return rep


def daily_closing_report(db, date_from, date_to):
    c = R.daily_closing(db, date_from, date_to)
    rep = _new("Daily Closing", f"{date_from}  to  {date_to}",
               ["Date", "Invoices", "Sales", "Cash In", "Cash Out", "Expenses", "Net Cash"], (1, 2, 3, 4, 5, 6))
    for r in c["rows"]:
        rep["rows"].append([r["date"], r["invoices"], money(r["sales"]), money(r["cash_in"]),
                            money(r["cash_out"]), money(r["expenses"]), money(r["net"])])
    rep["rows"].append(["Total", sum(r["invoices"] for r in c["rows"]), money(sum(r["sales"] for r in c["rows"])),
                        money(sum(r["cash_in"] for r in c["rows"])), money(sum(r["cash_out"] for r in c["rows"])),
                        money(sum(r["expenses"] for r in c["rows"])), money(sum(r["net"] for r in c["rows"]))])
    rep["bold_rows"].add(len(rep["rows"]) - 1)
    rep["summary"] = [("Opening cash", money(c["opening"])), ("Closing cash", money(c["closing"]))]
    return rep


def audit_log_report(db, date_from, date_to):
    rep = _new("Audit Log", f"{date_from}  to  {date_to}", ["Date", "User", "Action", "Detail"])
    for r in db.query("SELECT * FROM audit_log WHERE date BETWEEN ? AND ? ORDER BY id DESC LIMIT 5000",
                      (date_from + " 00:00:00", date_to + " 23:59:59")):
        rep["rows"].append([r["date"][:16], r["user"] or "", r["action"], r["detail"] or ""])
    rep["summary"] = [("Entries", str(len(rep["rows"])))]
    return rep


def qist_due_report(db):
    """Unpaid installments: who has to pay, how much, and how late."""
    from ..services import installments as I
    rows = I.due_list(db)
    rep = _new("Qist Due List", "Unpaid installments, oldest first",
               ["Plan", "Customer", "Phone", "Qist #", "Due date", "Remaining", "Status"], (3, 5))
    late = 0.0
    for r in rows:
        if r["days_late"] > 0:
            status, late = f"LATE {r['days_late']} days", late + r["remaining"]
        elif r["days_late"] == 0:
            status, late = "Due today", late + r["remaining"]
        else:
            status = f"in {-r['days_late']} days"
        rep["rows"].append([r["plan_no"], r["customer"], r["phone"] or "", r["seq"], r["due_date"],
                            money(r["remaining"]), status])
    rep["summary"] = [("Unpaid installments", str(len(rows))), ("Due or late", money(late))]
    return rep


def price_list_report(db):
    """Sale price list for customers / the shop board: category, product, price."""
    rows = db.query("SELECT name, category, sale_price, unit FROM products WHERE active=1 "
                    "ORDER BY category COLLATE NOCASE, name COLLATE NOCASE")
    rep = _new("Price List", "Current sale prices", ["Category", "Product", "Unit", "Price"], (3,))
    for r in rows:
        rep["rows"].append([r["category"] or "", r["name"], r["unit"] or "", money(r["sale_price"])])
    rep["summary"] = [("Products", str(len(rows)))]
    return rep
